import pandas as pd
import psycopg2
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Union

# --- 1. FastAPI App Initialization ---
app = FastAPI(title="Database Execution API (Person 3 - Backend)")

# --- 2. Pydantic Models for Input/Output ---
# Defines the expected data structure for the database connection
class DBConfig(BaseModel):
    """Schema for the external database connection details."""
    type: str = "POSTGRES"  # Default to POSTGRES, but can be expanded later
    host: str
    database: str
    user: str
    password: str

# Defines the expected structure of the incoming request from Person 2 (Aleesha)
class QueryRequest(BaseModel):
    """Schema for the request body containing the SQL query and DB config."""
    sql_query: str
    db_config: DBConfig

# Defines the structure for a successful data response
class QueryResponse(BaseModel):
    """Schema for the data results returned to Person 1 (Vandana)."""
    # Using 'List[Dict[str, Any]]' to represent a list of rows, where each row is a dict
    data: Union[List[Dict[str, Any]], str]
    columns: List[str]
    status: str = "SUCCESS"


# --- 3. Core Database Execution Logic ---

def execute_external_query(sql_query: str, config: DBConfig):
    """
    Connects to the external database and executes the SQL query.
    Returns a DataFrame or an error message.
    """
    conn = None
    
    # ⚠️ Security Note: This is simplified. In production, you MUST use transaction 
    # blocks and carefully filter/log all queries to prevent injection/abuse.
    
    try:
        # Currently supports only POSTGRES
        if config.type.upper() != "POSTGRES":
             raise ValueError("Unsupported database type. Only PostgreSQL is supported.")

        # Establish PostgreSQL connection
        conn = psycopg2.connect(
            host=config.host,
            database=config.database,
            user=config.user,
            password=config.password
        )
        
        # Use pandas to execute the query and fetch data
        if sql_query.strip().upper().startswith("SELECT"):
            df = pd.read_sql_query(sql_query, conn)
            # Return results as a list of records (rows) and column names
            return {
                "data": df.to_dict('records'),
                "columns": list(df.columns)
            }
        else:
            # Handle non-SELECT commands (INSERT, UPDATE, DELETE)
            cursor = conn.cursor()
            cursor.execute(sql_query)
            conn.commit()
            return {
                "data": f"Non-SELECT command executed successfully. Rows affected: {cursor.rowcount}",
                "columns": ["Status"]
            }
            
    except psycopg2.Error as e:
        raise HTTPException(
            status_code=400, 
            detail=f"Database Execution Error: {e}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Connection/General Error: {e}"
        )
    finally:
        if conn:
            conn.close()


# --- 4. API Endpoint Definition ---

@app.post("/api/v1/execute-sql", response_model=QueryResponse, tags=["Execution"])
def execute_sql_endpoint(request: QueryRequest):
    """
    Receives the SQL query from Person 2 and DB configuration from the team 
    and returns the data output to Person 1.
    """
    # Person 2's output (SQL) and Person 1's input (DB Config) are combined in the request body
    results = execute_external_query(
        sql_query=request.sql_query, 
        config=request.db_config
    )
    
    # Package the results into the structured QueryResponse model
    return QueryResponse(
        data=results["data"],
        columns=results["columns"]
    )