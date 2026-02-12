from datasets import load_dataset

# Dataset load karein
dataset = load_dataset("wikisql")

# 1. Dekhein ki data kis hisaab se split hua hai (Train, Test, Validation)
print("Splits:", dataset.keys())

# 2. Columns check karein (Jaise question, sql, table info)
print("Columns:", dataset['train'].column_names)

# 3. Ek sample row print karke dekhein
print("Sample Data:", dataset['train'][0])