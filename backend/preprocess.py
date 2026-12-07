import re
import spacy
from nltk.corpus import stopwords

nlp = spacy.load("en_core_web_sm", disable=["ner", "parser"])
STOP_WORDS = set(stopwords.words("english"))


def clean_text(text):
    """Basic cleaning: lowercase, remove links, emails, phones, symbols."""
    text = text.lower()
    text = re.sub(r"http\S+|www\.\S+", " ", text)              # links
    text = re.sub(r"[\w\.-]+@[\w\.-]+\.\w+", " ", text)         # emails
    text = re.sub(r"(?:\+91[\s-]?)?[6-9]\d{9}", " ", text)      # phone numbers
    text = re.sub(r"[^a-z0-9+#.\s]", " ", text)                 # keep + # . for c++, c#, node.js
    text = re.sub(r"(?<!\w)\.|\.(?!\w)", " ", text)             # remove dots at word edges
    text = re.sub(r"\s+", " ", text).strip()                    # extra spaces
    return text


def remove_stopwords_and_lemmatize(text):
    """Remove common words and reduce words to their base form."""
    doc = nlp(text)
    words = []
    for token in doc:
        if token.text in STOP_WORDS:
            continue
        if token.is_space or len(token.text) < 2 and token.text not in ("c", "r"):
            continue
        words.append(token.lemma_)
    return " ".join(words)


def preprocess(text):
    """Returns both versions: (cleaned_text, processed_text)."""
    cleaned = clean_text(text)
    processed = remove_stopwords_and_lemmatize(cleaned)
    return cleaned, processed