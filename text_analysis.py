
import re
import numpy as np
from collections import Counter

STOP_WORDS = {
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves",
    "you", "your", "yours", "yourself", "yourselves", "he", "him",
    "his", "himself", "she", "her", "hers", "herself", "it", "its",
    "itself", "they", "them", "their", "theirs", "themselves",
    "what", "which", "who", "whom", "this", "that", "these", "those",
    "am", "is", "are", "was", "were", "be", "been", "being", "have",
    "has", "had", "having", "do", "does", "did", "doing", "a", "an",
    "the", "and", "but", "if", "or", "because", "as", "until", "while",
    "of", "at", "by", "for", "with", "about", "against", "between",
    "into", "through", "during", "before", "after", "above", "below",
    "to", "from", "up", "down", "in", "out", "on", "off", "over",
    "under", "again", "further", "then", "once", "here", "there",
    "when", "where", "why", "how", "all", "any", "both", "each",
    "few", "more", "most", "other", "some", "such", "no", "nor",
    "not", "only", "own", "same", "so", "than", "too", "very",
    "s", "t", "can", "will", "just", "don", "should", "now"
}


def split_sentences(textfile):
    """Split text into non-empty sentences."""
    sentences = re.split(r'[.!?]+', textfile)

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


def get_words(text):
    """Extract words, ignoring punctuation and case."""
    return re.findall(r"[a-zA-Z]+(?:'[a-zA-Z]+)?", text.lower())


def is_valid_word(word):
    """Check whether a string contains only letters."""
    return bool(re.fullmatch(r'[a-zA-Z]+', word))


def get_top_30_sentence_starts(textfile):

    if not textfile or not textfile.strip():
        return None

    sentences = split_sentences(textfile)

    sentence_starts = []

    for sentence in sentences:
        words = get_words(sentence)

        if words:
            sentence_starts.append(words[0])

    counts = Counter(sentence_starts)

    top_30 = [
        word for word, count in counts.most_common(30)
    ]

    return {
        'top_30_sentence_starts': top_30
    }



def get_top_50_most_frequent_words(textfile):

    if not textfile or not textfile.strip():
        return None

    words = get_words(textfile)

    # Split contractions into individual tokens and remove stop words.
    words = [
        part
        for word in words
        for part in word.split("'")
        if part and part not in STOP_WORDS
    ]

    counts = Counter(words)

    top_50 = [
        word for word, count in counts.most_common(50)
    ]

    return {
        'top_50_words': top_50
    }


def calculate_statistics(textfile):

    if not textfile or not textfile.strip():
        return None

    sentences = split_sentences(textfile)

    lengths = [
        len(get_words(sentence))
        for sentence in sentences
    ]

    if not lengths:
        return None

    mean = np.mean(lengths)
    mode = Counter(lengths).most_common(1)[0][0]
    range_val = max(lengths) - min(lengths)
    stdev = np.std(lengths)

    return {
        'mean': mean,
        'mode': mode,
        'range': range_val,
        'stdev': stdev
    }
