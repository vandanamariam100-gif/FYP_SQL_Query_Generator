import os
import logging

# Sab se pehle warnings ko mute karein (Imports se pehle)
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TRANSFORMERS_VERBOSITY'] = 'error'
os.environ['PYTHONWARNINGS'] = 'ignore'

import torch
import warnings
warnings.filterwarnings("ignore")

from transformers import T5Tokenizer, T5ForConditionalGeneration
import json

# Paths setup
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "v23_final_model") 
TABLES_PATH = os.path.join(BASE_DIR, "tables.json")

print("⏳ Initializing Original FYP Model (V23)...")
tokenizer = T5Tokenizer.from_pretrained("t5-base", model_max_length=512)
model = T5ForConditionalGeneration.from_pretrained(MODEL_PATH)
print("✅ Model Loaded. Mapping logic active.")

def get_schema_details(db_id):
    try:
        with open(TABLES_PATH, 'r') as f:
            data = json.load(f)
            for db in data:
                if db['db_id'].lower() == db_id.lower().strip():
                    schema_parts = []
                    for i, t_name in enumerate(db['table_names_original']):
                        cols = [c[1] for c in db['column_names_original'] if c[0] == i]
                        schema_parts.append(f"{t_name} : {', '.join(cols)}")
                    return " | ".join(schema_parts)
    except:
        pass
    return "" 

def get_sql_query(user_query, db_id):
    schema = get_schema_details(db_id)
    
    # Humne prompt ko mazeed technical kiya hai taake model 'Natural Language' mode se nikle
    input_text = f"Task: Convert English to SQL Syntax | Schema: {schema} | Query: {user_query}"
    
    inputs = tokenizer(input_text, return_tensors="pt", truncation=True, max_length=512)
    
    with torch.no_grad():
        outputs = model.generate(
            input_ids=inputs["input_ids"],
            max_length=150,
            num_beams=5,             
            num_return_sequences=1,
            # 'Temperature' ko bilkul khatam kar diya (0.0) taake model 'tukkay' na mare
            temperature=0.0,         
            do_sample=False,         # No randomness, pick only highest probability
            # 'Repetition Penalty' ko barhaya taake wo user ke English words ko copy na kare
            repetition_penalty=2.5,  
            # 'Length Penalty' kam ki taake choti aur concise SQL banaye
            length_penalty=0.5,      
            early_stopping=True
        )
    
    # Sirf decode karna hai, koi replace() nahi use kiya
    final_sql = tokenizer.decode(outputs[0], skip_special_tokens=True).strip().upper()
    return final_sql