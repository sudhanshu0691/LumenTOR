"""
LumenTOR - AI-Powered Dark Web Intelligence System
Main Flask Application Entry Point
"""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import os
from datetime import datetime
import logging
from dotenv import load_dotenv
from config import config
from models import db

# Load environment variables from .env file if it exists
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('lumentor.log')
    ]
)

logger = logging.getLogger(__name__)

# Get configuration
env = os.environ.get('FLASK_ENV', 'development')
app_config = config.get(env, config['default'])

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(app_config)

# Initialize database with app
db.init_app(app)
CORS(app)

# Import models and routes
from models import URL, AnalysisResult, BitcoinAddress, ImageEvidence
from routes import api_bp, crawler_bp
from realtime_data_generator import start_realtime_data_generation, stop_realtime_data_generation

# Register blueprints
app.register_blueprint(api_bp, url_prefix='/api')
app.register_blueprint(crawler_bp, url_prefix='/api/crawler')

# Dashboard route
@app.route('/')
def index():
    """Render the landing page"""
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """Render the admin dashboard"""
    return render_template('dashboard.html')

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'version': '1.0.0'
    })

if __name__ == '__main__':
    # Create database tables
    with app.app_context():
        try:
            db.create_all()
            logger.info("Database tables created successfully")

            # Start real-time data generation
            start_realtime_data_generation(app)
            logger.info("[REALTIME] Data generation started - dashboard will update continuously")
        except Exception as e:
            logger.error(f"Error creating database tables: {str(e)}")
    
    # Run the application
    logger.info(f"Starting LumenTOR on http://0.0.0.0:5000")
    logger.info(f"Environment: {env}")
    logger.info(f"Debug mode: {app.config['DEBUG']}")
    
    try:
        app.run(debug=app.config['DEBUG'], host='0.0.0.0', port=5000)
    finally:
        # Stop real-time generation on shutdown
        stop_realtime_data_generation()
