from flask import Flask, render_template, redirect, url_for, flash, request, jsonify, session
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, EmailField, BooleanField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from datetime import datetime
import secrets
import json
import re

# Import from our models
from models import db, User, Conversation, ContactMessage


# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(32)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///sql_nlp.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this feature.'
login_manager.login_message_category = 'warning'

# -------------------- FORMS --------------------
class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')

class SignupForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=50)])
    email = EmailField('Email', validators=[DataRequired(), Email()])
    first_name = StringField('First Name', validators=[DataRequired()])
    last_name = StringField('Last Name', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', 
                                   validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Sign Up')
    
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already taken.')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered.')

class ProfileForm(FlaskForm):
    first_name = StringField('First Name', validators=[DataRequired()])
    last_name = StringField('Last Name', validators=[DataRequired()])
    email = EmailField('Email', validators=[DataRequired(), Email()])
    submit = SubmitField('Update Profile')

class ContactForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = EmailField('Email', validators=[DataRequired(), Email()])
    subject = StringField('Subject', validators=[DataRequired()])
    message = TextAreaField('Message', validators=[DataRequired(), Length(min=10)])
    submit = SubmitField('Send Message')

# -------------------- NLP PROCESSING FUNCTIONS --------------------
def generate_sql_query(natural_language_query):
    """
    Convert natural language to SQL query
    This is a simplified version - you can replace with actual NLP model
    """
    query = natural_language_query.lower().strip()
    
    # Check if it's already SQL
    if re.search(r'\b(select|insert|update|delete|from|where|join)\b', query, re.IGNORECASE):
        # Already looks like SQL
        return query
    
    # Natural language to SQL patterns
    patterns = {
        r'list all (.*)': lambda m: f"SELECT * FROM {m.group(1).replace(' ', '_')}",
        r'show all (.*)': lambda m: f"SELECT * FROM {m.group(1).replace(' ', '_')}",
        r'get all (.*)': lambda m: f"SELECT * FROM {m.group(1).replace(' ', '_')}",
        r'find (.*) where (.*)': lambda m: f"SELECT * FROM {m.group(1).split()[0]} WHERE {m.group(2)}",
        r'count (.*)': lambda m: f"SELECT COUNT(*) FROM {m.group(1).replace(' ', '_')}",
        r'how many (.*)': lambda m: f"SELECT COUNT(*) FROM {m.group(1).replace(' ', '_')}",
        r'what is the average (.*)': lambda m: f"SELECT AVG({m.group(1).replace(' ', '_')}) FROM {m.group(1).split()[0]}",
        r'what is the total (.*)': lambda m: f"SELECT SUM({m.group(1).replace(' ', '_')}) FROM {m.group(1).split()[0]}",
        r'find (.*) with (.*) greater than (.*)': lambda m: f"SELECT * FROM {m.group(1).split()[0]} WHERE {m.group(2)} > {m.group(3)}",
        r'find (.*) with (.*) less than (.*)': lambda m: f"SELECT * FROM {m.group(1).split()[0]} WHERE {m.group(2)} < {m.group(3)}",
    }
    
    for pattern, func in patterns.items():
        match = re.match(pattern, query)
        if match:
            return func(match)
    
    # Default: wrap in SELECT query
    words = query.split()
    if len(words) > 1:
        return f"SELECT * FROM {words[-1].replace(' ', '_')}"
    else:
        return f"SELECT * FROM {query.replace(' ', '_')}"

