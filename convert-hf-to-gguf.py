#!/usr/bin/env python3
# Convert Hugging Face Transformers models to GGUF format
# Simplified version for encoder-decoder (T5) style models

import argparse
import json
import os
import struct
import torch
from transformers import AutoModel, AutoTokenizer

def write_string(f, s):
    f.write(struct.pack("<I", len(s)))
    f.write(s.encode("utf-8"))

def write_tensor(f, name, tensor):
    data = tensor.detach().cpu().numpy().astype("float32").tobytes()
    write_string(f, name)
    f.write(struct.pack("<I", len(data)))
    f.write(data)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model_dir", type=str, help="Path to HF model directory")
    parser.add_argument("--outfile", type=str, default="model.gguf")
    args = parser.parse_args()

    print("Loading model from:", args.model_dir)
    model = AutoModel.from_pretrained(args.model_dir)
    tokenizer = AutoTokenizer.from_pretrained(args.model_dir)

    print("Saving GGUF to:", args.outfile)
    with open(args.outfile, "wb") as f:
        # Header
        f.write(b"GGUF")  
        f.write(struct.pack("<I", 1))  # version

        # Save tokenizer vocab
        print("Writing tokenizer...")
        vocab = tokenizer.get_vocab()
        f.write(struct.pack("<I", len(vocab)))
        for token, idx in vocab.items():
            write_string(f, token)
            f.write(struct.pack("<I", idx))

        # Save model weights
        print("Writing model weights...")
        state_dict = model.state_dict()

        f.write(struct.pack("<I", len(state_dict)))  
        for name, tensor in state_dict.items():
            write_tensor(f, name, tensor)

    print("Done! GGUF model saved as:", args.outfile)

if __name__ == "__main__":
    main()
