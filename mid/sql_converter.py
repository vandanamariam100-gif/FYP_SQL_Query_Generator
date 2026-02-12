from datasets import load_dataset

# Load WikiSQL dataset
dataset = load_dataset("wikisql")

# Print info for sanity check
print("First train row:\n", dataset["train"][0])
print("First validation row:\n", dataset["validation"][0])
print("Columns:", dataset["train"].column_names)
print("Number of training examples:", len(dataset["train"]))

# Save dataset to disk for later preprocessing
dataset.save_to_disk("wikisql_dataset")
print("Dataset saved to 'wikisql_dataset' folder.")
