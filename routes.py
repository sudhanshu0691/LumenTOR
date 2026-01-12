"""
Flask API Routes for LumenTOR
"""

from flask import Blueprint, jsonify, request
from models import db, URL, AnalysisResult, BitcoinAddress, ImageEvidence
from tor_crawler import TORCrawler
from nlp_analyzer import crime_detector
from bitcoin_tracer_enhanced import bitcoin_tracer
from cv_analyzer import vision_analyzer
from datetime import datetime
import threading
import os
import logging

logger = logging.getLogger(__name__)

# Blueprints
api_bp = Blueprint('api', __name__)
crawler_bp = Blueprint('crawler', __name__)

# Global crawler instance
crawler = None
crawler_thread = None

# Seed URLs for demonstration (replace with actual .onion URLs for real use)
DEFAULT_SEED_URLS = [
    'http://3g2upl4pq6kufc4m.onion',  # DuckDuckGo (safe example)
]

@crawler_bp.route('/start', methods=['POST'])
def start_crawler():
    """Start the TOR crawler"""
    global crawler, crawler_thread
    
    if crawler and crawler.is_running:
        return jsonify({'error': 'Crawler is already running'}), 400
    
    data = request.get_json() or {}
    seed_urls = data.get('seed_urls', DEFAULT_SEED_URLS)
    max_urls = data.get('max_urls', 20)
    
    # Initialize crawler
    crawler = TORCrawler()
    
    def crawl_worker():
        """Worker thread for crawling"""
        try:
            for result in crawler.crawl_recursive(seed_urls, max_urls):
                if result:
                    # Save URL to database
                    url_record = URL.query.filter_by(url=result['url']).first()
                    if not url_record:
                        url_record = URL(
                            url=result['url'],
                            title=result.get('title', ''),
                            html_content=result.get('html_content', ''),
                            status_code=result.get('status_code', 200),
                            depth=result.get('depth', 0)
                        )
                        db.session.add(url_record)
                        db.session.commit()
                    
                    # Extract and save Bitcoin addresses
                    text_content = result.get('text_content', '')
                    if text_content:
                        addresses = bitcoin_tracer.extract_addresses(text_content)
                        for addr in addresses:
                            existing = BitcoinAddress.query.filter_by(
                                url_id=url_record.id,
                                address=addr
                            ).first()
                            if not existing:
                                addr_info = bitcoin_tracer.get_address_info(addr)
                                if addr_info:
                                    btc_record = BitcoinAddress(
                                        url_id=url_record.id,
                                        address=addr,
                                        address_type=addr_info.get('address_type', 'unknown'),
                                        transaction_count=addr_info.get('transaction_count', 0),
                                        total_received=addr_info.get('total_received', 0),
                                        total_sent=addr_info.get('total_sent', 0),
                                        balance=addr_info.get('balance', 0)
                                    )
                                    db.session.add(btc_record)
                    
                    # Save images
                    for img_url in result.get('images', [])[:10]:  # Limit to 10 images per page
                        existing = ImageEvidence.query.filter_by(
                            url_id=url_record.id,
                            image_url=img_url
                        ).first()
                        if not existing:
                            img_record = ImageEvidence(
                                url_id=url_record.id,
                                image_url=img_url
                            )
                            db.session.add(img_record)
                    
                    db.session.commit()
        except Exception as e:
            print(f"Crawler error: {str(e)}")
    
    crawler_thread = threading.Thread(target=crawl_worker, daemon=True)
    crawler_thread.start()
    
    return jsonify({
        'status': 'started',
        'message': 'Crawler started successfully',
        'seed_urls': seed_urls,
        'max_urls': max_urls
    })

@crawler_bp.route('/stop', methods=['POST'])
def stop_crawler():
    """Stop the TOR crawler"""
    global crawler
    
    if not crawler or not crawler.is_running:
        return jsonify({'error': 'Crawler is not running'}), 400
    
    crawler.stop()
    
    return jsonify({
        'status': 'stopped',
        'message': 'Crawler stopped successfully'
    })

