"""
Database Models for LumenTOR
Structured evidence storage for legal proceedings
"""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

# db instance - initialized in app.py
db = SQLAlchemy()

class URL(db.Model):
    """Crawled .onion URLs"""
    __tablename__ = 'urls'
    
    id = db.Column(db.Integer, primary_key=True)
    url = db.Column(db.String(500), unique=True, nullable=False)
    title = db.Column(db.String(500))
    html_content = db.Column(db.Text)
    status_code = db.Column(db.Integer)
    discovered_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_crawled = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    depth = db.Column(db.Integer, default=0)
    parent_url_id = db.Column(db.Integer, db.ForeignKey('urls.id'))
    
    # Relationships
    analysis_results = db.relationship('AnalysisResult', backref='url', lazy=True, cascade='all, delete-orphan')
    bitcoin_addresses = db.relationship('BitcoinAddress', backref='url', lazy=True, cascade='all, delete-orphan')
    images = db.relationship('ImageEvidence', backref='url', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'url': self.url,
            'title': self.title,
            'status_code': self.status_code,
            'discovered_at': self.discovered_at.isoformat() if self.discovered_at else None,
            'last_crawled': self.last_crawled.isoformat() if self.last_crawled else None,
            'is_active': self.is_active,
            'depth': self.depth
        }

class AnalysisResult(db.Model):
    """AI Analysis results for detected crimes"""
    __tablename__ = 'analysis_results'
    
    id = db.Column(db.Integer, primary_key=True)
    url_id = db.Column(db.Integer, db.ForeignKey('urls.id'), nullable=False)
    category = db.Column(db.String(100), nullable=False)  # drugs, weapons, fraud, normal
    confidence_score = db.Column(db.Float, nullable=False)
    detected_text = db.Column(db.Text)
    analysis_type = db.Column(db.String(50), default='text')  # text, image, video
    analyzed_at = db.Column(db.DateTime, default=datetime.utcnow)
    analysis_metadata = db.Column(db.JSON)  # Additional analysis data
    
    def to_dict(self):
        return {
            'id': self.id,
            'url_id': self.url_id,
            'category': self.category,
            'confidence_score': self.confidence_score,
            'detected_text': self.detected_text[:200] if self.detected_text else None,
            'analysis_type': self.analysis_type,
            'analyzed_at': self.analyzed_at.isoformat() if self.analyzed_at else None,
            'metadata': self.analysis_metadata
        }

class BitcoinAddress(db.Model):
    """Extracted Bitcoin wallet addresses"""
    __tablename__ = 'bitcoin_addresses'
    
    id = db.Column(db.Integer, primary_key=True)
    url_id = db.Column(db.Integer, db.ForeignKey('urls.id'), nullable=False)
    address = db.Column(db.String(100), nullable=False, index=True)
    address_type = db.Column(db.String(20), default='unknown')  # P2PKH, P2SH, Bech32
    first_seen = db.Column(db.DateTime, default=datetime.utcnow)
    transaction_count = db.Column(db.Integer, default=0)
    total_received = db.Column(db.Float, default=0.0)
    total_sent = db.Column(db.Float, default=0.0)
    balance = db.Column(db.Float, default=0.0)
    linked_addresses = db.Column(db.JSON)  # Related addresses
    address_metadata = db.Column(db.JSON)
    
    def to_dict(self):
        return {
            'id': self.id,
            'url_id': self.url_id,
            'address': self.address,
            'address_type': self.address_type,
            'first_seen': self.first_seen.isoformat() if self.first_seen else None,
            'transaction_count': self.transaction_count,
            'total_received': self.total_received,
            'total_sent': self.total_sent,
            'balance': self.balance,
            'linked_addresses': self.linked_addresses,
            'metadata': self.address_metadata
        }

class ImageEvidence(db.Model):
    """Extracted images with analysis results"""
    __tablename__ = 'image_evidence'
    
    id = db.Column(db.Integer, primary_key=True)
    url_id = db.Column(db.Integer, db.ForeignKey('urls.id'), nullable=False)
    image_url = db.Column(db.String(1000), nullable=False)
    local_path = db.Column(db.String(500))
    analysis_result_id = db.Column(db.Integer, db.ForeignKey('analysis_results.id'))
    detected_objects = db.Column(db.JSON)  # CV detection results
    confidence_score = db.Column(db.Float)
    extracted_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    analysis = db.relationship('AnalysisResult', backref='image_evidence', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'url_id': self.url_id,
            'image_url': self.image_url,
            'local_path': self.local_path,
            'detected_objects': self.detected_objects,
            'confidence_score': self.confidence_score,
            'extracted_at': self.extracted_at.isoformat() if self.extracted_at else None
        }
