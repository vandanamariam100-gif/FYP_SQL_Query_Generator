import re
from flask import request
from functools import wraps
from datetime import datetime, timedelta

def sanitize_input(text):
    """Sanitize user input to prevent XSS"""
    if not text:
        return text
    
    # Remove potentially dangerous characters
    text = re.sub(r'<script.*?>.*?</script>', '', text, flags=re.IGNORECASE)
    text = re.sub(r'<.*?>', '', text)  # Remove all HTML tags
    text = text.replace('"', '&quot;').replace("'", '&#39;')
    text = text.replace('<', '&lt;').replace('>', '&gt;')
    
    return text.strip()

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def add_security_headers(response):
    """Add security headers to responses"""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    return response

# Simple rate limiting
rate_limit_data = {}

def check_rate_limit(ip, max_requests=60, window_seconds=60):
    """Check if IP has exceeded rate limit"""
    now = datetime.now()
    
    if ip not in rate_limit_data:
        rate_limit_data[ip] = {'count': 1, 'first_request': now}
        return True
    
    data = rate_limit_data[ip]
    time_passed = (now - data['first_request']).seconds
    
    if time_passed > window_seconds:
        # Reset counter if window has passed
        rate_limit_data[ip] = {'count': 1, 'first_request': now}
        return True
    
    if data['count'] >= max_requests:
        return False
    
    data['count'] += 1
    return True