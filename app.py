from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def index():
	return render_template('index.html')

if __name__ == '__main__':
	app.run(debug=True, host='0.0.0.0', port=8080)

# result = []
# textfile = open("lib/sample_texts/PrideAndPrejudice.txt", "r", encoding="utf-8").read()
# textfile = textfile.split('*** END OF THE PROJECT GUTENBERG EBOOK', 1)[0]

# result = calculate_statistics(textfile)
# print("Mean: ", result['mean'])	
# print("Mode: ", result['mode'])
# print("Range: ", result['range'])
# print("Standard Deviation: ", result['stdev'])

# print("\n\ntop 30 sentence starts: ")

# result = get_top_30_sentence_starts(textfile)
# for i in range( len(result['top_30_sentence_starts'])):
# 	print(result['top_30_sentence_starts'][i], end=" ")

# print("\n\ntop 50 most frequent words: ")

# result = get_top_50_most_frequent_words(textfile)
# for i in range( len(result['top_50_words'])):
# 	print(result['top_50_words'][i], end=" ")