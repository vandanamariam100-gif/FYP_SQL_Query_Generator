import sqlite3
from nlp_engine import generate_sql_options
from security import SecurityGuard

# Initialize Security
guard = SecurityGuard()

def execute_query():
    print("🤖 NL-SQL System Started... (Type 'exit' to stop)")
    
    while True:
        print("\n" + "="*50)
        user_q = input("🗣️  Enter Question: ")
        
        if user_q.lower() == 'exit':
            print("👋 Exiting...")
            break

        # --- STEP 1: GENERATE SQL ---
        print("thinking...")
        sql_options, cleaned_text = generate_sql_options(user_q)

        if not sql_options:
            print("❌ Sorry, I couldn't generate a query.")
            continue
        
        best_sql = sql_options[0]
        print(f"🔹 Generated SQL: {best_sql}")

        # --- STEP 2: SECURITY CHECK (Blocked Keywords) ---
        is_safe, msg = guard.sanitize_query(best_sql)
        if not is_safe:
            print(f"🚫 BLOCKED: {msg}")
            continue

        # --- STEP 3: USER CONFIRMATION (For Update/Delete) ---
        if guard.requires_confirmation(best_sql):
            print("\n⚠️  WARNING: This query will MODIFY data.")
            confirm = input("👉 Are you sure? (yes/no): ").lower()
            if confirm != "yes":
                print("🚫 Action Cancelled.")
                continue

        # --- STEP 4: EXECUTION ---
        try:
            conn = sqlite3.connect('employee_db.sqlite')
            cursor = conn.cursor()
            
            cursor.execute(best_sql)

            # Agar SELECT hai to result dikhao
            if best_sql.strip().upper().startswith("SELECT"):
                results = cursor.fetchall()
                print("\n✅ [Database Results]:")
                print("-" * 30)
                if results:
                    for row in results:
                        print(row)
                else:
                    print("No data found.")
                print("-" * 30)
            
            # Agar UPDATE/INSERT hai to Save karo
            else:
                conn.commit()
                print("\n✅ Success: Database Updated Successfully.")
            
            conn.close()

        except Exception as e:
            print(f"❌ Database Error: {e}")

if __name__ == "__main__":
    execute_query()