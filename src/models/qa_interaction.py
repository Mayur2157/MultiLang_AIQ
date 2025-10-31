"""QA Interaction model."""
from datetime import datetime
from src.models import db


class QAInteraction(db.Model):
    """Store Q&A interactions with evaluation metrics and user feedback."""
    
    __tablename__ = 'qa_interaction'
    
    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey('document.id'), nullable=False)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    context_used = db.Column(db.Text, nullable=True)
    
    # Automatic evaluation metrics
    semantic_similarity = db.Column(db.Float, nullable=True)
    length_score = db.Column(db.Float, nullable=True)
    overall_score = db.Column(db.Float, nullable=True)
    
    # User feedback
    user_rating = db.Column(db.Integer, nullable=True)  # 1-5 scale
    user_feedback = db.Column(db.Text, nullable=True)
    
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<QAInteraction {self.id}>'
    
    def to_dict(self):
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'document_id': self.document_id,
            'question': self.question,
            'answer': self.answer,
            'metrics': {
                'semantic_similarity': self.semantic_similarity,
                'length_score': self.length_score,
                'overall_score': self.overall_score
            },
            'user_rating': self.user_rating,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }
