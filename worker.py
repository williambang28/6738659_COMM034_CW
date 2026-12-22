import os
import logging
import hashlib
import time
import uuid
import threading

from datetime import datetime, timedelta, timezone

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

def claim_cache(content_hash, requested_analyses, owner):

    cache_ref = (
        db.collection('analysis_cache')
        .document(content_hash)
    )

    transaction = db.transaction()

    @firestore.transactional
    def claim_transaction(transaction):

        document = cache_ref.get(transaction=transaction)

        now = datetime.now(timezone.utc)

        if document.exists:

            cached_data = document.to_dict()
            cached_results = cached_data.get('results', {})

            missing_analyses = [
                analysis for analysis in requested_analyses
                if analysis not in cached_results
            ]

            # Everything requested is already cached.
            if not missing_analyses:
                return 'cached', cached_results

            # Another worker currently owns this hash.
            lease = cached_data.get('lease_expires_at')

            if (
                cached_data.get('status') == 'processing'
                and lease
                and lease > now
                and cached_data.get('lock_owner') != owner
            ):
                return 'busy', cached_results

            # No active owner, or the previous lease expired.
            transaction.set(cache_ref, {
                'status': 'processing',
                'lock_owner': owner,
                'lease_expires_at': now + timedelta(minutes=2),
                'updated_at': firestore.SERVER_TIMESTAMP
            }, merge=True)

            return 'claimed', cached_results

        # First worker to create this cache entry claims it.
        transaction.create(cache_ref, {
            'content_hash': content_hash,
            'status': 'processing',
            'lock_owner': owner,
            'lease_expires_at': now + timedelta(minutes=2),
            'results': {},
            'created_at': firestore.SERVER_TIMESTAMP
        })

        return 'claimed', {}

    return cache_ref, claim_transaction(transaction)

def wait_for_cache(content_hash, requested_analyses, owner):

    start_time = time.time()

    while time.time() - start_time < 240:

        cache_ref, (status, cached_results) = claim_cache(
            content_hash,
            requested_analyses,
            owner
        )

        if status == 'cached':
            return cache_ref, cached_results, True

        if status == 'claimed':
            return cache_ref, cached_results, False

        # Another worker owns the cache entry.
        time.sleep(2)

    raise TimeoutError(
        'Timed out waiting for another worker to finish analysis.'
    )

def save_cache_results(cache_ref, owner, combined_results):

    transaction = db.transaction()

    @firestore.transactional
    def save_transaction(transaction):

        document = cache_ref.get(transaction=transaction)

        if not document.exists:
            raise RuntimeError('Cache document disappeared.')

        cached_data = document.to_dict()

        if cached_data.get('lock_owner') != owner:
            raise RuntimeError(
                'Worker no longer owns the cache lock.'
            )

        transaction.update(cache_ref, {
            'status': 'completed',
            'results': combined_results,
            'updated_at': firestore.SERVER_TIMESTAMP,
            'lock_owner': firestore.DELETE_FIELD,
            'lease_expires_at': firestore.DELETE_FIELD
        })

    save_transaction(transaction)

def release_cache_lock(cache_ref, owner):

    transaction = db.transaction()

    @firestore.transactional
    def release_transaction(transaction):

        document = cache_ref.get(transaction=transaction)

        if not document.exists:
            return

        cached_data = document.to_dict()

        # Only the current owner can release the lock.
        if cached_data.get('lock_owner') == owner:

            transaction.update(cache_ref, {
                'status': 'completed'
                if cached_data.get('results')
                else 'failed',
                'lock_owner': firestore.DELETE_FIELD,
                'lease_expires_at': firestore.DELETE_FIELD,
                'updated_at': firestore.SERVER_TIMESTAMP
            })

    release_transaction(transaction)

def renew_cache_lease(cache_ref, owner, stop_event):

    while not stop_event.wait(30):

        transaction = db.transaction()

        @firestore.transactional
        def renew_transaction(transaction):

            document = cache_ref.get(transaction=transaction)

            if not document.exists:
                return False

            cached_data = document.to_dict()

            if cached_data.get('lock_owner') != owner:
                return False

            transaction.update(cache_ref, {
                'lease_expires_at': (
                    datetime.now(timezone.utc)
                    + timedelta(minutes=2)
                )
            })

            return True

        try:
            if not renew_transaction(transaction):
                logging.warning(
                    "Cache lease lost for %s", cache_ref.id
                )
                return

        except Exception:
            logging.exception("Failed to renew cache lease.")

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
    
    cache_ref = None
    owner = None
    
    try:

        # Retrieve file from Cloud Storage.
        bucket = storage_client.bucket(BUCKET_NAME)
        blob = bucket.blob(blob_name)

        content = blob.download_as_bytes()

        text = content.decode('utf-8-sig')

        if not text.strip():
            raise ValueError('The uploaded file is empty.')

        # Calculate the SHA-256 hash of the original file contents.
        content_hash = hashlib.sha256(content).hexdigest()

        # Generate a unique ID for this worker.
        owner = str(uuid.uuid4())

        # Attempt to claim the cache entry or retrieve existing results.
        cache_ref, cached_results, cache_hit = wait_for_cache(
            content_hash,
            analyses,
            owner
        )

        if cache_hit:

            # All requested analyses were already cached.
            combined_results = cached_results
            cache_status = 'cached'

        else:

            # Identify analyses that are not already cached.
            missing_analyses = [
                analysis for analysis in analyses
                if analysis not in cached_results
            ]

            # Start renewing the cache lease during analysis.
            stop_event = threading.Event()

            heartbeat = threading.Thread(
                target=renew_cache_lease,
                args=(cache_ref, owner, stop_event),
                daemon=True
            )

            heartbeat.start()

            try:

                # Perform only the missing analyses.
                new_results = analyse_text(text, missing_analyses)

            finally:

                # Stop renewing once analysis finishes.
                stop_event.set()
                heartbeat.join()

            # Combine cached and newly calculated results.
            combined_results = {
                **cached_results,
                **new_results
            }

            # Save the results and release the cache lock.
            save_cache_results(
                cache_ref,
                owner,
                combined_results
            )

            cache_status = (
                'partially_cached'
                if cached_results
                else 'analysed'
            )

        # Only return the analyses requested for this upload.
        results = {
            analysis: combined_results[analysis]
            for analysis in analyses
        }

        # Save results against this individual uploaded file.
        file_ref.set({
            'filename': filename,
            'status': 'completed',
            'content_hash': content_hash,
            'cache_status': cache_status,
            'results': results
        })

        return jsonify({
            'status': 'completed',
            'filename': filename
        }), 200

    except (UnicodeDecodeError, ValueError) as error:

        # Release the cache lock if this worker owns it.
        if cache_ref is not None and owner is not None:
            try:
                release_cache_lock(cache_ref, owner)
            except Exception:
                logging.exception("Failed to release cache lock.")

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

        # Release the cache lock if this worker owns it.
        if cache_ref is not None and owner is not None:
            try:
                release_cache_lock(cache_ref, owner)
            except Exception:
                logging.exception("Failed to release cache lock.")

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
