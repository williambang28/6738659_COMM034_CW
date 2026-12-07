
import os
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename

from text_analysis import (
    calculate_statistics,
    get_top_30_sentence_starts,
    get_top_50_most_frequent_words
)

app = Flask(__name__)

# Maximum upload size: 5 MB
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024


@app.route('/', methods=['GET', 'POST'])
def index():

    if request.method == 'GET':
        return render_template('index.html')

    # Retrieve uploaded file
    uploaded_file = request.files.get('file')

    if not uploaded_file or uploaded_file.filename == '':
        return render_template(
            'index.html',
            error="Please upload a text file."
        )

    # Check file extension
    if not uploaded_file.filename.lower().endswith('.txt'):
        return render_template(
            'index.html',
            error="Only .txt files are supported."
        )

    # Retrieve selected analyses
    selected_analyses = request.form.getlist('analyses')

    if not selected_analyses:
        return render_template(
            'index.html',
            error="Please select at least one analysis."
        )

    # Read uploaded file
    try:
        textfile = uploaded_file.read().decode('utf-8-sig')
    except UnicodeDecodeError:
        return render_template(
            'index.html',
            error="Unable to read file. Please upload a UTF-8 text file."
        )

    if not textfile.strip():
        return render_template(
            'index.html',
            error="The uploaded file is empty."
        )

    # Store results
    results = {}

    # Run selected analyses
    if 'statistics' in selected_analyses:
        results['statistics'] = calculate_statistics(textfile)

    if 'sentence_starts' in selected_analyses:
        results['sentence_starts'] = get_top_30_sentence_starts(textfile)

    if 'frequent_words' in selected_analyses:
        results['frequent_words'] = get_top_50_most_frequent_words(textfile)

    filename = secure_filename(uploaded_file.filename)

    return render_template(
        'index.html',
        results=results,
        filename=filename
    )


@app.route('/health')
def health():
    return {'status': 'healthy'}, 200


@app.errorhandler(413)
def file_too_large(error):
    return render_template(
        'index.html',
        error="File is too large. Maximum upload size is 5 MB."
    ), 413


if __name__ == '__main__':
    app.run(
        debug=False,
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 8080))
    )
