from transformers import T5Tokenizer, T5ForConditionalGeneration
import torch

model_path = r"C:\Users\SCO\.cache\huggingface\hub\models--mrm8488--t5-base-finetuned-wikiSQL\snapshots\full_model"

print("🔹 Loading tokenizer and model...")
tokenizer = T5Tokenizer.from_pretrained(model_path, use_fast=False, legacy=True)
model = T5ForConditionalGeneration.from_pretrained(model_path)

question = "How many people live in Paris?"
input_text = "translate English to SQL: " + question

inputs = tokenizer(input_text, return_tensors="pt")
outputs = model.generate(**inputs)

sql_query = tokenizer.decode(outputs[0], skip_special_tokens=True)
print("\n✅ Generated SQL query:")
print(sql_query)
