import os
from transformers import T5Tokenizer

print("🔹 Step 1: Starting tokenizer test...")

model_path = r"C:\Users\SCO\.cache\huggingface\hub\models--mrm8488--t5-base-finetuned-wikiSQL\snapshots\full_model"

# check if folder exists
if not os.path.exists(model_path):
    print("❌ Model folder not found:", model_path)
    exit()

print("🗂️ Files inside model folder:")
print(os.listdir(model_path))
print("🔹 Step 2: Trying to load tokenizer...")

try:
    tokenizer = T5Tokenizer.from_pretrained(model_path, use_fast=False, legacy=False)
    print("✅ Tokenizer loaded successfully!")
except Exception as e:
    print("❌ Error while loading tokenizer:")
    print(str(e))
