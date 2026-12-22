
import os
import logging

from google.cloud import firestore
from google.cloud import bigquery

from datetime import datetime, timezone

# Google Cloud configuration
PROJECT_ID = os.environ.get(
    "PROJECT_ID",
    "t-monument-511716-g5"
)

DATABASE_ID = "text-analytics-database"

DATASET_ID = "text_analytics"
TABLE_ID = "file_analyses"

# Initialise clients
db = firestore.Client(
    project=PROJECT_ID,
    database=DATABASE_ID
)

bq_client = bigquery.Client(
    project=PROJECT_ID
)

table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"


def get_completed_files():
    """Retrieve completed files that have not been exported."""

    completed_files = db.collection_group("files").where(
        "status", "==", "completed"
    ).stream()

    rows = []
    exported_refs = []

    for file_doc in completed_files:

        file_data = file_doc.to_dict()

        # Skip files already exported
        if file_data.get("warehouse_exported_at"):
            continue

        # Retrieve parent batch information
        batch_ref = file_doc.reference.parent.parent
        batch_doc = batch_ref.get()

        if not batch_doc.exists:
            logging.warning("Batch not found for file %s", file_doc.id)
            continue

        batch_data = batch_doc.to_dict()
        results = file_data.get("results") or {}

        # Extract the three existing analysis outputs
        statistics = results.get("statistics") or {}
        sentence_starts = results.get("sentence_starts") or {}
        frequent_words = results.get("frequent_words") or {}

        row = {
            "batch_id": batch_ref.id,
            "file_id": file_doc.id,
            "filename": file_data.get("filename"),
            "content_hash": file_data.get("content_hash"),
            "cache_status": file_data.get("cache_status"),
            "upload_timestamp": (
                batch_data.get("created_at").isoformat()
                if batch_data.get("created_at") else None
            ),
            "mean": statistics.get("mean"),
            "mode": statistics.get("mode"),
            "sentence_length_range": statistics.get("range"),
            "stdev": statistics.get("stdev"),

            "top_30_sentence_starts":
                sentence_starts.get("top_30_sentence_starts", []),

            "top_50_words":
                frequent_words.get("top_50_words", [])
        }

        rows.append(row)
        exported_refs.append(file_doc.reference)

    return rows, exported_refs

def record_pipeline_run(records_transferred):
    """Record a successful pipeline execution in BigQuery."""

    row = {
        "run_timestamp": datetime.now(timezone.utc).isoformat(),
        "records_transferred": records_transferred,
        "status": "success"
    }

    errors = bq_client.insert_rows_json(
        f"{PROJECT_ID}.{DATASET_ID}.pipeline_runs",
        [row]
    )

    if errors:
        raise RuntimeError(f"Pipeline run logging failed: {errors}")

def run_pipeline():
    """Transfer completed Firestore records into BigQuery."""

    rows, exported_refs = get_completed_files()

    if not rows:
        print("No new completed files to export.")
        record_pipeline_run(0)
        print("Pipeline run recorded successfully.")
        return

    row_ids = [
        f"{row['batch_id']}_{row['file_id']}"
        for row in rows
    ]

    errors = bq_client.insert_rows_json(
        table_ref,
        rows,
        row_ids=row_ids
    )

    if errors:
        raise RuntimeError(f"BigQuery insertion errors: {errors}")

    batch = db.batch()
    timestamp = firestore.SERVER_TIMESTAMP

    for file_ref in exported_refs:
        batch.update(file_ref, {
            "warehouse_exported_at": timestamp
        })

    batch.commit()

    record_pipeline_run(len(rows))

    print(f"Successfully exported {len(rows)} files to BigQuery.")
    print("Pipeline run recorded successfully.")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_pipeline()
