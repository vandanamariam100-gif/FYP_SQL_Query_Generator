import os
from transformers import T5Tokenizer
from sentencepiece import SentencePieceProcessor

print("🔹 Manual tokenizer loader started...")

model_dir = r"C:\Users\SCO\.cache\huggingface\hub\models--mrm8488--t5-base-finetuned-wikiSQL\snapshots\full_model"
sp_model_path = os.path.join(model_dir, "spiece.model")

if not os.path.exists(sp_model_path):
    print("❌ spiece.model not found at:", sp_model_path)
    exit()

print("✅ Found spiece.model — loading SentencePiece manually...")

# Step 1: Load SentencePiece model directly
sp = SentencePieceProcessor()
sp.Load(sp_model_path)

print("✅ SentencePiece model loaded.")

# Step 2: Build a simple tokenizer wrapper
print("🔹 Building custom T5 tokenizer...")
tokenizer = T5Tokenizer(vocab_file=sp_model_path)
print("✅ Custom tokenizer ready!")

# Test encode-decode
text = "What is the population of France?"
tokens = tokenizer.encode(text, return_tensors=None)
decoded = tokenizer.decode(tokens)

print("🧠 Input:", text)
print("🔢 Tokens:", tokens[:20])
print("🔤 Decoded:", decoded)
