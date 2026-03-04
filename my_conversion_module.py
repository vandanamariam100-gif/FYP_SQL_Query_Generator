import time
import datetime
from nlp_engine import get_conversion_results, extract_entities
from security import SecurityGuard

# Security System Init
guard = SecurityGuard()

# --- UNIFIED LOGGING FUNCTION (Ek hi file sab kuch sambhalegi) ---
def log_activity(user_query, generated_sql, status, details):
    """
    Ye function har tarah ki activity (Success, Block, ya User Rejection)
    ko 'system_logs.txt' mein save karega.
    """
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Agar SQL nahi bana (User rejection case), to "N/A" likho
    sql_text = generated_sql if generated_sql else "N/A (User Rejected All)"
    
    log_entry = f"[{timestamp}] | STATUS: {status} | INPUT: '{user_query}' | SQL: '{sql_text}' | NOTE: {details}\n"
    
    with open("system_logs.txt", "a") as file:
        file.write(log_entry)

def run_conversion_pipeline():
    print("\n" + "="*70)
    print("🚀  NLP TO SQL CONVERSION MODULE (Centralized Audit Logs)")
    print("="*70)
    
    while True:
        user_q = input("\n🗣️  Enter English Query (or 'exit'): ")
        if user_q.lower() == 'exit':
            print("👋 Exiting...")
            break

        print("\n🧠 AI Brain is Thinking...", end="", flush=True)
        time.sleep(0.5)

        # --- STEP 1: GENERATION ---
        result_packet = get_conversion_results(user_q)
        options = result_packet['generated_options']
        
        # --- DISPLAY OPTIONS ---
        print("\n" + "-"*50)
        print(f"🔹 Input: '{result_packet['cleaned_text']}'")
        
        for i, sql in enumerate(options, 1):
            print(f"   🔸 [Option {i}]: {sql}")
            entities = extract_entities(sql)
            if entities:
                print(f"      ↳ 🔍 Entities: {entities}")

        # --- OPTION 4: REJECTION ---
        print(f"   🔸 [Option 4]: ❌ None of the above (Report Error)")
        print("-" * 50)
        
        # --- USER SELECTION ---
        best_sql = None
        
        while True:
            choice = input(f"👉 Select Option to Analyze (1-4): ")
            
            # CASE A: User Rejects All (Log as LEARNING_FAIL)
            if choice == '4':
                print("\n📉  Recording Feedback for Training...")
                
                # Yahan hum 'system_logs.txt' mein hi save kar rahe hain
                log_activity(user_q, None, "LEARNING_FAIL", "User rejected all options (Need Model Retraining)")
                
                print("📝  Logged in 'system_logs.txt' as a Failure Case.")
                best_sql = None 
                break 
            
            # CASE B: User Selects Valid Option
            elif choice.isdigit() and 1 <= int(choice) <= len(options):
                best_sql = options[int(choice)-1]
                break
            else:
                print("❌ Invalid selection. Try again.")

        if best_sql is None:
            continue

        # --- STEP 2: SECURITY CHECKS ---
        print("\n🛡️  Security Guard is Analyzing...", end="", flush=True)
        time.sleep(0.5)
        print("\n")
        
        # CHECK 1: BLOCK (Dangerous)
        is_safe, msg = guard.sanitize_query(best_sql)
        if not is_safe:
            print(f"❌ [SECURITY BLOCK]: {msg}")
            
            # Save Block info to SAME file
            log_activity(user_q, best_sql, "BLOCKED", msg)
            
            print(f"🚫 Query Rejected.")
            continue 

        # CHECK 2: WARNING (Sensitive)
        if guard.requires_confirmation(best_sql):
            print(f"⚠️  [SECURITY WARNING]: Modifying Data.")
            confirm = input("👉  Admin Permission Required. Allow? (yes/no): ").lower()
            
            if confirm != "yes":
                print("🚫  Permission Denied.")
                # Save Denied info to SAME file
                log_activity(user_q, best_sql, "DENIED", "Admin refused permission")
                continue
            else:
                print("✅  Permission Granted.")
                # Save Approved info to SAME file
                log_activity(user_q, best_sql, "APPROVED", "Admin granted permission")

        else:
            # NORMAL SAFE QUERY
            log_activity(user_q, best_sql, "SUCCESS", "Safe Select Query")

        # --- FINAL HANDOVER ---
        print("\n" + "="*50)
        print(f"✅  FINAL STATUS: READY")
        print(f"📤  Sending to DB: {best_sql}")
        print(f"📝  Activity Logged in 'system_logs.txt'")
        print("="*50)

if __name__ == "__main__":
    run_conversion_pipeline()