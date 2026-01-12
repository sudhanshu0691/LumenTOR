# LumenTOR Architecture Documentation

## System Overview

LumenTOR is an AI-powered Dark Web intelligence system designed to automatically discover, crawl, and analyze hidden .onion services for illegal activities. The system combines TOR network crawling, multimodal AI analysis (NLP + Computer Vision), Bitcoin forensics, and structured evidence storage.

## Problem Statement

### Current Challenges

1. **Scale**: Manual investigation of Dark Web sites is time-consuming and cannot scale
2. **Volume**: Thousands of hidden services exist, making comprehensive monitoring impossible
3. **Multimodal Content**: Illegal activities span text, images, and videos
4. **Financial Trails**: Cryptocurrency transactions are difficult to trace manually
5. **Evidence Management**: Lack of structured storage for legal proceedings

### Why Existing Solutions Fail

- **Manual Tools**: Require human operators, slow and error-prone
- **Single-Modal Analysis**: Only analyze text OR images, not both
- **No Financial Integration**: Don't connect content to Bitcoin transactions
- **Poor Evidence Chain**: Results not structured for legal use

## Solution: LumenTOR

### Core Innovation

1. **Automated TOR Crawling**: Discovers and crawls .onion services automatically
2. **Multimodal AI**: Analyzes text (NLP) + images/videos (CV) simultaneously
3. **Financial Forensics**: Extracts and traces Bitcoin addresses
4. **Pattern Recognition**: Correlates identities and activities
5. **Evidence Database**: Structured storage for legal proceedings

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Admin Dashboard (Web UI)                  │
│              HTML/CSS/JavaScript + Chart.js                   │
└───────────────────────┬─────────────────────────────────────┘
                        │ HTTP/REST
┌───────────────────────▼─────────────────────────────────────┐
│                    Flask Backend API                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Crawler API  │  │ Analysis API │  │  Stats API   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└───────┬──────────────────┬──────────────────┬───────────────┘
        │                  │                  │
┌───────▼──────┐  ┌────────▼────────┐  ┌─────▼──────────┐
│ TOR Crawler  │  │  AI Analysis    │  │  Bitcoin Tracer│
│              │  │  Engine         │  │                │
│ - SOCKS Proxy│  │  - NLP Analyzer │  │  - Address Ext │
│ - Link Extract│ │  - CV Analyzer  │  │  - Transaction │
│ - Content    │  │  - Pattern Match│  │  - Tracing     │
└───────┬──────┘  └─────────────────┘  └────────────────┘
        │
        │ TOR Network (SOCKS5)
        ▼
┌─────────────────────────────────────────────────────────────┐
│                    Dark Web (.onion)                        │
└─────────────────────────────────────────────────────────────┘

        ┌──────────────────────────────────────┐
        │      Evidence Database (SQLite)      │
        │  - URLs, Analysis Results            │
        │  - Bitcoin Addresses                 │
        │  - Image Evidence                    │
        └──────────────────────────────────────┘
```

## Module Breakdown

### 1. TOR Crawler Module (`tor_crawler.py`)

**Purpose**: Discover and crawl .onion services through TOR network

**Key Features**:
- SOCKS5 proxy integration (TOR on port 9050)
- Recursive link following with depth control
- HTML content extraction
- Image URL extraction
- Text extraction and cleaning
- Timeout and error handling
- Rate limiting to avoid detection

**Technical Details**:
- Uses `requests` library with SOCKS proxy
- BeautifulSoup for HTML parsing
- Depth-limited BFS crawling algorithm
- Respects robots.txt (future enhancement)

### 2. NLP Analyzer Module (`nlp_analyzer.py`)

**Purpose**: Detect illegal activities in text content

**Key Features**:
- Keyword-based detection (drugs, weapons, fraud)
- Machine learning classification (TF-IDF + Naive Bayes)
- Hybrid approach (70% ML, 30% keywords)
- Confidence scoring
- Relevant text snippet extraction

**Categories Detected**:
- **Drugs**: Cocaine, heroin, marijuana, etc.
- **Weapons**: Firearms, ammunition, explosives
- **Fraud**: Identity theft, phishing, scams
- **Normal**: Legitimate content

**Technical Details**:
- NLTK for text processing
- scikit-learn for ML classification
- Custom keyword dictionaries
- Confidence threshold: 0.5 (configurable)

### 3. Computer Vision Analyzer (`cv_analyzer.py`)

**Purpose**: Analyze images and videos for illegal content

**Key Features**:
- External API integration (OpenAI Vision, Google Vision)
- Image download and processing
- Object detection
- Category classification
- Fallback mechanism if APIs unavailable

**Technical Details**:
- Base64 image encoding
- API key configuration via environment variables
- Graceful degradation if APIs unavailable
- Supports multiple vision providers

### 4. Bitcoin Tracer Module (`bitcoin_tracer.py`)

**Purpose**: Extract and trace Bitcoin addresses

**Key Features**:
- Regex-based address extraction
- Address validation (P2PKH, P2SH, Bech32)
- Blockchain.info API integration
- Transaction history lookup
- Basic address clustering
- Financial link analysis

**Technical Details**:
- Multiple regex patterns for different address types
- Blockchain.info public API
- Transaction depth limiting (configurable)
- Address relationship mapping

### 5. Database Models (`models.py`)

**Purpose**: Structured evidence storage

**Tables**:
1. **URLs**: Crawled .onion URLs with metadata
2. **AnalysisResults**: AI analysis results with confidence scores
3. **BitcoinAddresses**: Extracted addresses with transaction data
4. **ImageEvidence**: Image URLs with CV analysis results

**Relationships**:
- One URL → Many AnalysisResults
- One URL → Many BitcoinAddresses
- One URL → Many ImageEvidence
- One AnalysisResult → One ImageEvidence (optional)

### 6. Flask Backend (`app.py`, `routes.py`)

**Purpose**: RESTful API for system control

**Endpoints**:
- `POST /api/crawler/start` - Start crawling
- `POST /api/crawler/stop` - Stop crawling
- `GET /api/crawler/status` - Get crawler status
- `GET /api/urls` - List crawled URLs
- `POST /api/analyze/<url_id>` - Trigger analysis
- `GET /api/results` - Get analysis results
- `GET /api/bitcoin` - Get Bitcoin addresses
- `POST /api/bitcoin/<id>/trace` - Trace address
- `GET /api/stats` - System statistics

### 7. Admin Dashboard (`templates/dashboard.html`)

**Purpose**: Visual interface for monitoring and control

**Features**:
- Real-time crawler status
- System statistics cards
- Crime category distribution chart
- Crawled URLs table
- Analysis results grid
- Bitcoin address display
- Filtering and search capabilities

## Data Flow

### Crawling Workflow

1. **Start Crawler**: User clicks "Start Crawler" button
2. **Initialize**: TOR crawler connects via SOCKS proxy
3. **Seed URLs**: Begin with predefined .onion URLs
4. **Crawl**: Fetch HTML content, extract links/images
5. **Store**: Save URL, HTML, text to database
6. **Discover**: Add new .onion links to queue
7. **Repeat**: Continue until max URLs or stopped

### Analysis Workflow

1. **Trigger**: User clicks "Analyze" on a URL
2. **Text Analysis**: NLP analyzer processes HTML text
3. **Image Analysis**: CV analyzer processes extracted images
4. **Bitcoin Extraction**: Extract addresses from text
5. **Store Results**: Save analysis results to database
6. **Update Dashboard**: Refresh UI with new results

### Evidence Chain

1. **Discovery**: URL discovered and timestamped
2. **Crawling**: Content extracted and stored
3. **Analysis**: AI analysis performed with confidence scores
4. **Correlation**: Bitcoin addresses linked to content
5. **Export**: Structured data ready for legal proceedings

## Technology Stack

### Backend
- **Python 3.9+**: Core language
- **Flask**: Web framework
- **SQLAlchemy**: ORM for database
- **requests**: HTTP client with TOR support
- **BeautifulSoup**: HTML parsing
- **scikit-learn**: Machine learning
- **NLTK**: Natural language processing

### Frontend
- **HTML5/CSS3**: Structure and styling
- **JavaScript (ES6+)**: Interactivity
- **Chart.js**: Data visualization
- **Responsive Design**: Mobile-friendly

### Infrastructure
- **TOR**: Anonymity network
- **SQLite**: Database (PoC)
- **PostgreSQL**: Production database (future)

### External Services
- **OpenAI Vision API**: Image analysis
- **Google Vision API**: Alternative image analysis
- **Blockchain.info API**: Bitcoin data

## Security Considerations

### Ethical Framework

1. **Authorized Use Only**: For law enforcement and authorized research
2. **Data Protection**: Encrypted storage, access controls
3. **Rate Limiting**: Respectful crawling, avoid DDoS
4. **Legal Compliance**: Follow local laws and regulations
5. **Privacy**: Anonymize non-criminal data

### Technical Security

1. **TOR Integration**: All traffic routed through TOR
2. **Input Validation**: Sanitize all user inputs
3. **SQL Injection Prevention**: Use ORM parameterized queries
4. **API Key Management**: Environment variables, never hardcode
5. **Error Handling**: Don't expose sensitive information

## Scalability & Performance

### Current Limitations (PoC)

- Single-threaded crawling
- SQLite database (not for production)
- Limited API rate limits
- Basic ML models

### Future Enhancements

1. **Distributed Crawling**: Multiple crawler instances
2. **Message Queue**: RabbitMQ/Kafka for async processing
3. **Caching**: Redis for frequently accessed data
4. **Advanced ML**: BERT, GPT-based models
5. **Graph Database**: Neo4j for relationship mapping
6. **Real-time Streaming**: WebSocket updates
7. **Microservices**: Separate services for each module

## Deployment

### Development Setup

```bash
# Install TOR
# Download from torproject.org

# Setup Python environment
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Initialize database
python scripts/init_db.py

# Run application
python app.py
```

### Production Deployment

1. **Database**: PostgreSQL with connection pooling
2. **Web Server**: Gunicorn + Nginx reverse proxy
3. **Process Management**: Supervisor or systemd
4. **Monitoring**: Prometheus + Grafana
5. **Logging**: ELK stack (Elasticsearch, Logstash, Kibana)
6. **Containerization**: Docker + Kubernetes (optional)

## Future Roadmap

### Phase 1: Enhanced AI
- Fine-tuned BERT models
- Multi-language support
- Advanced pattern recognition

### Phase 2: Financial Forensics
- Ethereum address tracing
- Monero transaction analysis
- Cross-chain analysis

### Phase 3: Identity Correlation
- Graph database integration
- Social network analysis
- Pseudonym linking

### Phase 4: Real-time Intelligence
- Live monitoring dashboard
- Alert system
- Automated reporting

## Conclusion

LumenTOR provides a comprehensive, AI-powered solution for Dark Web intelligence gathering. Its modular architecture allows for easy extension and scaling, while its focus on evidence management makes it suitable for legal proceedings. The system demonstrates the potential of combining multiple AI technologies to solve complex cybersecurity challenges.