def execute_sample_query(sql_query):
    """
    Execute SQL query on sample database
    Returns sample data for demonstration
    """
    # Sample table data for demonstration
    sample_data = {
        'users': [
            {'id': 1, 'name': 'John Doe', 'email': 'john@example.com', 'country': 'USA', 'created_at': '2024-01-15'},
            {'id': 2, 'name': 'Jane Smith', 'email': 'jane@example.com', 'country': 'UK', 'created_at': '2024-01-20'},
            {'id': 3, 'name': 'Bob Johnson', 'email': 'bob@example.com', 'country': 'Canada', 'created_at': '2024-01-25'},
            {'id': 4, 'name': 'Alice Brown', 'email': 'alice@example.com', 'country': 'USA', 'created_at': '2024-02-01'},
            {'id': 5, 'name': 'Charlie Wilson', 'email': 'charlie@example.com', 'country': 'Australia', 'created_at': '2024-02-05'},
        ],
        'customers': [
            {'id': 1, 'name': 'Acme Corp', 'email': 'contact@acme.com', 'country': 'USA', 'status': 'active'},
            {'id': 2, 'name': 'Globex Inc', 'email': 'info@globex.com', 'country': 'UK', 'status': 'active'},
            {'id': 3, 'name': 'Stark Industries', 'email': 'tony@stark.com', 'country': 'USA', 'status': 'premium'},
            {'id': 4, 'name': 'Wayne Enterprises', 'email': 'bruce@wayne.com', 'country': 'USA', 'status': 'premium'},
            {'id': 5, 'name': 'Oscorp', 'email': 'norman@oscorp.com', 'country': 'Canada', 'status': 'inactive'},
        ],
        'products': [
            {'id': 1, 'name': 'Laptop', 'category': 'Electronics', 'price': 999.99, 'stock': 50},
            {'id': 2, 'name': 'Mouse', 'category': 'Electronics', 'price': 29.99, 'stock': 200},
            {'id': 3, 'name': 'Keyboard', 'category': 'Electronics', 'price': 79.99, 'stock': 100},
            {'id': 4, 'name': 'Monitor', 'category': 'Electronics', 'price': 299.99, 'stock': 30},
            {'id': 5, 'name': 'Headphones', 'category': 'Electronics', 'price': 149.99, 'stock': 75},
        ],
        'employees': [
            {'id': 1, 'name': 'John Doe', 'department': 'Engineering', 'salary': 75000, 'hire_date': '2022-01-15'},
            {'id': 2, 'name': 'Jane Smith', 'department': 'Marketing', 'salary': 65000, 'hire_date': '2022-03-20'},
            {'id': 3, 'name': 'Bob Johnson', 'department': 'Sales', 'salary': 55000, 'hire_date': '2022-06-10'},
            {'id': 4, 'name': 'Alice Brown', 'department': 'Engineering', 'salary': 80000, 'hire_date': '2021-11-05'},
            {'id': 5, 'name': 'Charlie Wilson', 'department': 'HR', 'salary': 60000, 'hire_date': '2023-02-15'},
        ],
        'orders': [
            {'id': 1, 'user_id': 1, 'product_id': 1, 'quantity': 1, 'total': 999.99, 'order_date': '2024-01-10'},
            {'id': 2, 'user_id': 2, 'product_id': 2, 'quantity': 2, 'total': 59.98, 'order_date': '2024-01-12'},
            {'id': 3, 'user_id': 3, 'product_id': 3, 'quantity': 1, 'total': 79.99, 'order_date': '2024-01-15'},
            {'id': 4, 'user_id': 1, 'product_id': 4, 'quantity': 1, 'total': 299.99, 'order_date': '2024-01-20'},
            {'id': 5, 'user_id': 4, 'product_id': 5, 'quantity': 1, 'total': 149.99, 'order_date': '2024-01-25'},
        ]
    }
    
    # Simple query parsing for demo
    query = sql_query.lower()
    
    # Extract table name
    table_name = None
    for table in sample_data.keys():
        if table in query:
            table_name = table
            break
    
    if not table_name:
        table_name = 'users'  # Default
    
    # Apply WHERE clause if present
    data = sample_data.get(table_name, [])
    
    if 'where' in query:
        try:
            where_part = query.split('where')[1].strip()
            
            # Parse simple conditions
            conditions = where_part.split(' and ')
            for condition in conditions:
                condition = condition.strip()
                
                # Handle different operators
                if '>' in condition:
                    col, value = condition.split('>')
                    col = col.strip()
                    value = value.strip()
                    if value.replace('.', '').isdigit():
                        value = float(value) if '.' in value else int(value)
                        data = [row for row in data if row.get(col, 0) > value]
                
                elif '<' in condition:
                    col, value = condition.split('<')
                    col = col.strip()
                    value = value.strip()
                    if value.replace('.', '').isdigit():
                        value = float(value) if '.' in value else int(value)
                        data = [row for row in data if row.get(col, 0) < value]
                
                elif '=' in condition:
                    col, value = condition.split('=')
                    col = col.strip()
                    value = value.strip().strip("'")
                    data = [row for row in data if str(row.get(col, '')).lower() == value.lower()]
                
                elif 'like' in condition:
                    col, pattern = condition.split('like')
                    col = col.strip()
                    pattern = pattern.strip().strip("'").strip('%')
                    data = [row for row in data if pattern.lower() in str(row.get(col, '')).lower()]
        except:
            pass  # If parsing fails, return all data
    
    # Handle aggregate functions
    if 'count(*)' in query:
        return {
            'query': sql_query,
            'data': [{'count': len(data)}],
            'row_count': 1,
            'columns': ['count'],
            'execution_time': '0.001s',
            'status': 'success'
        }
    
    elif 'avg(' in query or 'average' in query:
        if data and 'salary' in data[0]:
            avg_salary = sum(row.get('salary', 0) for row in data) / len(data)
            return {
                'query': sql_query,
                'data': [{'average_salary': round(avg_salary, 2)}],
                'row_count': 1,
                'columns': ['average_salary'],
                'execution_time': '0.001s',
                'status': 'success'
            }
    
    elif 'sum(' in query or 'total' in query:
        if data and 'price' in data[0]:
            total_price = sum(row.get('price', 0) for row in data)
            return {
                'query': sql_query,
                'data': [{'total_price': round(total_price, 2)}],
                'row_count': 1,
                'columns': ['total_price'],
                'execution_time': '0.001s',
                'status': 'success'
            }
    
    return {
        'query': sql_query,
        'data': data[:10],  # Limit to 10 rows for display
        'row_count': len(data),
        'columns': list(data[0].keys()) if data else [],
        'execution_time': '0.002s',
        'status': 'success'
    }

