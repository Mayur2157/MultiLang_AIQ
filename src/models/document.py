"""Document model."""
from datetime import datetime
from src.models import db


class Document(db.Model):
    """Document model for storing uploaded files."""
    
    __tablename__ = 'document'
    
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    filepath = db.Column(db.String(255), nullable=False)
    language = db.Column(db.String(10), nullable=True)
    summary = db.Column(db.Text, nullable=True)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to Q&A interactions
    qa_interactions = db.relationship(
        'QAInteraction',
        backref='document',
        lazy=True,
        cascade='all, delete-orphan'
    )
    
    def __repr__(self):
        return f'<Document {self.filename}>'
    
    def to_dict(self):
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'filename': self.filename,
            'language': self.language,
            'summary': self.summary,
            'upload_date': self.upload_date.isoformat() if self.upload_date else None
        }
