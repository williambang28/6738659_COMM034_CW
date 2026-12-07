
import re
import numpy as np
from collections import Counter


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
