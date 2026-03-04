from transformers import Trainer, TrainingArguments, AutoModelForSeq2SeqLM, AutoTokenizer
from datasets import load_from_disk

# Load tokenized datasets
train_dataset = load_from_disk("tokenized_wikisql/train")
eval_dataset = load_from_disk("tokenized_wikisql/validation")

# Load model and tokenizer
model = AutoModelForSeq2SeqLM.from_pretrained("t5-small")  # ya apna model
tokenizer = AutoTokenizer.from_pretrained("t5-small")

# Training arguments
training_args = TrainingArguments(
    output_dir="outputs",
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    num_train_epochs=3,
    logging_steps=10,
    save_steps=500,
    save_total_limit=2,
    report_to="none"
)

# Trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
    tokenizer=tokenizer
)

# 🔥 Resume training from last checkpoint
trainer.train(resume_from_checkpoint="outputs/checkpoint-19000")
