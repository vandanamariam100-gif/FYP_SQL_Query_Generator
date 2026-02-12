"""
NLP Processor for SQL Query Generation
This module handles natural language processing for SQL generation
"""

import re
import nltk
from nltk.tokenize import word_tokenize
from nltk import pos_tag
import sqlparse

class SQLNLPProcessor:
    def __init__(self):
        # Download required NLTK data
        try:
            nltk.data.find('tokenizers/punkt')
            nltk.data.find('taggers/averaged_perceptron_tagger')
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('punkt')
            nltk.download('averaged_perceptron_tagger')
            nltk.download('stopwords')
        
        # Common SQL patterns
        self.sql_patterns = {
            'select': [
                (r'list all (.*)', 'SELECT * FROM {0}'),
                (r'show all (.*)', 'SELECT * FROM {0}'),
                (r'get all (.*)', 'SELECT * FROM {0}'),
                (r'display (.*)', 'SELECT * FROM {0}'),
                (r'find (.*)', 'SELECT * FROM {0}'),
                (r'search for (.*)', 'SELECT * FROM {0} WHERE name LIKE "%{0}%"'),
            ],
            'filter': [
                (r'where (.*) (greater than|more than|>) (.*)', 'WHERE {0} > {1}'),
                (r'where (.*) (less than|<) (.*)', 'WHERE {0} < {1}'),
                (r'where (.*) equals? (=) (.*)', 'WHERE {0} = {1}'),
                (r'where (.*) contains? (.*)', 'WHERE {0} LIKE "%{1}%"'),
                (r'filter by (.*)', 'WHERE {0}'),
            ],
            'aggregate': [
                (r'count (.*)', 'SELECT COUNT(*) FROM {0}'),
                (r'how many (.*)', 'SELECT COUNT(*) FROM {0}'),
                (r'total (.*)', 'SELECT SUM({0}) FROM {1}'),
                (r'average (.*)', 'SELECT AVG({0}) FROM {1}'),
                (r'maximum (.*)', 'SELECT MAX({0}) FROM {1}'),
                (r'minimum (.*)', 'SELECT MIN({0}) FROM {1}'),
            ],
            'join': [
                (r'join (.*) with (.*)', 'SELECT * FROM {0} INNER JOIN {1} ON {0}.id = {1}.{0}_id'),
                (r'connect (.*) to (.*)', 'SELECT * FROM {0} LEFT JOIN {1} ON {0}.id = {1}.{0}_id'),
            ]
        }
        
        # Common database tables (expand as needed)
        self.common_tables = [
            'users', 'customers', 'employees', 'products', 'orders',
            'inventory', 'sales', 'transactions', 'payments', 'accounts'
        ]

    def extract_table_name(self, text):
        """Extract potential table names from text"""
        tokens = word_tokenize(text.lower())
        
        # Look for table-like words
        for token in tokens:
            if token in self.common_tables:
                return token
        
        # Check for plural nouns
        tagged = pos_tag(tokens)
        for word, tag in tagged:
            if tag == 'NNS' and word in [t[:-1] for t in self.common_tables]:
                return word + 's'  # Return plural form
        
        return 'users'  # Default table

    def extract_conditions(self, text):
        """Extract WHERE conditions from text"""
        conditions = []
        
        # Simple pattern matching
        patterns = [
            (r'(\w+)\s*(?:greater than|more than|>)\s*(\d+)', '{0} > {1}'),
            (r'(\w+)\s*(?:less than|<)\s*(\d+)', '{0} < {1}'),
            (r'(\w+)\s*equals?\s*["\']?([^"\']+)["\']?', "{0} = '{1}'"),
            (r'(\w+)\s*contains?\s*["\']?([^"\']+)["\']?', "{0} LIKE '%{1}%'"),
        ]
        
        for pattern, template in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                conditions.append(template.format(*match.groups()))
        
        return conditions

    def generate_sql(self, natural_language):
        """Generate SQL from natural language query"""
        nl_lower = natural_language.lower().strip()
        
        # Check if it's already SQL
        if self.looks_like_sql(nl_lower):
            return self.format_sql(nl_lower)
        
        # Extract table name
        table_name = self.extract_table_name(nl_lower)
        
        # Extract conditions
        conditions = self.extract_conditions(nl_lower)
        
        # Build SQL query
        if conditions:
            where_clause = ' AND '.join(conditions)
            sql = f"SELECT * FROM {table_name} WHERE {where_clause}"
        else:
            sql = f"SELECT * FROM {table_name}"
        
        # Apply patterns
        for category, patterns in self.sql_patterns.items():
            for pattern, template in patterns:
                match = re.match(pattern, nl_lower)
                if match:
                    sql = template.format(*match.groups())
                    break
        
        return self.format_sql(sql)

    def looks_like_sql(self, text):
        """Check if text already looks like SQL"""
        sql_keywords = ['select', 'insert', 'update', 'delete', 'from', 'where',
                       'join', 'group by', 'order by', 'limit', 'offset']
        return any(keyword in text for keyword in sql_keywords)

    def format_sql(self, sql):
        """Format SQL query nicely"""
        return sqlparse.format(sql, reindent=True, keyword_case='upper')

# Create global instance
nlp_processor = SQLNLPProcessor()

# Simple function for app.py to use
def generate_sql_query(natural_language):
    """Main function to generate SQL from natural language"""
    return nlp_processor.generate_sql(natural_language)