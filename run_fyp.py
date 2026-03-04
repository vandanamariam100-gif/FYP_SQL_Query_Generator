import os
import warnings

# Terminal ko saaf rakhne ke liye settings
os.environ['PYTHONWARNINGS'] = 'ignore'
warnings.filterwarnings("ignore")

import local_ai

def main():
    print("\n" + "="*50)
    print("🤖 FYP: NEURAL TEXT-TO-SQL ENGINE (V23 PRO)")
    print("==================================================")
    
    current_db = ""
    
    while True:
        if not current_db:
            current_db = input("\nEnter Database ID (or 'exit'): ").strip()
            if current_db.lower() == 'exit': break
            
        print(f"\n[ Active Database: {current_db} ]")
        user_query = input("Ask Query (type 'change' to switch DB): ").strip()
        
        if not user_query: continue
        if user_query.lower() == 'exit': break
        if user_query.lower() == 'change':
            current_db = ""
            continue
        
        print("🔄 AI Inference in progress...")
        
        # Calling updated function for single result
        generated_sql = local_ai.get_sql_query(user_query, current_db)
        
        print(f"\n🚀 GENERATED SQL:")
        print(f" {generated_sql}")
        print("-" * 50)

if __name__ == "__main__":
    main()