@crawler_bp.route('/status', methods=['GET'])
def crawler_status():
    """Get crawler status"""
    global crawler
    
    if not crawler:
        return jsonify({
            'is_running': False,
            'crawled_count': 0,
            'failed_count': 0
        })
    
    status = crawler.get_status()
    return jsonify(status)

@api_bp.route('/urls', methods=['GET'])
def get_urls():
    """Get all crawled URLs"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    
    urls = URL.query.order_by(URL.discovered_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'urls': [url.to_dict() for url in urls.items],
        'total': urls.total,
        'page': page,
        'per_page': per_page,
        'pages': urls.pages
    })

@api_bp.route('/analyze/<int:url_id>', methods=['POST'])
def analyze_url(url_id):
    """Trigger AI analysis for a specific URL"""
    url_record = URL.query.get_or_404(url_id)
    
    # Text analysis
    text_content = url_record.html_content or ''
    if not text_content and url_record.html_content:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(url_record.html_content, 'html.parser')
        text_content = soup.get_text()
    
    if text_content:
        nlp_result = crime_detector.analyze(text_content)
        
        # Save analysis result
        analysis = AnalysisResult(
            url_id=url_id,
            category=nlp_result['category'],
            confidence_score=nlp_result['confidence_score'],
            detected_text=nlp_result.get('detected_text', ''),
            analysis_type='text',
            analysis_metadata=nlp_result
        )
        db.session.add(analysis)
    
    # Image analysis with enhanced detection
    images = ImageEvidence.query.filter_by(url_id=url_id).all()
    for img in images[:10]:  # Analyze first 10 images
        try:
            cv_result = vision_analyzer.analyze_image(img.image_url)
            
            # Update image evidence with detailed results
            img.detected_objects = cv_result.get('detected_objects', [])
            img.confidence_score = cv_result.get('confidence_score', 0.0)
            
            # Save detailed image analysis result
            img_analysis = AnalysisResult(
                url_id=url_id,
                category=cv_result.get('category', 'normal'),
                confidence_score=cv_result.get('confidence_score', 0.0),
                analysis_type='image',
                analysis_metadata={
                    'detected_objects': cv_result.get('detected_objects', []),
                    'faces': cv_result.get('faces', []),
                    'bounding_boxes': cv_result.get('bounding_boxes', []),
                    'labels': cv_result.get('labels', []),
                    'method': cv_result.get('method', 'unknown')
                }
            )
            db.session.add(img_analysis)
        except Exception as e:
            logger.error(f"Error analyzing image {img.image_url}: {str(e)}")
            continue
    
    db.session.commit()
    
    return jsonify({
        'status': 'success',
        'message': f'Analysis completed for URL {url_id}',
        'url_id': url_id,
        'images_analyzed': len(images)
    })

@api_bp.route('/results', methods=['GET'])
def get_results():
    """Get all analysis results"""
    category = request.args.get('category')
    min_confidence = request.args.get('min_confidence', 0.0, type=float)
    
    query = AnalysisResult.query
    
    if category:
        query = query.filter_by(category=category)
    
    query = query.filter(AnalysisResult.confidence_score >= min_confidence)
    
    results = query.order_by(AnalysisResult.confidence_score.desc()).limit(100).all()
    
    return jsonify({
        'results': [result.to_dict() for result in results],
        'count': len(results)
    })

@api_bp.route('/bitcoin', methods=['GET'])
def get_bitcoin_addresses():
    """Get all extracted Bitcoin addresses"""
    addresses = BitcoinAddress.query.order_by(BitcoinAddress.first_seen.desc()).limit(100).all()
    
    return jsonify({
        'addresses': [addr.to_dict() for addr in addresses],
        'count': len(addresses)
    })

@api_bp.route('/bitcoin/<int:address_id>/trace', methods=['POST'])
def trace_bitcoin(address_id):
    """Trace Bitcoin address transactions"""
    btc_record = BitcoinAddress.query.get_or_404(address_id)
    
    trace_result = bitcoin_tracer.trace_transactions(btc_record.address, depth=1)
    
    # Update linked addresses
    if trace_result.get('linked_addresses'):
        btc_record.linked_addresses = trace_result['linked_addresses']
        db.session.commit()
    
    return jsonify(trace_result)

@api_bp.route('/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    total_urls = URL.query.count()
    active_urls = URL.query.filter_by(is_active=True).count()
    total_analyses = AnalysisResult.query.count()
    total_bitcoin = BitcoinAddress.query.count()
    
    # Category breakdown
    categories = db.session.query(
        AnalysisResult.category,
        db.func.count(AnalysisResult.id)
    ).group_by(AnalysisResult.category).all()
    
    category_stats = {cat: count for cat, count in categories}
    
    # Analysis type breakdown
    analysis_types = db.session.query(
        AnalysisResult.analysis_type,
        db.func.count(AnalysisResult.id)
    ).group_by(AnalysisResult.analysis_type).all()
    
    analysis_type_stats = {atype: count for atype, count in analysis_types}
    
    # High confidence detections
    high_confidence = AnalysisResult.query.filter(
        AnalysisResult.confidence_score >= 0.7
    ).count()
    
    return jsonify({
        'total_urls': total_urls,
        'active_urls': active_urls,
        'total_analyses': total_analyses,
        'total_bitcoin_addresses': total_bitcoin,
        'category_breakdown': category_stats or {'normal': total_analyses or 0},
        'analysis_type_breakdown': analysis_type_stats or {'text': total_analyses or 0},
        'high_confidence_detections': high_confidence,
        'timestamp': datetime.utcnow().isoformat()
    })

@api_bp.route('/images', methods=['GET'])
def get_images():
    """Get all extracted images"""
    url_id = request.args.get('url_id', type=int)
    
    query = ImageEvidence.query
    if url_id:
        query = query.filter_by(url_id=url_id)
    
    images = query.order_by(ImageEvidence.extracted_at.desc()).limit(100).all()
    
    return jsonify({
        'images': [img.to_dict() for img in images],
        'count': len(images)
    })

@api_bp.route('/analyze/video/<int:url_id>', methods=['POST'])
def analyze_video(url_id):
    """Analyze video content from a URL"""
    url_record = URL.query.get_or_404(url_id)
    
    data = request.get_json() or {}
    video_url = data.get('video_url')
    frame_interval = data.get('frame_interval', 5)
    
    if not video_url:
        return jsonify({'error': 'video_url is required'}), 400
    
    try:
        # Analyze video
        video_result = vision_analyzer.analyze_video(video_url, frame_interval)
        
        # Save video analysis result
        analysis = AnalysisResult(
            url_id=url_id,
            category=video_result.get('category', 'normal'),
            confidence_score=video_result.get('confidence_score', 0.0),
            analysis_type='video',
            analysis_metadata=video_result
        )
        db.session.add(analysis)
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': f'Video analysis completed for URL {url_id}',
            'url_id': url_id,
            'result': video_result
        })
    except Exception as e:
        logger.error(f"Error analyzing video: {str(e)}", exc_info=True)
        return jsonify({
            'status': 'error',
            'message': f'Failed to analyze video: {str(e)}'
        }), 500

@api_bp.route('/analyze/image/<int:image_id>', methods=['POST'])
def analyze_single_image(image_id):
    """Analyze a single image by ID"""
    image_record = ImageEvidence.query.get_or_404(image_id)
    
    try:
        # Analyze image with enhanced detection
        cv_result = vision_analyzer.analyze_image(image_record.image_url)
        
        # Update image evidence
        image_record.detected_objects = cv_result.get('detected_objects', [])
        image_record.confidence_score = cv_result.get('confidence_score', 0.0)
        
        # Save analysis result
        analysis = AnalysisResult(
            url_id=image_record.url_id,
            category=cv_result.get('category', 'normal'),
            confidence_score=cv_result.get('confidence_score', 0.0),
            analysis_type='image',
            analysis_metadata=cv_result
        )
        db.session.add(analysis)
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': f'Image analysis completed',
            'image_id': image_id,
            'result': cv_result
        })
    except Exception as e:
        logger.error(f"Error analyzing image: {str(e)}", exc_info=True)
        return jsonify({
            'status': 'error',
            'message': f'Failed to analyze image: {str(e)}'
        }), 500
