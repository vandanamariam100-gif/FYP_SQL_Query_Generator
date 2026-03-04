import os
from transformers import T5Tokenizer, T5ForConditionalGeneration

# Force model path
model_path = r"C:\Users\SCO\.cache\huggingface\hub\models--mrm8488--t5-base-finetuned-wikiSQL\snapshots\full_model"

print("🔹 Loading model from local cache...")
print("🗂️  Model path being used:", model_path)
print("📁 Files in folder:", os.listdir(model_path))

try:
    print("\nStep 1: Loading tokenizer...")
    tokenizer = T5Tokenizer.from_pretrained(model_path, legacy=False, use_fast=False)
    print("✅ Tokenizer loaded successfully!")

    print("\nStep 2: Loading model...")
    model = T5ForConditionalGeneration.from_pretrained(model_path)
    print("✅ Model loaded successfully!")

    # Small test
    question = "Show all employees with a salary greater than 50000"
    input_text = f"translate English to SQL: {question}"
    inputs = tokenizer(input_text, return_tensors="pt")
    outputs = model.generate(**inputs)
    sql_query = tokenizer.decode(outputs[0], skip_special_tokens=True)

    print("\n🧠 Question:", question)
    print("💾 Generated SQL Query:", sql_query)

except Exception as e:
    print("❌ Error:", e)
