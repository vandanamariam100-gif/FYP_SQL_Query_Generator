# query_handler.py
from nlp_pipeline import clean_and_tokenize, extract_entities
from hf_model import generate_sql_from_model
from rule_based import generate_sql_options
from mapping import table_mapping, column_mapping

print("\n💬 Enter your natural language query:")
user_query = input("👉 ")

# Step 1: NLP preprocessing
print(f"\n🟢 Original Query: {user_query}")
tokens = clean_and_tokenize(user_query)
entities = extract_entities(user_query)
print(f"🔤 Cleaned tokens: {tokens}")
print(f"🏷️  Entities: {entities}")

# Step 2: Determine type (simple vs complex)
comparative_keywords = ["greater", "less", "above", "below", "between", "more", "under"]
is_simple = any(word in user_query.lower() for word in comparative_keywords)

# Step 3: Generate SQL options
if is_simple:
    print("⚙️ Detected Simple Query → Using Rule-based logic...")
    sql_options = generate_sql_options(tokens, entities, table_mapping, column_mapping)
else:
    print("⚙️ Detected Complex Query → Using Transformer model...")
    sql_from_model = generate_sql_from_model(user_query)

    # Generate 3 variant options from model output (for ambiguity demo)
    sql_options = [
        sql_from_model,
        sql_from_model.replace("SELECT", "SELECT DISTINCT"),
        sql_from_model.replace("SELECT", "SELECT TOP 10")
    ]

# Step 4: Display SQL options
print("\n🟢 Generated SQL Options:")
for i, sql in enumerate(sql_options, 1):
    print(f"   Option {i}: {sql}")
