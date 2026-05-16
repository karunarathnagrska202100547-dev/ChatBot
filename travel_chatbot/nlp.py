import nltk
from nltk.stem import WordNetLemmatizer

lemmatizer = WordNetLemmatizer()

def preprocess(text):

    # Convert to lowercase
    text = text.lower()

    # Tokenize sentence
    tokens = nltk.word_tokenize(text)

    # Lemmatize words
    tokens = [lemmatizer.lemmatize(word) for word in tokens]

    # Remove punctuation
    words = [word for word in tokens if word.isalnum()]

    return " ".join(words)