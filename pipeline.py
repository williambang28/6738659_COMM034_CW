import os
import logging
import hashlib

from collections import Counter
from datetime import datetime, timezone

from google.cloud import firestore
from google.cloud import bigquery
from google.cloud import storage

from text_analysis import (
    split_sentences,
    get_words,
    STOP_WORDS
)


# Google Cloud configuration
PROJECT_ID = os.environ.get(
    "PROJECT_ID",
    "t-monument-511716-g5"
)

BUCKET_NAME = os.environ.get(
    "BUCKET_NAME",
    "text-analysis-files-comm034-6738659"
)

DATABASE_ID = "text-analytics-database"

DATASET_ID = "text_analytics"

FILE_TABLE_ID = "file_analyses_v2"

FREQUENCY_TABLE_ID = "file_token_frequencies"

RUN_TABLE_ID = "pipeline_runs"

FILE_TABLE = (
    f"{PROJECT_ID}.{DATASET_ID}.{FILE_TABLE_ID}"
)

FREQUENCY_TABLE = (
    f"{PROJECT_ID}.{DATASET_ID}.{FREQUENCY_TABLE_ID}"
)

RUN_TABLE = (
    f"{PROJECT_ID}.{DATASET_ID}.{RUN_TABLE_ID}"
)


# Initialise Google Cloud clients
db = firestore.Client(
    project=PROJECT_ID,
    database=DATABASE_ID
)

bq_client = bigquery.Client(
    project=PROJECT_ID
)

storage_client = storage.Client(
    project=PROJECT_ID
)

bucket = storage_client.bucket(BUCKET_NAME)


def get_file_frequencies(textfile):
    """
    Calculate complete word and sentence-starter
    frequencies using the existing text analysis rules.
    """

    # Frequent words:
    # Lowercase, remove punctuation, split contractions,
    # and exclude stop words.
    words = get_words(textfile)

    words = [
        part
        for word in words
        for part in word.split("'")
        if part and part not in STOP_WORDS
    ]

    word_counts = Counter(words)

    # Sentence starters:
    # Split sentences and retain the first word,
    # including stop words.
    sentences = split_sentences(textfile)

    sentence_starts = []

    for sentence in sentences:
        sentence_words = get_words(sentence)

        if sentence_words:
            sentence_starts.append(sentence_words[0])

    starter_counts = Counter(sentence_starts)

    return word_counts, starter_counts


def generate_row_id(values):
    """Generate a deterministic BigQuery insert ID."""

    value = "|".join(str(value) for value in values)

    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()


def insert_rows_in_chunks(table, rows, row_ids, chunk_size=500):
    """Insert rows in manageable chunks."""

    for start in range(0, len(rows), chunk_size):

        end = start + chunk_size

        row_chunk = rows[start:end]
        id_chunk = row_ids[start:end]

        errors = bq_client.insert_rows_json(
            table,
            row_chunk,
            row_ids=id_chunk
        )

        if errors:
            raise RuntimeError(
                f"BigQuery insertion failed for {table}: {errors}"
            )


