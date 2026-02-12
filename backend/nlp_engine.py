import warnings
import logging
import torch
from transformers import AutoModelWithLMHead, AutoTokenizer

# --- 1. SYSTEM CONFIGURATION (Warnings Hide) ---
warnings.filterwarnings("ignore")
logging.getLogger("transformers").setLevel(logging.ERROR)

print("🔄 System Initializing... (Loading NLP Model)")

# --- 2. LOAD MODEL (AI Brain) ---
try:
    model_name = "mrm8488/t5-base-finetuned-wikiSQL"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelWithLMHead.from_pretrained(model_name)
    print("✅ Hybrid System Ready (Auto-Switching: Rule vs AI)!\n")
except Exception as e:
    print(f"❌ Error loading model: {e}")

# --- TASK 1: STOPWORDS REMOVAL (Cleaning) ---
def preprocess_text(text):
    """
    Sentence se faltu words hatana taaki model confuse na ho.
    """
    stopwords = ["please", "kindly", "tell", "me", "the", "a", "an", "can", "you", "give", "show"]
    words = text.split()
    # Sirf wo words rakho jo stopwords nahi hain
    filtered_words = [w for w in words if w.lower() not in stopwords]
    return " ".join(filtered_words)

# --- TASK 2: TOKENIZATION (Breaking text) ---
def show_tokens(text):
    """
    Viva mein dikhane ke liye ki model text ko kaise todta hai.
    """
    return tokenizer.tokenize(text)

# --- TASK 3: RULE-BASED LOGIC (The "Shortcuts") ---
def check_rule_based(text):
    """
    Common questions ke liye 100% accurate jawab (Model ko skip karke).
    """
    text_lower = text.lower()
    
    # Rule 1: Show all data
    if "all employees" in text_lower or "list employees" in text_lower:
        return "SELECT * FROM Employees"
    
    # Rule 2: Show only names
    if "names" in text_lower and "employees" in text_lower:
        return "SELECT Name FROM Employees"
    
    # Rule 3: Salary Report (Generic)
    if "salary" in text_lower and "report" in text_lower:
        return "SELECT Name, Salary FROM Employees"

    return None  # Koi rule match nahi hua

# --- TASK 4: ENTITY EXTRACTION (Post-Processing) ---
def extract_entities(sql_query):
    """
    SQL se pata lagana ki user ne kis "Name" ya "Value" ki baat ki.
    """
    if "WHERE" in sql_query:
        try:
            condition_part = sql_query.split("WHERE")[1].strip()
            if "=" in condition_part:
                return condition_part.split("=")[1].strip()
        except:
            pass
    return "None"

# --- TASK 5: MAIN INTELLIGENT GENERATOR (The Brain) ---
def generate_sql_options(query):
    """
    Ye function Khud decide karega:
    1. Pehle Rule check karo.
    2. Agar Rule mila -> Wahi return kardo (Fast).
    3. Agar Rule nahi mila -> Model (T5) se pucho (Smart).
    """
    
    # Step 1: Cleaning
    clean_query = preprocess_text(query)
    
    # --- DECISION 1: RULE BASED CHECK ---
    rule_sql = check_rule_based(query)
    
    if rule_sql:
        print(f"⚡ [DECISION]: Rule Match Found! Using Pre-defined Logic.")
        return [rule_sql], clean_query 
    
    # --- DECISION 2: AI MODEL (T5) ---
    print(f"🧠 [DECISION]: No Rule Match. Running Deep Learning Model...")
    
    input_text = "translate English to SQL: %s </s>" % clean_query
    features = tokenizer([input_text], return_tensors='pt')

    # UPDATED LOGIC: Creativity ON + Duplicate Removal
    outputs = model.generate(
        input_ids=features['input_ids'], 
        attention_mask=features['attention_mask'],
        num_beams=10,             # Zyada sochega
        num_return_sequences=3,   # 3 alag raste dhundega
        max_length=64,
        do_sample=True,           # Creativity Enable
        top_k=50,
        temperature=0.7,          # Thoda variation laayega
        early_stopping=True
    )
    
    options = []
    for output in outputs:
        sql = tokenizer.decode(output, skip_special_tokens=True)
        # Duplicate Removal: Agar same query pehle aa chuki hai to dobara add mat karo
        if sql not in options:
            options.append(sql)
            
    return options, clean_query

# --- VIVA / TESTING BLOCK ---
if __name__ == "__main__":
    # ==========================================
    # INPUT: Yahan apni Marzi ki Query likhein
    # ==========================================
    
    # Example Query
    raw_q = "Please show me the salary of Ali"
    
    print("\n" + "="*60)
    print(f"🗣️  USER QUERY:  '{raw_q}'")
    print("="*60)
    
    # 1. Generate Options (Code khud decide karega Rule ya Model)
    sql_options, cleaned_text = generate_sql_options(raw_q)
    
    # 2. Show Cleaning Process
    print(f"\n🔹 Step 1: Stopwords Removal")
    print(f"   Original: {raw_q}")
    print(f"   Cleaned:  {cleaned_text}")
    
    # 3. Show Tokenization
    print(f"\n🔹 Step 2: Tokenization (T5 Breakdown)")
    tokens = show_tokens(cleaned_text)
    print(f"   Tokens: {tokens}")
    
    # 4. Show Generated SQLs & Entities
    print(f"\n🔹 Step 3: Final SQL Generation & Analysis")
    
    if not sql_options:
        print("   [!] No SQL Generated.")
    else:
        for i, sql in enumerate(sql_options, 1):
            entity = extract_entities(sql)
            print(f"   Option {i}: {sql}")
            if entity != "None":
                print(f"      ↳ Entity Detected: {entity}")
            else:
                print(f"      ↳ Entity Detected: None (Global Query)")

    print("\n" + "="*60)