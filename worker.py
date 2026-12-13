import os
import logging

from flask import Flask, request, jsonify

from google.cloud import storage, firestore

from text_analysis import (
    calculate_statistics,
    get_top_30_sentence_starts,
    get_top_50_most_frequent_words
)


app = Flask(__name__)

storage_client = storage.Client()
db = firestore.Client(database="text-analytics-database")

BUCKET_NAME = os.environ['BUCKET_NAME']


def analyse_text(text, analyses):

    results = {}

    if 'statistics' in analyses:

        statistics = calculate_statistics(text)

        results['statistics'] = {
            'mean': float(statistics['mean']),
            'mode': int(statistics['mode']),
            'range': int(statistics['range']),
            'stdev': float(statistics['stdev'])
        } if statistics else None

    if 'sentence_starts' in analyses:

        results['sentence_starts'] = (
            get_top_30_sentence_starts(text)
        )

    if 'frequent_words' in analyses:

        results['frequent_words'] = (
            get_top_50_most_frequent_words(text)
        )

    return results


@app.route('/process', methods=['POST'])
def process_file():

    data = request.get_json()

    batch_id = data['batch_id']
    file_id = data['file_id']
    filename = data['filename']
    blob_name = data['blob_name']
    analyses = data['analyses']

    file_ref = (
        db.collection('batches')
        .document(batch_id)
        .collection('files')
        .document(file_id)
    )

    try:

        # Retrieve file from Cloud Storage.
        bucket = storage_client.bucket(BUCKET_NAME)
        blob = bucket.blob(blob_name)

        content = blob.download_as_bytes()

        text = content.decode('utf-8-sig')

        if not text.strip():
            raise ValueError('The uploaded file is empty.')

        # Perform the selected analyses.
        results = analyse_text(text, analyses)

        # Save results to Firestore.
        file_ref.set({
            'filename': filename,
            'status': 'completed',
            'results': results
        })

        return jsonify({
            'status': 'completed',
            'filename': filename
        }), 200

    except (UnicodeDecodeError, ValueError) as error:

        file_ref.set({
            'filename': filename,
            'status': 'failed',
            'error': str(error)
        })

        # A permanent file error should not be retried.
        return jsonify({
            'status': 'failed',
            'error': str(error)
        }), 200
        
    
    except Exception as error:

        # Find out whether this is the first attempt or the retry.
        retry_count = int(
            request.headers.get('X-CloudTasks-TaskRetryCount', '0')
        )

        logging.exception(
            "Unexpected error processing file: %s",
            filename
        )

        if retry_count < 1:

            # First failure: let Cloud Tasks retry.
            file_ref.set({
                'filename': filename,
                'status': 'retrying',
                'error': str(error)
            })

            return jsonify({
                'status': 'retrying',
                'message': 'Processing failed. Retrying.'
            }), 500

        else:

            # Second failure: stop retrying.
            file_ref.set({
                'filename': filename,
                'status': 'failed',
                'error': f'Processing failed after 2 attempts: {error}'
            })

            return jsonify({
                'status': 'failed',
                'message': 'Processing failed after retry.'
            }), 200

@app.route('/health')
def health():
    return {'status': 'healthy'}, 200


if __name__ == '__main__':

    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 8080)),
        debug=False
    )
