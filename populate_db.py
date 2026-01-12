"""
Populate Database with Realistic Dummy Data for LumenTOR
Simulates dark web crawling and analysis results
"""

import sys
sys.path.insert(0, '/e/techspint')

from app import app
from models import db, URL, AnalysisResult, BitcoinAddress, ImageEvidence
from datetime import datetime, timedelta
import random
import json

# Sample data
SAMPLE_ONION_URLS = [
    ('http://darkwebmarket.onion/drugs', 'Dark Web Marketplace - Drugs', 'marketplace'),
    ('http://weaponsdealer.onion/catalog', 'Weapons Catalog', 'weapons'),
    ('http://fraudschool.onion/courses', 'Fraud Academy', 'education'),
    ('http://bitcoinmixer.onion/', 'Bitcoin Mixing Service', 'crypto'),
    ('http://hitmanforhire.onion/services', 'Illegal Services', 'services'),
    ('http://dopesupply.onion/wholesale', 'Wholesale Supplier', 'marketplace'),
    ('http://gunrunner.onion/inventory', 'Weapon Inventory', 'inventory'),
    ('http://creditcardshop.onion/cards', 'Stolen Cards Marketplace', 'fraud'),
    ('http://hackingtools.onion/malware', 'Hacking Tools Store', 'malware'),
    ('http://counterfeitmoney.onion/produce', 'Counterfeit Production', 'fraud'),
    ('http://kidnapforsale.onion/victims', 'Trafficking Site', 'trafficking'),
    ('http://explosivesshop.onion/products', 'Explosives Marketplace', 'weapons'),
]

BITCOIN_ADDRESSES = [
    '1A1z7agoat1Bt6YJvUNVKwVXeJA7x7EZCJ',
    '1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2',
    '3J98t1WpEZ73CNmYviecrnyiWrnqRhWNLy',
    '1dice8EMCQAqgqWGSh8k84FwbVVVk3HQXf',
    '1LCCgGX7Bj8NQBh7YTZ8FaKVUUzEBkDvwt',
    '1N3H6c4mxp3vLDz7n5rFyDZ6Xz2p8F5k9Q',
    '3K4V2tWp1L5f9k2m4Qr6Wx7Y8Zu9A0Bc3D',
    'bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4',
    '1BwGAyXxBaT9DdcFM6ZxLkfSf5sCTBVKcH',
    '1QLbz7JHibxwhAw6DCpjMnBHj61MV3xn3o',
]

DETECTION_KEYWORDS = {
    'drugs': [
        'Looking for high quality cocaine',
        'Wholesale heroin supplier - best prices',
        'Fresh batch of MDMA available',
        'Premium methamphetamine crystals',
        'Fentanyl patches - pharma grade',
    ],
    'weapons': [
        'AK-47 rifles with ammunition',
        'Silenced pistols - untraceable',
        'C-4 explosives - bulk orders',
        'Hand grenades - military grade',
        'Bomb-making instructions available',
    ],
    'fraud': [
        'Stolen credit card numbers - VISA/MC',
        'Identity theft packages - complete documents',
        'Phishing kits - ready to deploy',
        'Counterfeit USD notes - high quality',
        'Forged passports and visas',
    ],
    'normal': [
        'Welcome to our website',
        'Latest blog posts and articles',
        'Contact us for more information',
        'Browse our product catalog',
        'Subscribe to our newsletter',
    ]
}

IMAGE_URLS = [
    'https://example.com/image1.jpg',
    'https://example.com/image2.png',
    'https://example.com/image3.jpg',
    'https://example.com/weapon.jpg',
    'https://example.com/substance.jpg',
    'https://example.com/cash.jpg',
]

def populate_urls():
    """Populate URL table with sample onion sites"""
    print("📍 Populating URLs...")
    
    for i, (url, title, category) in enumerate(SAMPLE_ONION_URLS):
        existing = URL.query.filter_by(url=url).first()
        if not existing:
            url_record = URL(
                url=url,
                title=title,
                html_content=f'<html><body>{title} - {category} related content</body></html>',
                status_code=200,
                discovered_at=datetime.utcnow() - timedelta(days=random.randint(1, 30)),
                last_crawled=datetime.utcnow() - timedelta(hours=random.randint(1, 48)),
                is_active=random.choice([True, True, False]),  # 2/3 active
                depth=random.randint(1, 5)
            )
            db.session.add(url_record)
    
    db.session.commit()
    print(f"✅ Added {len(SAMPLE_ONION_URLS)} URLs")

