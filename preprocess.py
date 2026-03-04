from datasets import load_from_disk
from transformers import AutoTokenizer

# Load dataset from disk
dataset = load_from_disk("wikisql_dataset")

# Load tokenizer (T5 small for example)
tokenizer = AutoTokenizer.from_pretrained("t5-small")

# Preprocessing function
def preprocess(examples):
    input_texts = []
    target_texts = []

    for question, table, sql in zip(examples["question"], examples["table"], examples["sql"]):
        table_text = " | ".join(table["header"])
        input_text = f"question: {question} | table: {table_text}"
        target_text = sql["human_readable"]
        input_texts.append(input_text)
        target_texts.append(target_text)

    model_inputs = tokenizer(input_texts, max_length=128, truncation=True, padding="max_length")
    with tokenizer.as_target_tokenizer():
        labels = tokenizer(target_texts, max_length=128, truncation=True, padding="max_length")
    model_inputs["labels"] = labels["input_ids"]
    return model_inputs

# Apply preprocessing
tokenized_dataset = dataset.map(preprocess, batched=True)

# Save tokenized dataset
tokenized_dataset.save_to_disk("tokenized_wikisql")
print("Preprocessing done! Dataset saved to 'tokenized_wikisql'.")
