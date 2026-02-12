# rule_based.py
from mapping import table_mapping, column_mapping

def generate_sql_options(tokens, entities):
    sql_options = []

    tokens_lower = [t.lower() for t in tokens]

    # Identify table name
    table_name = None
    for t in tokens_lower:
        if t in table_mapping:
            table_name = table_mapping[t]
            break

    # Identify column (like marks, age, etc.)
    column_name = None
    for t in tokens_lower:
        if t in column_mapping:
            column_name = column_mapping[t]
            break

    # Identify numeric value (e.g., 80)
    numeric_value = None
    for t in tokens_lower:
        if t.isdigit():
            numeric_value = t
            break

    # --- Generate multiple SQL options ---
    if table_name and column_name and numeric_value:
        sql_options.append(f"SELECT * FROM {table_name} WHERE {column_name} > {numeric_value};")
        sql_options.append(f"SELECT {column_name} FROM {table_name} WHERE {column_name} > {numeric_value};")
        sql_options.append(f"SELECT COUNT({column_name}) FROM {table_name} WHERE {column_name} > {numeric_value};")
    else:
        sql_options.append("Unable to generate SQL query.")

    return sql_options