# -------------------- ROUTES --------------------
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/home')
@login_required
def home():
    # Get user statistics
    total_conversations = Conversation.query.filter_by(user_id=current_user.id).count()
    recent_conversations = Conversation.query.filter_by(user_id=current_user.id)\
        .filter(Conversation.updated_at >= datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0))\
        .count()
    
    return render_template('home.html', 
                         total_conversations=total_conversations,
                         recent_conversations=recent_conversations)

@app.route('/chat', methods=['GET', 'POST'])
@login_required
def chat():
    # Get recent conversations for sidebar
    conversations = Conversation.query.filter_by(user_id=current_user.id)\
        .order_by(Conversation.updated_at.desc())\
        .limit(5)\
        .all()
    
    conversation_id = request.args.get('conversation_id')
    conversation = None
    
    if conversation_id:
        conversation = Conversation.query.filter_by(id=conversation_id, user_id=current_user.id).first()
    
    if request.method == 'POST':
        data = request.json
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        # Get or create conversation
        if not conversation:
            conversation = Conversation(
                user_id=current_user.id,
                title=user_message[:50] + ('...' if len(user_message) > 50 else '')
            )
            db.session.add(conversation)
            db.session.flush()  # Get the ID
        
        # Get existing messages
        messages = conversation.get_messages()
        
        # Add user message
        messages.append({
            'role': 'user',
            'content': user_message,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        # Generate SQL query from natural language
        sql_query = generate_sql_query(user_message)
        
        # Execute query (simulated)
        result = execute_sample_query(sql_query)
        
        # Add AI response
        messages.append({
            'role': 'assistant',
            'content': {
                'sql_query': sql_query,
                'result': result,
                'explanation': f"I converted your request into SQL: `{sql_query}`"
            },
            'timestamp': datetime.utcnow().isoformat()
        })
        
        # Save conversation
        conversation.set_messages(messages)
        conversation.updated_at = datetime.utcnow()
        conversation.title = messages[0]['content'][:50] + ('...' if len(messages[0]['content']) > 50 else '')
        db.session.commit()
        
        return jsonify({
            'success': True,
            'conversation_id': conversation.id,
            'response': {
                'sql_query': sql_query,
                'result': result,
                'explanation': f"Generated SQL query: `{sql_query}`"
            }
        })
    
    return render_template('chat.html', conversation=conversation, conversations=conversations)

@app.route('/chat/history')
@login_required
def chat_history():
    conversations = Conversation.query.filter_by(user_id=current_user.id)\
        .order_by(Conversation.updated_at.desc())\
        .all()
    return render_template('history.html', conversations=conversations)

@app.route('/chat/delete/<int:conversation_id>', methods=['DELETE'])
@login_required
def delete_conversation(conversation_id):
    conversation = Conversation.query.filter_by(id=conversation_id, user_id=current_user.id).first()
    if conversation:
        db.session.delete(conversation)
        db.session.commit()
        return jsonify({'success': True})
    return jsonify({'error': 'Conversation not found'}), 404

@app.route('/api/generate-sql', methods=['POST'])
@login_required
def api_generate_sql():
    data = request.json
    natural_language = data.get('query', '').strip()
    
    if not natural_language:
        return jsonify({'error': 'Query cannot be empty'}), 400
    
    sql_query = generate_sql_query(natural_language)
    result = execute_sample_query(sql_query)
    
    return jsonify({
        'success': True,
        'natural_language': natural_language,
        'sql_query': sql_query,
        'result': result,
        'explanation': f"Converted '{natural_language}' to SQL: `{sql_query}`"
    })

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('chat'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            user.last_login = datetime.utcnow()
            db.session.commit()
            flash('Welcome back! Ready to generate some SQL?', 'success')
            return redirect(url_for('chat'))
        else:
            flash('Invalid email or password', 'danger')
    
    return render_template('login.html', form=form)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('chat'))
    
    form = SignupForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('signup.html', form=form)

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.first_name = form.first_name.data
        current_user.last_name = form.last_name.data
        current_user.email = form.email.data
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile'))
    
    return render_template('profile.html', form=form)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        message = ContactMessage(
            name=form.name.data,
            email=form.email.data,
            subject=form.subject.data,
            message=form.message.data
        )
        db.session.add(message)
        db.session.commit()
        flash('Your message has been sent successfully!', 'success')
        return redirect(url_for('contact'))
    
    return render_template('contact.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

# -------------------- CREATE DATABASE --------------------
with app.app_context():
    db.create_all()
    print("Database tables created successfully!")
    
    # Create admin user if doesn't exist
    if not User.query.filter_by(email='admin@sql.com').first():
        admin = User(
            username='sqlmaster',
            email='admin@sql.com',
            first_name='SQL',
            last_name='Master'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        
        # Create sample conversation for admin
        sample_messages = [
            {
                'role': 'user',
                'content': 'Show me all customers from USA',
                'timestamp': datetime.utcnow().isoformat()
            },
            {
                'role': 'assistant',
                'content': {
                    'sql_query': "SELECT * FROM customers WHERE country = 'USA'",
                    'result': {
                        'query': "SELECT * FROM customers WHERE country = 'USA'",
                        'data': [
                            {'id': 1, 'name': 'Acme Corp', 'email': 'contact@acme.com', 'country': 'USA', 'status': 'active'},
                            {'id': 3, 'name': 'Stark Industries', 'email': 'tony@stark.com', 'country': 'USA', 'status': 'premium'},
                            {'id': 4, 'name': 'Wayne Enterprises', 'email': 'bruce@wayne.com', 'country': 'USA', 'status': 'premium'}
                        ],
                        'row_count': 3,
                        'columns': ['id', 'name', 'email', 'country', 'status'],
                        'execution_time': '0.002s',
                        'status': 'success'
                    },
                    'explanation': "Retrieved all customers from USA"
                },
                'timestamp': datetime.utcnow().isoformat()
            }
        ]
        
        sample_conversation = Conversation(
            user_id=1,  # Will be admin's id after commit
            title='Customers from USA',
            messages=json.dumps(sample_messages),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.session.add(sample_conversation)
        
        db.session.commit()
        print("Admin user created: admin@sql.com / admin123")
        print("Sample conversation created")

# -------------------- ERROR HANDLERS --------------------
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(e):
    db.session.rollback()
    return render_template('500.html'), 500

@app.errorhandler(403)
def forbidden(e):
    return render_template('403.html'), 403

# -------------------- CONTEXT PROCESSORS --------------------
@app.context_processor
def inject_user_data():
    """Inject user data into all templates"""
    if current_user.is_authenticated:
        return {
            'current_user': current_user,
            'is_authenticated': True,
            'user_conversation_count': Conversation.query.filter_by(user_id=current_user.id).count()
        }
    return {
        'current_user': None,
        'is_authenticated': False,
        'user_conversation_count': 0
    }

if __name__ == '__main__':
    app.run(debug=True, port=5000)