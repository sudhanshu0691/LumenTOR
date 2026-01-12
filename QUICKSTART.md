# LumenTOR Quick Start Guide

## 5-Minute Setup

### Step 1: Install TOR (2 minutes)

**Windows:**
1. Download TOR Browser: https://www.torproject.org/download/
2. Install and launch TOR Browser
3. Keep it running (it provides the SOCKS proxy)

**Linux:**
```bash
sudo apt-get install tor && sudo systemctl start tor
```

**macOS:**
```bash
brew install tor && brew services start tor
```

### Step 2: Setup Python Environment (1 minute)

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/macOS)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Initialize Database (30 seconds)

```bash
python scripts/init_db.py
```

### Step 4: Run Application (30 seconds)

```bash
python app.py
```

### Step 5: Access Dashboard (1 minute)

1. Open browser: http://localhost:5000/dashboard
2. Click "Start Crawler"
3. Wait for URLs to be discovered
4. Click "Analyze" on any URL
5. View results!

## Demo Checklist

✅ TOR is running  
✅ Application started  
✅ Dashboard accessible  
✅ Can start crawler  
✅ URLs being discovered  
✅ Analysis working  
✅ Results displayed  

## Troubleshooting

**TOR not connecting?**
- Check if TOR is running: `netstat -an | grep 9050`
- Restart TOR Browser/service

**Import errors?**
- Activate virtual environment
- Run `pip install -r requirements.txt`

**Database errors?**
- Run `python scripts/init_db.py`

## Next Steps

1. Add API keys to `.env` for full image analysis
2. Customize seed URLs in `routes.py`
3. Explore the dashboard features
4. Review ARCHITECTURE.md for system details

---

**Ready to demo!** 🚀
