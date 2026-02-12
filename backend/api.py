from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
# This imports your friend's code
from nlp_engine import generate_sql_options, show_tokens, extract_entities

app = Flask(__name__)
CORS(app) 

def get_db_connection():
    conn = sqlite3.connect('employee_db.sqlite')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/ask', methods=['POST'])
def ask_question():
    data = request.json
    user_query = data.get('query', '')
    
    # Step 1: Get 3 SQL options from Person 2's AI
    sql_options, cleaned_text = generate_sql_options(user_query)
    tokens = show_tokens(cleaned_text)

    results = []
    for sql in sql_options:
        # Person 2's "Mapping Logic": Replace 'table' with 'Employees'
        final_sql = sql.replace("table", "Employees").replace("FROM Employees", "FROM Employees")
        results.append({
            'generated_sql': final_sql,
            'entity_detected': extract_entities(sql)
        })

    return jsonify({
        'steps': {'cleaning': cleaned_text, 'tokens': tokens},
        'sql_candidates': results
    })

@app.route('/execute', methods=['POST'])
def execute_sql():
    data = request.json
    sql_query = data.get('sql', '')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(sql_query)
    rows = cursor.fetchall()
    conn.close()
    
    return jsonify({'data': [dict(row) for row in rows]})

if __name__ == '__main__':
    app.run(port=5000, debug=True)