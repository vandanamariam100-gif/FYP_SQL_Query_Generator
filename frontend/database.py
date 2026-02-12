from models import db, User, Conversation, ContactMessage
from datetime import datetime, timedelta
import json
from app import app

def create_sample_conversations():
    """Create sample conversations for testing"""
    with app.app_context():
        admin = User.query.filter_by(email='admin@sql.com').first()
        if not admin:
            return
        
        # Sample conversations
        conversations = [
            {
                'title': 'Find all employees',
                'messages': [
                    {
                        'role': 'user',
                        'content': 'Show me all employees in the database',
                        'timestamp': '2024-01-15T10:30:00'
                    },
                    {
                        'role': 'assistant',
                        'content': {
                            'sql_query': 'SELECT * FROM employees',
                            'result': {
                                'query': 'SELECT * FROM employees',
                                'data': [
                                    {'id': 1, 'name': 'John Doe', 'department': 'Engineering'},
                                    {'id': 2, 'name': 'Jane Smith', 'department': 'Marketing'}
                                ],
                                'row_count': 2,
                                'columns': ['id', 'name', 'department']
                            },
                            'explanation': 'Retrieved all employees from the database'
                        },
                        'timestamp': '2024-01-15T10:30:05'
                    }
                ]
            },
            {
                'title': 'Count products',
                'messages': [
                    {
                        'role': 'user',
                        'content': 'How many products do we have?',
                        'timestamp': '2024-01-16T14:20:00'
                    },
                    {
                        'role': 'assistant',
                        'content': {
                            'sql_query': 'SELECT COUNT(*) FROM products',
                            'result': {
                                'query': 'SELECT COUNT(*) FROM products',
                                'data': [{'count': 150}],
                                'row_count': 1,
                                'columns': ['count']
                            },
                            'explanation': 'Counted all products in the inventory'
                        },
                        'timestamp': '2024-01-16T14:20:05'
                    }
                ]
            }
        ]
        
        for conv_data in conversations:
            conversation = Conversation(
                user_id=admin.id,
                title=conv_data['title'],
                messages=json.dumps(conv_data['messages']),
                created_at=datetime.utcnow() - timedelta(days=1),
                updated_at=datetime.utcnow() - timedelta(hours=12)
            )
            db.session.add(conversation)
        
        db.session.commit()
        print("Sample conversations created!")

def export_conversations(user_id):
    """Export user's conversations to JSON"""
    with app.app_context():
        conversations = Conversation.query.filter_by(user_id=user_id).all()
        data = []
        for conv in conversations:
            data.append({
                'id': conv.id,
                'title': conv.title,
                'messages': conv.get_messages(),
                'created_at': conv.created_at.isoformat(),
                'updated_at': conv.updated_at.isoformat()
            })
        return json.dumps(data, indent=2)

def cleanup_old_conversations(days=90):
    """Delete conversations older than specified days"""
    with app.app_context():
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        old_convs = Conversation.query.filter(Conversation.updated_at < cutoff_date).all()
        
        for conv in old_convs:
            db.session.delete(conv)
        
        db.session.commit()
        return len(old_convs)

def get_user_stats(user_id):
    """Get user statistics"""
    with app.app_context():
        total_conversations = Conversation.query.filter_by(user_id=user_id).count()
        recent_conversations = Conversation.query.filter_by(user_id=user_id)\
            .filter(Conversation.updated_at >= datetime.utcnow() - timedelta(days=7))\
            .count()
        
        return {
            'total_conversations': total_conversations,
            'recent_conversations': recent_conversations,
            'first_conversation_date': None
        }

# Initialize database with sample data
def init_database():
    """Initialize database with sample data"""
    with app.app_context():
        db.create_all()
        
        # Create admin user
        if not User.query.filter_by(email='admin@sql.com').first():
            admin = User(
                username='sqlmaster',
                email='admin@sql.com',
                first_name='SQL',
                last_name='Master',
                is_active=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Created admin user: admin@sql.com / admin123")
        
        # Create sample conversations
        create_sample_conversations()
        print("Database initialization complete!")

if __name__ == '__main__':
    init_database()