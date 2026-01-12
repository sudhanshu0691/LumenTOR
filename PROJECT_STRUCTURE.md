# LumenTOR Project Structure

```
lumentor/
│
├── app.py                      # Main Flask application entry point
├── models.py                   # Database models (URL, AnalysisResult, BitcoinAddress, ImageEvidence)
├── routes.py                   # Flask API routes and endpoints
│
├── tor_crawler.py              # TOR-based Dark Web crawler
├── nlp_analyzer.py             # NLP crime detection system
├── bitcoin_tracer.py           # Bitcoin address extraction and tracing
├── cv_analyzer.py              # Computer vision image/video analysis
│
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variables template
├── .gitignore                  # Git ignore rules
│
├── templates/
│   └── dashboard.html          # Admin dashboard HTML
│
├── static/
│   ├── css/
│   │   └── dashboard.css      # Dashboard styling
│   ├── js/
│   │   └── dashboard.js       # Dashboard JavaScript
│   └── images/                 # Downloaded images storage
│
├── scripts/
│   └── init_db.py             # Database initialization script
│
├── README.md                   # Project overview and documentation
├── ARCHITECTURE.md             # System architecture documentation
├── SETUP.md                    # Detailed setup instructions
├── QUICKSTART.md               # Quick start guide
├── HACKATHON_PITCH.md          # Presentation and pitch materials
└── PROJECT_STRUCTURE.md        # This file
```

## File Descriptions

### Core Application Files

- **app.py**: Flask application initialization, database setup, main routes
- **models.py**: SQLAlchemy database models for evidence storage
- **routes.py**: REST API endpoints for crawler control and data access

### Analysis Modules

- **tor_crawler.py**: TOR network crawler with SOCKS proxy support
- **nlp_analyzer.py**: Natural language processing for text-based crime detection
- **bitcoin_tracer.py**: Bitcoin address extraction and transaction tracing
- **cv_analyzer.py**: Computer vision analysis using external APIs

### Frontend

- **templates/dashboard.html**: Main admin dashboard interface
- **static/css/dashboard.css**: Dashboard styling and responsive design
- **static/js/dashboard.js**: Dashboard interactivity and API calls

### Documentation

- **README.md**: Project overview, features, installation
- **ARCHITECTURE.md**: Detailed system architecture and design
- **SETUP.md**: Comprehensive setup and troubleshooting guide
- **QUICKSTART.md**: 5-minute quick start guide
- **HACKATHON_PITCH.md**: Presentation materials and pitch script

### Configuration

- **requirements.txt**: Python package dependencies
- **.env.example**: Environment variables template
- **.gitignore**: Git ignore patterns

### Scripts

- **scripts/init_db.py**: Database table creation script

## Key Components

### Backend Architecture

```
Flask App (app.py)
    ├── Models (models.py)
    │   ├── URL
    │   ├── AnalysisResult
    │   ├── BitcoinAddress
    │   └── ImageEvidence
    │
    ├── Routes (routes.py)
    │   ├── Crawler Control
    │   ├── Analysis APIs
    │   └── Data Retrieval
    │
    └── Analysis Modules
        ├── TOR Crawler
        ├── NLP Analyzer
        ├── Bitcoin Tracer
        └── CV Analyzer
```

### Data Flow

```
User Action (Dashboard)
    ↓
Flask API (routes.py)
    ↓
Analysis Module (tor_crawler/nlp_analyzer/etc.)
    ↓
Database (models.py via SQLAlchemy)
    ↓
Response to Dashboard
```

## Database Schema

### Tables

1. **urls**: Crawled .onion URLs
2. **analysis_results**: AI analysis results
3. **bitcoin_addresses**: Extracted Bitcoin addresses
4. **image_evidence**: Image URLs and CV results

### Relationships

- URL → Many AnalysisResults
- URL → Many BitcoinAddresses
- URL → Many ImageEvidence
- AnalysisResult → Optional ImageEvidence

## API Endpoints

### Crawler Control
- `POST /api/crawler/start` - Start crawling
- `POST /api/crawler/stop` - Stop crawling
- `GET /api/crawler/status` - Get status

### Data Access
- `GET /api/urls` - List crawled URLs
- `GET /api/results` - Get analysis results
- `GET /api/bitcoin` - Get Bitcoin addresses
- `GET /api/stats` - System statistics

### Analysis
- `POST /api/analyze/<url_id>` - Trigger analysis
- `POST /api/bitcoin/<id>/trace` - Trace address

## Environment Variables

Required:
- `SECRET_KEY` - Flask secret key
- `DATABASE_URL` - Database connection string

Optional:
- `TOR_PROXY` - TOR proxy host (default: 127.0.0.1)
- `TOR_PORT` - TOR proxy port (default: 9050)
- `OPENAI_API_KEY` - For image analysis
- `GOOGLE_VISION_API_KEY` - Alternative image analysis

## Dependencies

### Core
- Flask, Flask-SQLAlchemy, Flask-CORS
- SQLAlchemy

### TOR
- PySocks, requests

### AI/ML
- scikit-learn, NLTK, transformers
- torch (optional, for advanced models)

### Computer Vision
- openai, google-cloud-vision
- Pillow

### Utilities
- beautifulsoup4, lxml
- python-dotenv

## Development Workflow

1. **Setup**: Follow QUICKSTART.md
2. **Development**: Edit modules, test locally
3. **Testing**: Use dashboard to test features
4. **Documentation**: Update relevant .md files
5. **Deployment**: Follow SETUP.md production section

## Production Considerations

- Replace SQLite with PostgreSQL
- Use Gunicorn instead of Flask dev server
- Add Nginx reverse proxy
- Configure proper logging
- Set up monitoring
- Use environment variables for secrets
- Enable HTTPS
- Implement authentication/authorization

---

For detailed information, see:
- **README.md** - Overview and features
- **ARCHITECTURE.md** - System design
- **SETUP.md** - Installation guide
- **HACKATHON_PITCH.md** - Presentation materials
