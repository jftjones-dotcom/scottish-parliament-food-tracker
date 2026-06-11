"""SQLAlchemy models for database"""

from sqlalchemy import Column, String, Text, DateTime, Boolean, Integer, Float, ForeignKey, Table
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

Base = declarative_base()

# Association table for many-to-many relationship
publication_keywords = Table(
    'publication_keywords',
    Base.metadata,
    Column('publication_id', String, ForeignKey('publications.id')),
    Column('keyword_id', String, ForeignKey('keywords.id'))
)


class Publication(Base):
    """Represents a Scottish Parliament publication"""

    __tablename__ = "publications"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=True)
    content = Column(Text, nullable=True)
    source = Column(String, nullable=False)  # 'scottish_parliament' or 'uk_parliament'
    publication_type = Column(String, nullable=False)  # 'question', 'debate', 'report', etc.
    source_url = Column(String, nullable=False, unique=True)
    published_date = Column(DateTime, nullable=False, index=True)
    collected_date = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    
    # Classification
    is_food_related = Column(Boolean, default=False, index=True)
    confidence_score = Column(Float, nullable=True)  # 0.0 to 1.0
    
    # Metadata
    author = Column(String, nullable=True)
    department = Column(String, nullable=True)
    tags = Column(String, nullable=True)  # CSV
    
    # Relationships
    keywords = relationship('Keyword', secondary=publication_keywords, back_populates='publications')
    classifications = relationship('Classification', back_populates='publication')


class Keyword(Base):
    """Food-related keywords"""

    __tablename__ = "keywords"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    keyword = Column(String, nullable=False, unique=True, index=True)
    category = Column(String, nullable=False)  # 'food_policy', 'agriculture', etc.
    weight = Column(Float, default=1.0)  # Importance weight
    
    # Relationships
    publications = relationship('Publication', secondary=publication_keywords, back_populates='keywords')


class Classification(Base):
    """Classification results for publications"""

    __tablename__ = "classifications"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    publication_id = Column(String, ForeignKey('publications.id'), nullable=False, index=True)
    classifier_version = Column(String, nullable=False)
    is_food_related = Column(Boolean, nullable=False)
    confidence_score = Column(Float, nullable=False)
    matched_keywords = Column(String, nullable=True)  # CSV
    classification_date = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    publication = relationship('Publication', back_populates='classifications')


class Trend(Base):
    """Trending topics over time"""

    __tablename__ = "trends"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    keyword = Column(String, nullable=False, index=True)
    count = Column(Integer, default=0)
    date = Column(DateTime, nullable=False, index=True, default=datetime.utcnow)
    category = Column(String, nullable=True)


class Subscription(Base):
    """User subscriptions for reports"""

    __tablename__ = "subscriptions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, nullable=False, unique=True, index=True)
    frequency = Column(String, default='daily')  # 'daily', 'weekly', 'instant'
    keywords = Column(String, nullable=True)  # CSV of subscribed keywords
    is_active = Column(Boolean, default=True)
    created_date = Column(DateTime, nullable=False, default=datetime.utcnow)
    last_sent_date = Column(DateTime, nullable=True)