def populate_analysis_results():
    """Populate analysis results based on URLs"""
    print("📊 Populating Analysis Results...")
    
    urls = URL.query.all()
    count = 0
    
    for url in urls:
        # Determine category from title
        title_lower = url.title.lower()
        category = 'normal'
        
        if any(word in title_lower for word in ['drug', 'cocaine', 'heroin', 'marijuana']):
            category = 'drugs'
        elif any(word in title_lower for word in ['weapon', 'gun', 'rifle', 'explosive']):
            category = 'weapons'
        elif any(word in title_lower for word in ['fraud', 'credit card', 'stolen', 'counterfeit']):
            category = 'fraud'
        
        # Add 2-4 analysis results per URL
        num_analyses = random.randint(2, 4)
        for _ in range(num_analyses):
            # Text analysis
            detected_text = random.choice(DETECTION_KEYWORDS.get(category, DETECTION_KEYWORDS['normal']))
            
            analysis = AnalysisResult(
                url_id=url.id,
                category=category,
                confidence_score=random.uniform(0.65, 0.99) if category != 'normal' else random.uniform(0.01, 0.35),
                detected_text=detected_text,
                analysis_type='text',
                analyzed_at=datetime.utcnow() - timedelta(hours=random.randint(1, 24)),
                analysis_metadata={
                    'method': 'hybrid',
                    'keywords_found': random.randint(2, 8),
                    'ml_score': random.uniform(0.6, 1.0),
                    'keyword_score': random.uniform(0.5, 1.0)
                }
            )
            db.session.add(analysis)
            count += 1
        
        # Image analysis (2-3 per URL)
        num_images = random.randint(2, 3)
        for img_idx in range(num_images):
            if category != 'normal':
                img_analysis = AnalysisResult(
                    url_id=url.id,
                    category=category,
                    confidence_score=random.uniform(0.70, 0.95),
                    detected_text=f'Image {img_idx+1}: Detected {category}-related content',
                    analysis_type='image',
                    analyzed_at=datetime.utcnow() - timedelta(hours=random.randint(1, 24)),
                    analysis_metadata={
                        'objects_detected': random.randint(2, 6),
                        'faces': random.randint(0, 3),
                        'weapons': category == 'weapons',
                        'substances': category == 'drugs',
                        'method': 'cv_vision'
                    }
                )
                db.session.add(img_analysis)
                count += 1
    
    db.session.commit()
    print(f"✅ Added {count} analysis results")

def populate_bitcoin_addresses():
    """Populate Bitcoin addresses"""
    print("💰 Populating Bitcoin Addresses...")
    
    urls = URL.query.all()
    count = 0
    
    for url in urls:
        # Add 1-3 Bitcoin addresses per URL
        num_addrs = random.randint(1, 3)
        for _ in range(num_addrs):
            btc_addr = random.choice(BITCOIN_ADDRESSES)
            
            existing = BitcoinAddress.query.filter_by(
                url_id=url.id,
                address=btc_addr
            ).first()
            
            if not existing:
                bitcoin = BitcoinAddress(
                    url_id=url.id,
                    address=btc_addr,
                    address_type=random.choice(['P2PKH', 'P2SH', 'Bech32']),
                    first_seen=datetime.utcnow() - timedelta(days=random.randint(5, 60)),
                    transaction_count=random.randint(0, 150),
                    total_received=random.uniform(0.01, 50.5),
                    total_sent=random.uniform(0.0, 45.3),
                    balance=random.uniform(0.0, 20.0),
                    linked_addresses=random.sample(BITCOIN_ADDRESSES, random.randint(1, 3)),
                    address_metadata={
                        'risk_score': random.uniform(0.3, 1.0),
                        'last_activity': (datetime.utcnow() - timedelta(days=random.randint(1, 30))).isoformat(),
                        'is_flagged': random.choice([True, False, False]),
                        'flag_reason': 'High transaction volume' if random.random() > 0.7 else None
                    }
                )
                db.session.add(bitcoin)
                count += 1
    
    db.session.commit()
    print(f"✅ Added {count} Bitcoin addresses")

def populate_images():
    """Populate image evidence"""
    print("🖼️  Populating Image Evidence...")
    
    urls = URL.query.all()
    count = 0
    
    for url in urls:
        # Add 2-5 images per URL
        num_images = random.randint(2, 5)
        for img_num in range(num_images):
            image_url = random.choice(IMAGE_URLS)
            
            image_evidence = ImageEvidence(
                url_id=url.id,
                image_url=f'{image_url}?id={url.id}_{img_num}',
                local_path=f'/cache/images/{url.id}/{img_num}.jpg',
                detected_objects=random.sample(
                    ['person', 'vehicle', 'weapon', 'substance', 'money', 'document', 'computer'],
                    random.randint(1, 4)
                ),
                confidence_score=random.uniform(0.5, 0.99),
                extracted_at=datetime.utcnow() - timedelta(hours=random.randint(1, 48))
            )
            db.session.add(image_evidence)
            count += 1
    
    db.session.commit()
    print(f"✅ Added {count} image records")

def print_summary():
    """Print data summary"""
    print("\n" + "="*60)
    print("📈 DATABASE SUMMARY")
    print("="*60)
    
    with app.app_context():
        total_urls = URL.query.count()
        total_analyses = AnalysisResult.query.count()
        total_bitcoin = BitcoinAddress.query.count()
        total_images = ImageEvidence.query.count()
        
        # Category breakdown
        categories = db.session.query(
            AnalysisResult.category,
            db.func.count(AnalysisResult.id)
        ).group_by(AnalysisResult.category).all()
        
        print(f"\n✓ Total URLs: {total_urls}")
        print(f"✓ Total Analyses: {total_analyses}")
        print(f"✓ Total Bitcoin Addresses: {total_bitcoin}")
        print(f"✓ Total Images: {total_images}")
        
        print(f"\nCategory Breakdown:")
        for category, count in categories:
            print(f"  • {category.upper()}: {count}")
        
        print("\n" + "="*60)
        print("✅ DATABASE READY FOR DASHBOARD")
        print("="*60 + "\n")

if __name__ == '__main__':
    with app.app_context():
        # Clear existing data (optional)
        print("🗑️  Clearing existing data...")
        db.session.query(ImageEvidence).delete()
        db.session.query(BitcoinAddress).delete()
        db.session.query(AnalysisResult).delete()
        db.session.query(URL).delete()
        db.session.commit()
        print("✅ Cleared")
        
        # Populate data
        populate_urls()
        populate_analysis_results()
        populate_bitcoin_addresses()
        populate_images()
        
        # Print summary
        print_summary()
