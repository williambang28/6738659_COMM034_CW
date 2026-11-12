import numpy as np
import re



def is_valid_word(word):
    cleaned = re.sub(r'[^\w\s]', '', word)
    return cleaned.isalpha()



def get_top_30_sentence_starts(textfile):
    
	if not textfile:
		return None, "Error: Empty list."
	textfile = [sentence.strip() for sentence in textfile.split('.')]

	sentence_starts = []
	for i in range(len(textfile)):
		if is_valid_word(textfile[i]) and is_valid_word(textfile[i][-1]):
			sentence_starts.append(textfile[i].split(" ")[0].strip('"\'“”‘’'))

	counts = {}
	for start in sentence_starts:
		counts[start] = counts.get(start, 0) + 1

	top_30_sentence_starts_words = [
		word for word, count in sorted(counts.items(), key=lambda x: x[1], reverse=True)[:30]
	]

	return {
    	'top_30_sentence_starts': top_30_sentence_starts_words
    }



def get_top_50_most_frequent_words(textfile):
    
	if not textfile:
		return None, "Error: Empty list."
	textfile = [sentence.strip() for sentence in textfile.split('.')]

	words = []
	for i in range(len(textfile)):
		if textfile[i].strip() and is_valid_word(textfile[i][0]) and is_valid_word(textfile[i][-1]):
			words.extend(sentence.strip("\'“”‘’") for sentence in textfile[i].split(' '))

	counts = {}
	for start in words:
		counts[start] = counts.get(start, 0) + 1
	
	top_50_most_frequent = [
    	word for word, count in sorted(counts.items(), key=lambda x: x[1], reverse=True)[:50]
	]

	return {
    	'top_50_words': top_50_most_frequent
	}



def calculate_statistics(textfile):
    
	if not textfile:
		return None, "Error: Empty list."
	textfile = [
    	sentence.strip() for sentence in textfile.split('.') 
    ]

	lengths = []
	for i in range(len(textfile)):
		lengths.append(len(textfile[i].split(" ")))

	mean = np.mean(lengths)
	mode = np.bincount(lengths).argmax()
	range_val = max(lengths) - min(lengths)
	stdev = np.std(lengths)

	return {
		'mean': mean,
		'mode': mode,
		'range': range_val,
		'stdev': stdev
	}