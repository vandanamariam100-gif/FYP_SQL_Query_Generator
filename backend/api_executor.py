import sqlite3
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Union

app = FastAPI(title="SQLite Database Execution API (Backend)")

# --- 1. Define what the API expects to receive ---
class QueryRequest(BaseModel):
    db_name: str  # Vandana/Person 1 sends the name of the database file
    sql_query: str # Aleesha/Person 2 sends the translated SQL command

# --- 2. Core Execution Function ---
def execute_sqlite_query(db_file: str, query: str):
    conn = None
    try:
        # Connect to the specific database file provided by Person 1
        conn = sqlite3.connect(db_file)
        
        if query.strip().upper().startswith("SELECT"):
            # Use pandas to get the data
            df = pd.read_sql_query(query, conn)
            return {
                "data": df.to_dict('records'),
                "columns": list(df.columns)
            }
        else:
            # Handle commands like INSERT/UPDATE
            cursor = conn.cursor()
            cursor.execute(query)
            conn.commit()
            return {
                "data": f"Success. Rows affected: {cursor.rowcount}",
                "columns": ["Status"]
            }
    except sqlite3.Error as e:
        raise HTTPException(status_code=400, detail=f"SQLite Error: {e}")
    finally:
        if conn:
            conn.close()

# --- 3. The API Endpoint ---
@app.post("/execute")
def run_query(request: QueryRequest):
    # This takes the data from the other team members and runs it
    return execute_sqlite_query(request.db_name, request.sql_query)