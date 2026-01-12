# LumenTOR Setup Guide

## Prerequisites

### 1. Install TOR Browser

**Windows:**
- Download from: https://www.torproject.org/download/
- Install and run TOR Browser
- TOR will run on port 9050 (SOCKS proxy)

**Linux:**
```bash
sudo apt-get install tor
sudo systemctl start tor
```

**macOS:**
```bash
brew install tor
brew services start tor
```

**Verify TOR is running:**
```bash
# Check if port 9050 is listening
netstat -an | grep 9050
```

### 2. Python Environment

**Python 3.9+ required**

```bash
# Check Python version
python --version

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: Some packages may require additional system dependencies:
- `lxml` may need `libxml2` and `libxslt` (Linux)
- `Pillow` may need image libraries

### 4. Download NLTK Data

```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
```

Or run:
```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
```

## Configuration

### 1. Environment Variables

Create a `.env` file in the project root (copy from `.env.example`):

```bash
# Windows PowerShell
Copy-Item .env.example .env

# Linux/macOS
cp .env.example .env
```

Edit `.env` and configure:
- `SECRET_KEY`: Change to a random secret key
- `TOR_PROXY`: Default is 127.0.0.1
- `TOR_PORT`: Default is 9050
- `OPENAI_API_KEY`: Optional, for image analysis
- `GOOGLE_VISION_API_KEY`: Optional, for image analysis

### 2. Initialize Database

```bash
python scripts/init_db.py
```

This creates the SQLite database with all necessary tables.

## Running the Application

### Development Mode

```bash
python app.py
```

The application will be available at:
- **Backend API**: http://localhost:5000
- **Admin Dashboard**: http://localhost:5000/dashboard
- **Health Check**: http://localhost:5000/health

### Production Mode

For production, use a WSGI server like Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## Testing the System

### 1. Test TOR Connection

```python
import requests
import socks
import socket

socks.set_default_proxy(socks.SOCKS5, "127.0.0.1", 9050)
socket.socket = socks.socksocket

response = requests.get("http://3g2upl4pq6kufc4m.onion")
print(response.status_code)
```

### 2. Test API Endpoints

```bash
# Health check
curl http://localhost:5000/health

# Get statistics
curl http://localhost:5000/api/stats

# Start crawler
curl -X POST http://localhost:5000/api/crawler/start \
  -H "Content-Type: application/json" \
  -d '{"seed_urls": ["http://3g2upl4pq6kufc4m.onion"], "max_urls": 5}'
```

### 3. Access Dashboard

Open browser: http://localhost:5000/dashboard

## Troubleshooting

### TOR Connection Issues

**Problem**: Cannot connect through TOR proxy

**Solutions**:
1. Verify TOR is running: `netstat -an | grep 9050`
2. Check TOR configuration in `.env`
3. Try restarting TOR service
4. Test with a simple request (see above)

### Database Issues

**Problem**: Database not found or tables missing

**Solutions**:
1. Run `python scripts/init_db.py`
2. Check database path in `.env`
3. Ensure write permissions in project directory

### Import Errors

**Problem**: Module not found errors

**Solutions**:
1. Ensure virtual environment is activated
2. Run `pip install -r requirements.txt`
3. Check Python version (3.9+)

### NLTK Data Missing

**Problem**: NLTK lookup errors

**Solutions**:
```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
```

### Vision API Issues

**Problem**: Image analysis not working

**Solutions**:
1. Check API keys in `.env`
2. Verify API quotas/limits
3. System will fallback to basic detection if APIs unavailable

## Common Issues

### Windows-Specific

1. **PowerShell execution policy**: May need to allow script execution
   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```

2. **Path issues**: Use forward slashes or raw strings for paths

### Linux-Specific

1. **Permission errors**: May need `sudo` for TOR installation
2. **Missing libraries**: Install system packages:
   ```bash
   sudo apt-get install python3-dev libxml2-dev libxslt1-dev
   ```

### macOS-Specific

1. **Homebrew**: Ensure Homebrew is installed for TOR
2. **Xcode tools**: May need Xcode Command Line Tools

## Next Steps

1. **Configure API Keys**: Add OpenAI/Google Vision API keys for full image analysis
2. **Customize Seed URLs**: Edit seed URLs in `routes.py` (DEFAULT_SEED_URLS)
3. **Adjust Settings**: Modify crawl depth, delays, timeouts in `.env`
4. **Production Setup**: Configure PostgreSQL, Gunicorn, Nginx for production

## Support

For issues or questions:
1. Check the README.md for general information
2. Review ARCHITECTURE.md for system design
3. Check logs for error messages
4. Verify all prerequisites are installed

---

**⚠️ Important**: This tool is for authorized use only. Ensure compliance with local laws and regulations.
