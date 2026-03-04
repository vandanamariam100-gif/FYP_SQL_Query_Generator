from transformers import T5Tokenizer, T5ForConditionalGeneration
import torch
from mapping import table_mapping, column_mapping

def load_model_and_tokenizer():
    model_name = "mrm8488/t5-base-finetuned-wikiSQL"
    print("⏳ Loading model and tokenizer...")
    device = torch.device("cpu")
    tokenizer = T5Tokenizer.from_pretrained(model_name, legacy=False)
    model = T5ForConditionalGeneration.from_pretrained(model_name).to(device)
    print("✅ Model and tokenizer loaded.")
    return tokenizer, model, device

def generate_sql_from_model(query):
    tokenizer, model, device = load_model_and_tokenizer()
    input_text = "translate English to SQL: " + query
    inputs = tokenizer(input_text, return_tensors="pt").to(device)
    outputs = model.generate(**inputs, max_length=64)
    sql_query = tokenizer.decode(outputs[0], skip_special_tokens=True)

    # --- Apply mapping (so AI SQL matches your DB) ---
    for eng, db_table in table_mapping.items():
        sql_query = sql_query.replace(eng, db_table)
    for eng_col, db_col in column_mapping.items():
        sql_query = sql_query.replace(eng_col, db_col)

    return sql_query
