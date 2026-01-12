"""
Real-time continuous data generation for LumenTOR dashboard
Simulates live crawling, analysis, and Bitcoin detection
"""

import random
import threading
import time
from datetime import datetime, timedelta
import json
from models import db, URL, AnalysisResult, BitcoinAddress, ImageEvidence
import logging

logger = logging.getLogger('realtime_data_generator')

# Dark web URLs pool for simulation
ONION_URLS = [
    "http://darkwebmarket.onion",
    "http://crimeexchange.onion",
    "http://illicitforum.onion",
    "http://hiddentrader.onion",
    "http://torrentdepot.onion",
    "http://encryptedvault.onion",
    "http://anonservices.onion",
    "http://secretauction.onion",
    "http://covertnetwork.onion",
    "http://privatehaven.onion",
]

# Crime categories and keywords
CRIME_DATA = {
    'drugs': {
        'keywords': ['cocaine', 'heroin', 'fentanyl', 'methamphetamine', 'mdma', 'lsd', 'amphetamine'],
        'snippets': [
            'High quality pharmaceutical grade',
            'Bulk orders accepted',
            'Discrete shipping worldwide',
            'Laboratory tested purity',
            'Escrow protected transactions'
        ]
    },
    'weapons': {
        'keywords': ['firearms', 'ammunition', 'explosives', 'gunpowder', 'silencer', 'fully automatic'],
        'snippets': [
            'Military grade equipment',
            'No serialization',
            'Untraceable delivery',
            'Custom modifications available',
            'Professional grade weapons'
        ]
    },
    'fraud': {
        'keywords': ['stolen data', 'credit cards', 'ssn', 'bank account', 'phishing kit', 'malware'],
        'snippets': [
            'Fresh CVV database',
            'Leaked corporate files',
            'Hacked accounts for sale',
            'Exploit kit available',
            'Zero-day vulnerabilities'
        ]
    }
}

# Bitcoin addresses patterns
BTC_ADDRESSES = [
    "1A1z7agoat1Bt6YJvUNVKwVXeJA7x7EZCJ",
    "1dice8EMCQAqgqWGSh8k84FwbVVVk3HQXf",
    "1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2",
    "3J98t1WpEZ73CNmYviecrnyiWrnqRhWNLy",
    "1QLbz7JHibxwhAw6DCpjMnBHj61MV3xn3o",
    "3K4V2tWp1L5f9k2m4Qr6Wx7Y8Zu9A0Bc3D",
    "1N3H6c4mxp3vLDz7n5rFyDZ6Xz2p8F5k9Q",
    "1LCCgGX7Bj8NQBh7YTZ8FaKVUUzEBkDvwt",
    "bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4",
    "bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq",
]

# Image detection objects
IMAGE_OBJECTS = [
    ['money', 'substance', 'person'],
    ['weapon', 'document', 'computer'],
    ['vehicle', 'money', 'substance'],
    ['drug_paraphernalia', 'cash', 'scales'],
    ['firearm', 'ammunition', 'scope'],
    ['encrypted_device', 'laptop', 'sim_card'],
    ['person', 'building', 'vehicle'],
    ['document', 'passport', 'card'],
]

