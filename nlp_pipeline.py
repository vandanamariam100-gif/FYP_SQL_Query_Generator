import spacy
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import nltk

# Download dependencies if not present
nltk.download("punkt", quiet=True)
nltk.download("stopwords", quiet=True)

# Load SpaCy English model
nlp = spacy.load("en_core_web_sm")

# --- Function 1: Clean & Tokenize ---
def clean_and_tokenize(text):
    text = text.lower()
    tokens = word_tokenize(text)
    stop_words = set(stopwords.words("english"))
    filtered_tokens = [word for word in tokens if word.isalnum() and word not in stop_words]
    return filtered_tokens

# --- Function 2: Extract Entities (like countries, names, etc.) ---
def extract_entities(text):
    doc = nlp(text)
    entities = [(ent.text, ent.label_) for ent in doc.ents]
    return entities

# Test run
if __name__ == "__main__":
    query = "Show me total population of France"
    print("🧠 Original:", query)
    print("🔤 Cleaned tokens:", clean_and_tokenize(query))
    print("🏷️  Entities:", extract_entities(query))
