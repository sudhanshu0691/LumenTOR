"""
Quick system test for LumenTOR
Tests all major components
"""

import sys
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_imports():
    """Test all imports"""
    logger.info("Testing imports...")
    try:
        from app import app, db
        from models import URL, AnalysisResult, BitcoinAddress, ImageEvidence
        from tor_crawler import TORCrawler
        from nlp_analyzer import crime_detector
        from bitcoin_tracer import bitcoin_tracer
        from cv_analyzer import vision_analyzer
        logger.info("✅ All imports successful")
        return True
    except Exception as e:
        logger.error(f"❌ Import error: {str(e)}")
        return False

def test_database():
    """Test database connection"""
    logger.info("Testing database...")
    try:
        from app import app
        from models import URL
        with app.app_context():
            # Try to query
            count = URL.query.count()
            logger.info(f"✅ Database connection successful (URLs: {count})")
            return True
    except Exception as e:
        logger.error(f"❌ Database error: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return False

def test_nlp():
    """Test NLP analyzer"""
    logger.info("Testing NLP analyzer...")
    try:
        from nlp_analyzer import crime_detector
        test_text = "Looking to buy cocaine and weapons. Contact for details."
        result = crime_detector.analyze(test_text)
        logger.info(f"✅ NLP test: {result['category']} (confidence: {result['confidence_score']:.2f})")
        return True
    except Exception as e:
        logger.error(f"❌ NLP error: {str(e)}")
        return False

def test_bitcoin():
    """Test Bitcoin tracer"""
    logger.info("Testing Bitcoin tracer...")
    try:
        from bitcoin_tracer import bitcoin_tracer
        test_text = "Send payment to 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"
        addresses = bitcoin_tracer.extract_addresses(test_text)
        logger.info(f"✅ Bitcoin extraction: Found {len(addresses)} addresses")
        return True
    except Exception as e:
        logger.error(f"❌ Bitcoin tracer error: {str(e)}")
        return False

def test_vision():
    """Test Vision analyzer"""
    logger.info("Testing Vision analyzer...")
    try:
        from cv_analyzer import vision_analyzer
        logger.info(f"✅ Vision analyzer initialized")
        logger.info(f"   - Google Vision: {vision_analyzer.use_google_vision}")
        logger.info(f"   - Gemini: {vision_analyzer.use_gemini}")
        return True
    except Exception as e:
        logger.error(f"❌ Vision analyzer error: {str(e)}")
        return False

def test_api():
    """Test Flask app"""
    logger.info("Testing Flask app...")
    try:
        from app import app
        with app.test_client() as client:
            response = client.get('/health')
            if response.status_code == 200:
                logger.info("✅ Flask app responding")
                return True
            else:
                logger.error(f"❌ Flask app returned status {response.status_code}")
                return False
    except Exception as e:
        logger.error(f"❌ Flask app error: {str(e)}")
        return False

def main():
    """Run all tests"""
    logger.info("=" * 50)
    logger.info("LumenTOR System Test")
    logger.info("=" * 50)
    
    tests = [
        ("Imports", test_imports),
        ("Database", test_database),
        ("NLP Analyzer", test_nlp),
        ("Bitcoin Tracer", test_bitcoin),
        ("Vision Analyzer", test_vision),
        ("Flask API", test_api)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            logger.error(f"Test {name} failed with exception: {str(e)}")
            results.append((name, False))
        logger.info("")
    
    # Summary
    logger.info("=" * 50)
    logger.info("Test Summary")
    logger.info("=" * 50)
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        logger.info(f"{name}: {status}")
    
    logger.info("")
    logger.info(f"Total: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 All tests passed! System is ready.")
        return 0
    else:
        logger.warning("⚠️  Some tests failed. Check logs above.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