def get_completed_files():
    """Retrieve completed Firestore files not yet exported."""

    completed_files = (
        db.collection_group("files")
        .where(
            filter=firestore.FieldFilter(
                "status",
                "==",
                "completed"
            )
        )
        .stream()
    )

    records = []

    for file_doc in completed_files:

        file_data = file_doc.to_dict()

        # Skip previously exported files.
        if file_data.get("warehouse_exported_at"):
            continue

        # Retrieve parent batch information.
        batch_ref = file_doc.reference.parent.parent
        batch_doc = batch_ref.get()

        if not batch_doc.exists:
            logging.warning(
                "Batch not found for file %s",
                file_doc.id
            )
            continue

        batch_data = batch_doc.to_dict()

        filename = file_data.get("filename")

        if not filename:
            logging.warning(
                "Filename missing for file %s",
                file_doc.id
            )
            continue

        batch_id = batch_ref.id
        file_id = file_doc.id

        blob_name = f"{batch_id}/{file_id}_{filename}"

        # Retrieve original source text.
        blob = bucket.blob(blob_name)

        if not blob.exists():
            raise RuntimeError(
                f"Source file missing from Cloud Storage: {blob_name}"
            )

        textfile = blob.download_as_bytes().decode(
            "utf-8",
            errors="replace"
        )

        results = file_data.get("results") or {}

        statistics = results.get("statistics") or {}
        sentence_starts = results.get("sentence_starts") or {}
        frequent_words = results.get("frequent_words") or {}

        # Preserve the existing per-file analysis structure.
        file_row = {
            "batch_id": batch_id,
            "file_id": file_id,
            "filename": filename,
            "content_hash": file_data.get("content_hash"),
            "cache_status": file_data.get("cache_status"),

            "upload_timestamp": (
                batch_data.get("created_at").isoformat()
                if batch_data.get("created_at")
                else None
            ),

            "mean": statistics.get("mean"),
            "mode": statistics.get("mode"),
            "sentence_length_range": statistics.get("range"),
            "stdev": statistics.get("stdev"),

            "top_30_sentence_starts":
                sentence_starts.get(
                    "top_30_sentence_starts",
                    []
                ),

            "top_50_words":
                frequent_words.get(
                    "top_50_words",
                    []
                )
        }

        # Calculate complete frequency counts from source text.
        word_counts, starter_counts = get_file_frequencies(
            textfile
        )

        frequency_rows = []

        for word, count in word_counts.items():

            frequency_rows.append({
                "batch_id": batch_id,
                "file_id": file_id,
                "filename": filename,
                "frequency_type": "word",
                "token": word,
                "count": count
            })

        for word, count in starter_counts.items():

            frequency_rows.append({
                "batch_id": batch_id,
                "file_id": file_id,
                "filename": filename,
                "frequency_type": "sentence_start",
                "token": word,
                "count": count
            })

        records.append({
            "file_row": file_row,
            "frequency_rows": frequency_rows,
            "file_ref": file_doc.reference,
            "batch_id": batch_id,
            "file_id": file_id
        })

    return records


def export_file(record):
    """
    Export both per-file analysis and complete frequencies.

    Only mark the Firestore record exported after both
    BigQuery insertions have succeeded.
    """

    file_row = record["file_row"]

    batch_id = record["batch_id"]
    file_id = record["file_id"]

    # Insert per-file analysis.
    file_row_id = generate_row_id([
        batch_id,
        file_id
    ])

    errors = bq_client.insert_rows_json(
        FILE_TABLE,
        [file_row],
        row_ids=[file_row_id]
    )

    if errors:
        raise RuntimeError(
            f"File analysis insertion failed: {errors}"
        )

    # Insert complete frequency records.
    frequency_rows = record["frequency_rows"]

    frequency_row_ids = [
        generate_row_id([
            batch_id,
            file_id,
            row["frequency_type"],
            row["token"]
        ])
        for row in frequency_rows
    ]

    if frequency_rows:
        insert_rows_in_chunks(
            FREQUENCY_TABLE,
            frequency_rows,
            frequency_row_ids
        )

    # Mark exported only after both BigQuery writes succeed.
    record["file_ref"].update({
        "warehouse_exported_at": firestore.SERVER_TIMESTAMP
    })

    logging.info(
        "Successfully exported %s",
        file_row["filename"]
    )


def record_pipeline_run(records_transferred, status):
    """Record pipeline execution in BigQuery."""

    row = {
        "run_timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "records_transferred": records_transferred,
        "status": status
    }

    errors = bq_client.insert_rows_json(
        RUN_TABLE,
        [row]
    )

    if errors:
        raise RuntimeError(
            f"Pipeline run logging failed: {errors}"
        )


def run_pipeline():
    """Run the incremental Firestore-to-BigQuery pipeline."""

    records_transferred = 0

    try:

        records = get_completed_files()

        if not records:

            logging.info(
                "No new completed files to export."
            )

            record_pipeline_run(0, "success")

            logging.info(
                "Pipeline run recorded successfully."
            )

            return

        logging.info(
            "Found %s completed files to export.",
            len(records)
        )

        for record in records:

            export_file(record)

            records_transferred += 1

        record_pipeline_run(
            records_transferred,
            "success"
        )

        logging.info(
            "Successfully exported %s files.",
            records_transferred
        )

        logging.info(
            "Pipeline run recorded successfully."
        )

    except Exception:

        logging.exception(
            "Pipeline execution failed."
        )

        try:
            record_pipeline_run(
                records_transferred,
                "failed"
            )
        except Exception:
            logging.exception(
                "Could not record failed pipeline run."
            )

        raise


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s"
    )

    run_pipeline()