import os
import uuid
import json
import logging

from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename

from google.cloud import storage, firestore, tasks_v2, bigquery
from google.protobuf import timestamp_pb2


app = Flask(__name__)

app.config['MAX_CONTENT_LENGTH'] = 25 * 1024 * 1024

PROJECT_ID = os.environ['PROJECT_ID']
REGION = os.environ.get('REGION', 'europe-west1')
BUCKET_NAME = os.environ['BUCKET_NAME']
QUEUE_NAME = os.environ['QUEUE_NAME']
WORKER_URL = os.environ['WORKER_URL']
TASK_SERVICE_ACCOUNT = os.environ['TASK_SERVICE_ACCOUNT']

storage_client = storage.Client()
db = firestore.Client(database="text-analytics-database")
tasks_client = tasks_v2.CloudTasksClient()
bigquery_client = bigquery.Client(project=PROJECT_ID)

BIGQUERY_DATASET = 'text_analytics'
BIGQUERY_TABLE = 'file_analyses_v2'
BIGQUERY_FREQUENCY_TABLE = 'file_token_frequencies'

def create_task(batch_id, file_id, filename, blob_name, analyses):

    parent = tasks_client.queue_path(
        PROJECT_ID,
        REGION,
        QUEUE_NAME
    )

    payload = {
        'batch_id': batch_id,
        'file_id': file_id,
        'filename': filename,
        'blob_name': blob_name,
        'analyses': analyses
    }

    task = {
        'http_request': {
            'http_method': tasks_v2.HttpMethod.POST,
            'url': WORKER_URL + '/process',
            'headers': {
                'Content-Type': 'application/json'
            },
            'body': json.dumps(payload).encode(),
            'oidc_token': {
                'service_account_email': TASK_SERVICE_ACCOUNT,
                'audience': WORKER_URL
            }
        }
    }

    return tasks_client.create_task(
        request={
            'parent': parent,
            'task': task
        }
    )


@app.route('/', methods=['GET', 'POST'])
def index():

    if request.method == 'GET':
        return render_template('index.html')

    uploaded_files = request.files.getlist('files')

    if not uploaded_files or not uploaded_files[0].filename:
        return render_template(
            'index.html',
            error='Please upload at least one text file.'
        )

    analyses = request.form.getlist('analyses')

    allowed_analyses = {
        'statistics',
        'sentence_starts',
        'frequent_words'
    }

    if not analyses or not set(analyses).issubset(allowed_analyses):
        return render_template(
            'index.html',
            error='Please select at least one valid analysis.'
        )

    if len(uploaded_files) > 20:
        return render_template(
            'index.html',
            error='You can upload a maximum of 20 files.'
        )

    # Validate all files before creating the batch.
    for uploaded_file in uploaded_files:

        if not uploaded_file.filename.lower().endswith('.txt'):
            return render_template(
                'index.html',
                error='Only .txt files are supported.'
            )

        content = uploaded_file.read()

        if not content:
            return render_template(
                'index.html',
                error=f'{uploaded_file.filename} is empty.'
            )

        try:
            content.decode('utf-8-sig')
        except UnicodeDecodeError:
            return render_template(
                'index.html',
                error=f'{uploaded_file.filename} is not UTF-8.'
            )

        uploaded_file.seek(0)

    batch_id = str(uuid.uuid4())

    batch_ref = db.collection('batches').document(batch_id)

    batch_ref.set({
        'batch_id': batch_id,
        'total_files': len(uploaded_files),
        'analyses': analyses,
        'status': 'processing',
        'created_at': firestore.SERVER_TIMESTAMP
    })

    bucket = storage_client.bucket(BUCKET_NAME)


    for uploaded_file in uploaded_files:

        file_id = str(uuid.uuid4())
        filename = secure_filename(uploaded_file.filename)
        blob_name = f'{batch_id}/{file_id}_{filename}'

        file_ref = batch_ref.collection('files').document(file_id)

        try:
            # Record that this file is being uploaded.
            file_ref.set({
                'filename': filename,
                'status': 'uploading'
            })

            # Upload file to Cloud Storage.
            blob = bucket.blob(blob_name)
            blob.upload_from_file(
                uploaded_file,
                content_type='text/plain'
            )

            # Record that the file is ready for processing.
            file_ref.update({
                'status': 'queued'
            })

            # Create an independent Cloud Task.
            create_task(
                batch_id,
                file_id,
                filename,
                blob_name,
                analyses
            )

        except Exception as error:

            # Record the failure in Cloud Logging.
            logging.exception(
                "Failed to upload or queue file: %s",
                filename
            )

            # Record the failure in Firestore.
            try:
                file_ref.set({
                    'filename': filename,
                    'status': 'failed',
                    'error': str(error)
                }, merge=True)

            except Exception:
                logging.exception(
                    "Could not update Firestore for file: %s",
                    filename
                )


    return redirect(
        url_for('view_batch', batch_id=batch_id)
    )