class RealtimeDataGenerator:
    def __init__(self, app=None):
        self.app = app
        self.running = False
        self.thread = None
        self.data_interval = 15  # Generate new data every 15 seconds
        
    def start(self, app=None):
        """Start the real-time data generation"""
        if app:
            self.app = app
        
        if not self.running and self.app:
            self.running = True
            self.thread = threading.Thread(target=self._generate_loop, daemon=True)
            self.thread.start()
            logger.info("[OK] Real-time data generator started")
    
    def stop(self):
        """Stop the real-time data generation"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info("[STOPPED] Real-time data generator stopped")
    
    def _generate_loop(self):
        """Main generation loop"""
        while self.running:
            try:
                with self.app.app_context():
                    self._generate_new_data()
                    time.sleep(self.data_interval)
            except Exception as e:
                logger.error(f"Error in data generation: {e}")
                time.sleep(5)
    
    def _generate_new_data(self):
        """Generate and insert new realistic data"""
        # 70% chance to generate new URL
        if random.random() < 0.7:
            self._create_new_url()
        
        # 80% chance to generate analysis results
        if random.random() < 0.8:
            self._create_new_analysis()
        
        # 60% chance to generate Bitcoin address
        if random.random() < 0.6:
            self._create_new_bitcoin_address()
        
        # 50% chance to generate image evidence
        if random.random() < 0.5:
            self._create_new_image()
    
    def _create_new_url(self):
        """Create a new crawled URL"""
        try:
            # Get existing URLs or create new
            existing_urls = URL.query.all()
            
            if existing_urls:
                # Sometimes reference existing URL as parent
                parent = random.choice(existing_urls) if random.random() < 0.3 else None
                parent_id = parent.id if parent else None
            else:
                parent_id = None
            
            # Create new URL
            url = URL(
                url=random.choice(ONION_URLS) + f"/page/{random.randint(100, 9999)}",
                title=f"Dark Web Resource {random.randint(1000, 9999)}",
                html_content=f"<html>Content for indexed page {random.randint(1, 1000)}</html>",
                status_code=200,
                discovered_at=datetime.utcnow() - timedelta(hours=random.randint(0, 24)),
                last_crawled=datetime.utcnow(),
                is_active=True,
                depth=random.randint(1, 5),
                parent_url_id=parent_id
            )
            db.session.add(url)
            db.session.commit()
            logger.info(f"[NEW] URL created: {url.url[:50]}...")
        except Exception as e:
            logger.error(f"Error creating URL: {e}")
            db.session.rollback()
    
    def _create_new_analysis(self):
        """Create new analysis result"""
        try:
            urls = URL.query.all()
            if not urls:
                return
            
            url = random.choice(urls)
            category = random.choice(['drugs', 'weapons', 'fraud', 'normal'])
            
            crime_info = CRIME_DATA.get(category, {})
            keywords = crime_info.get('keywords', [])
            snippets = crime_info.get('snippets', [])
            
            detected_text = random.choice(snippets) if snippets else "Content detected"
            
            # Higher confidence for detected crimes, lower for normal
            if category == 'normal':
                confidence = random.uniform(0.1, 0.4)
            else:
                confidence = random.uniform(0.65, 0.98)
            
            analysis = AnalysisResult(
                url_id=url.id,
                category=category,
                confidence_score=round(confidence, 3),
                detected_text=detected_text,
                analysis_type=random.choice(['nlp', 'cv', 'hybrid']),
                analyzed_at=datetime.utcnow(),
                analysis_metadata=json.dumps({
                    'keywords_found': random.sample(keywords, min(3, len(keywords))),
                    'risk_level': 'HIGH' if confidence > 0.8 else 'MEDIUM' if confidence > 0.6 else 'LOW',
                    'flagged': confidence > 0.75
                })
            )
            db.session.add(analysis)
            db.session.commit()
            logger.info(f"[ANALYSIS] {category.upper()} detected (confidence: {confidence:.2f})")
        except Exception as e:
            logger.error(f"Error creating analysis: {e}")
            db.session.rollback()
    
    def _create_new_bitcoin_address(self):
        """Create new Bitcoin address record"""
        try:
            urls = URL.query.all()
            if not urls:
                return
            
            url = random.choice(urls)
            address = random.choice(BTC_ADDRESSES)
            
            # Check if address already exists for this URL
            existing = BitcoinAddress.query.filter_by(
                url_id=url.id,
                address=address
            ).first()
            
            if existing:
                return
            
            btc_record = BitcoinAddress(
                url_id=url.id,
                address=address,
                address_type=random.choice(['P2PKH', 'P2SH', 'Bech32']),
                first_seen=datetime.utcnow() - timedelta(days=random.randint(1, 60)),
                transaction_count=random.randint(5, 200),
                total_received=round(random.uniform(0.1, 50), 8),
                total_sent=round(random.uniform(0.05, 40), 8),
                balance=round(random.uniform(0, 30), 8),
                linked_addresses=json.dumps(random.sample(BTC_ADDRESSES, random.randint(1, 3))),
                address_metadata=json.dumps({
                    'risk_score': round(random.uniform(0.3, 0.95), 2),
                    'last_activity': (datetime.utcnow() - timedelta(hours=random.randint(1, 72))).isoformat(),
                    'is_flagged': random.random() < 0.4,
                    'flag_reason': random.choice(['suspicious_pattern', 'known_criminal', 'mixer_input', None])
                })
            )
            db.session.add(btc_record)
            db.session.commit()
            logger.info(f"[BITCOIN] New address: {address[:15]}... detected")
        except Exception as e:
            logger.error(f"Error creating Bitcoin record: {e}")
            db.session.rollback()
    
    def _create_new_image(self):
        """Create new image evidence record"""
        try:
            urls = URL.query.all()
            if not urls:
                return
            
            url = random.choice(urls)
            
            image = ImageEvidence(
                url_id=url.id,
                image_url=f"https://example.com/images/{random.randint(1000, 9999)}.jpg",
                local_path=f"/cache/images/{url.id}/{random.randint(0, 10)}.jpg",
                analysis_result_id=random.choice([r.id for r in url.analysis_results]) if url.analysis_results else None,
                detected_objects=json.dumps(random.choice(IMAGE_OBJECTS)),
                confidence_score=round(random.uniform(0.5, 0.99), 3),
                extracted_at=datetime.utcnow() - timedelta(hours=random.randint(0, 48))
            )
            db.session.add(image)
            db.session.commit()
            logger.info(f"[IMAGE] Evidence extracted from URL {url.id}")
        except Exception as e:
            logger.error(f"Error creating image record: {e}")
            db.session.rollback()


# Global instance
realtime_generator = RealtimeDataGenerator()


def start_realtime_data_generation(app):
    """Initialize and start real-time data generation"""
    realtime_generator.start(app)


def stop_realtime_data_generation():
    """Stop real-time data generation"""
    realtime_generator.stop()
