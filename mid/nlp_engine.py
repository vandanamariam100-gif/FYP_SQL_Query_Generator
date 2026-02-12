import torch
import re
import warnings
import logging
from transformers import AutoModelWithLMHead, AutoTokenizer

warnings.filterwarnings("ignore")
logging.getLogger("transformers").setLevel(logging.ERROR)

try:
    model_name = "mrm8488/t5-base-finetuned-wikiSQL"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelWithLMHead.from_pretrained(model_name)
except Exception as e:
    print(f"❌ Error loading model: {e}")

def preprocess_text(text):
    stopwords = ["please", "kindly", "tell", "me", "the", "a", "an", "can", "you", "show", "give", "of", "to", "for", "is", "in"]
    words = text.split()
    filtered_words = [w for w in words if w.lower() not in stopwords]
    return " ".join(filtered_words)

# --- 🔥 MAIN UPDATE: SMART ENTITY EXTRACTION 🔥 ---
def extract_entities(sql_query):
    entities = {}
    
    # --- 1. FIND VALUES (Numbers like 50000) ---
    # Attempt A: Standard SQL (= 50000)
    val_match = re.search(r"=\s*(\d+)", sql_query)
    if val_match:
        entities['Value'] = val_match.group(1)
    else:
        # Attempt B (Fallback): Kahin bhi number dikhe (jaise 'Ali 50000')
        val_loose = re.search(r"\b(\d{3,})\b", sql_query) # Kam se kam 3 digits hon
        if val_loose:
            entities['Value'] = val_loose.group(1)

    # --- 2. FIND NAMES (Text like Ali) ---
    # Attempt A: Quotes mein ('Ali')
    name_match = re.search(r"'([^']*)'", sql_query)
    if name_match:
        entities['Name'] = name_match.group(1)
    else:
        # Attempt B (Fallback): Quotes nahi hain? (Salary = Ali)
        # Dhoondo: '=' ke baad pehla shabd jo Number nahi hai
        name_loose = re.search(r"=\s*([a-zA-Z]+)", sql_query)
        if name_loose:
            word = name_loose.group(1)
            # Ye ensure karo ke wo SQL keyword na ho
            if word.lower() not in ["select", "from", "where", "update", "set", "delete"]:
                entities['Name'] = word

    # --- 3. FIND COLUMNS ---
    # Attempt A: Update ke baad wala column (SET salary =)
    if "UPDATE" in sql_query.upper():
        update_col = re.search(r"SET\s+(\w+)", sql_query, re.IGNORECASE)
        if update_col:
            entities['Target_Column'] = update_col.group(1)
    
    # Attempt B: Select ke baad wala
    elif "SELECT" in sql_query.upper():
        sel_col = re.search(r"SELECT\s+([^\s,]+)", sql_query, re.IGNORECASE)
        if sel_col:
            col = sel_col.group(1)
            # Agar 'Update' galti se select ke baad aa gaya to ignore karo
            if "Update" not in col and "*" not in col:
                entities['Target_Column'] = col

    return entities

def check_rule_based(text):
    text_lower = text.lower()
    
    if "all employees" in text_lower:
        return "SELECT * FROM Employees"
    
    if "update" in text_lower and "salary" in text_lower:
        match = re.search(r"of\s+(\w+)\s+to\s+(\d+)", text_lower)
        if match:
            return f"UPDATE employees SET salary = {match.group(2)} WHERE name = '{match.group(1)}'"

    if "delete" in text_lower:
        match = re.search(r"delete\s+(?:employee\s+)?(\w+)", text_lower)
        if match:
            return f"DELETE FROM employees WHERE name = '{match.group(1)}'"
            
    return None

def get_conversion_results(query):
    clean_text = preprocess_text(query)
    options = []
    method_used = "Deep Learning Model (T5)"

    rule_sql = check_rule_based(query)
    if rule_sql:
        options.append(rule_sql)
        method_used = "Hybrid (Rule + AI)"

    input_text = "translate English to SQL: %s </s>" % clean_text
    features = tokenizer([input_text], return_tensors='pt')

    outputs = model.generate(
        input_ids=features['input_ids'], 
        attention_mask=features['attention_mask'],
        num_beams=15,
        num_return_sequences=3,
        max_length=64
    )
    
    for output in outputs:
        sql = tokenizer.decode(output, skip_special_tokens=True)
        if sql not in options:
            options.append(sql)
            
    return {
        "cleaned_text": clean_text,
        "generated_options": options[:3], 
        "method": method_used
    }