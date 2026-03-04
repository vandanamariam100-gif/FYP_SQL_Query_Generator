class SecurityGuard:
    def __init__(self):
        self.forbidden_keywords = ["DROP", "TRUNCATE", "GRANT", "ALTER"]
        self.sensitive_keywords = ["INSERT", "UPDATE", "DELETE"]

    def sanitize_query(self, sql_query):
        sql_upper = sql_query.upper()
        for word in self.forbidden_keywords:
            if word in sql_upper:
                return False, f"Forbidden keyword '{word}' detected!"
        return True, "Safe"

    def requires_confirmation(self, sql_query):
        sql_upper = sql_query.upper()
        for word in self.sensitive_keywords:
            if word in sql_upper:
                return True
        return False