@app.route('/batch/<batch_id>')
def view_batch(batch_id):

    batch = db.collection('batches').document(batch_id).get()

    if not batch.exists:
        return 'Batch not found', 404

    return render_template(
        'index.html',
        batch_id=batch_id
    )


@app.route('/api/batch/<batch_id>')
def batch_results(batch_id):

    batch_ref = db.collection('batches').document(batch_id)

    batch = batch_ref.get()

    if not batch.exists:
        return {'error': 'Batch not found'}, 404

    batch_data = batch.to_dict()

    files = []

    for document in batch_ref.collection('files').stream():

        file_data = document.to_dict()

        files.append(file_data)

    completed = sum(
        1 for file in files
        if file.get('status') in ('completed', 'failed')
    )

    total = batch_data['total_files']

    if completed == total:
        status = 'completed'
    else:
        status = 'processing'

    return {
        'batch_id': batch_id,
        'status': status,
        'total_files': total,
        'completed_files': completed,
        'files': files
    }

@app.route('/report')
def report():

    table = f'{PROJECT_ID}.{BIGQUERY_DATASET}.{BIGQUERY_TABLE}'
    frequency_table = (
        f'{PROJECT_ID}.{BIGQUERY_DATASET}.{BIGQUERY_FREQUENCY_TABLE}'
    )

    # Overall statistics across exported files.
    summary_query = f"""
        SELECT
            COUNT(*) AS total_files,
            AVG(mean) AS average_mean,
            AVG(stdev) AS average_stdev,
            AVG(sentence_length_range) AS average_range
        FROM `{table}`
    """

    summary = list(
        bigquery_client.query(summary_query).result()
    )[0]

    # Exact corpus-wide sentence starter frequencies.
    sentence_query = f"""
        SELECT
            token AS sentence_start,
            SUM(`count`) AS occurrences
        FROM `{frequency_table}`
        WHERE frequency_type = 'sentence_start'
        GROUP BY token
        ORDER BY occurrences DESC
        LIMIT 10
    """

    sentence_starts = list(
        bigquery_client.query(sentence_query).result()
    )

    # Exact corpus-wide word frequencies.
    word_query = f"""
        SELECT
            token AS word,
            SUM(`count`) AS occurrences
        FROM `{frequency_table}`
        WHERE frequency_type = 'word'
        GROUP BY token
        ORDER BY occurrences DESC
        LIMIT 10
    """

    frequent_words = list(
        bigquery_client.query(word_query).result()
    )

    # Breakdown of cache usage.
    cache_query = f"""
        SELECT
            cache_status,
            COUNT(*) AS total
        FROM `{table}`
        GROUP BY cache_status
        ORDER BY total DESC
    """

    cache_breakdown = list(
        bigquery_client.query(cache_query).result()
    )

    return render_template(
        'report.html',
        summary=summary,
        sentence_starts=sentence_starts,
        frequent_words=frequent_words,
        cache_breakdown=cache_breakdown
    )

@app.route('/health')
def health():
    return {'status': 'healthy'}, 200


@app.errorhandler(413)
def file_too_large(error):
    return render_template(
        'index.html',
        error='Maximum combined upload size is 25 MB.'
    ), 413


if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 8080)),
        debug=False
    )
