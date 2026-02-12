from transformers import AutoModelWithLMHead, AutoTokenizer

# 1. Model aur Tokenizer load kar rahe hain
tokenizer = AutoTokenizer.from_pretrained("mrm8488/t5-base-finetuned-wikiSQL")
model = AutoModelWithLMHead.from_pretrained("mrm8488/t5-base-finetuned-wikiSQL")

def get_sql(query):
    # T5 model ko input isi format mein chahiye hota hai
    input_text = "translate English to SQL: %s </s>" % query
    
    features = tokenizer([input_text], return_tensors='pt')
    
    output = model.generate(input_ids=features['input_ids'], 
                            attention_mask=features['attention_mask'])
    
    return tokenizer.decode(output[0], skip_special_tokens=True)

# 2. Wahi example test karte hain jo aapke dataset output mein aaya tha
question = "Tell me what the notes are for South Australia"

print("-------------------------------------------------")
print(f"User Question: {question}")
print("-------------------------------------------------")
print(f"Model Generated SQL: {get_sql(question)}")
print("-------------------------------------------------")