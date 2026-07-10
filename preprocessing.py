import re
import nltk

from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

# ===========================
# Download required resources
# ===========================

resources = {
    "corpora/stopwords": "stopwords",
    "corpora/wordnet": "wordnet",
    "corpora/omw-1.4": "omw-1.4"
}

for path, name in resources.items():
    try:
        nltk.data.find(path)
    except LookupError:
        nltk.download(name)

# ===========================
# Initialize NLP tools
# ===========================

lemmatizer = WordNetLemmatizer()
stop_words = set(stopwords.words("english"))

# ===========================
# Text preprocessing
# ===========================

def preprocess_text(text):
    """
    Preprocess text for TF-IDF.

    Steps:
    1. Lowercase
    2. Remove punctuation
    3. Tokenize using regex
    4. Remove stopwords
    5. Lemmatize
    """

    if not isinstance(text, str):
        return ""

    # Lowercase
    text = text.lower()

    # Keep only letters
    text = re.sub(r"[^a-z\s]", " ", text)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text).strip()

    # Tokenization (NO punkt required)
    tokens = re.findall(r"\b[a-z]+\b", text)

    cleaned_tokens = []

    for token in tokens:

        if token in stop_words:
            continue

        if len(token) < 2:
            continue

        token = lemmatizer.lemmatize(token)

        cleaned_tokens.append(token)

    return " ".join(cleaned_tokens)


if __name__ == "__main__":

    sentence = "How can I reset my banking account password?"

    print("Original:")
    print(sentence)

    print("\nProcessed:")
    print(preprocess_text(sentence))