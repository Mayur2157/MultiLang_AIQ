"""Database models for BharatQA."""
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# Import models after db initialization
from src.models.document import Document
from src.models.qa_interaction import QAInteraction

__all__ = ['db', 'Document', 'QAInteraction']
