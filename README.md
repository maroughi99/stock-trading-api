# Stock Trading API - Backend

Deploy this to Render.com

## Quick Deploy Steps:

1. Create GitHub repository named `stock-trading-api`
2. Upload ALL files from this folder to GitHub
3. Go to render.com and sign up with GitHub
4. Click "New +" → "Web Service"  
5. Connect your `stock-trading-api` repository
6. Settings:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
   - Free instance type
7. Deploy and copy your API URL

## Files in this folder:

- `app.py` - Flask API server
- `technical_analysis.py` - Technical indicators calculator
- `signal_generator.py` - Buy/sell signal generator
- `requirements.txt` - Python dependencies
- `Procfile` - Deployment config for Heroku-compatible platforms
- `render.yaml` - Render.com specific config
- `.gitignore` - Files to ignore in git

## Test your API:

Once deployed, visit:
- Health check: `https://your-api-url.onrender.com/health`
- Stock data: `https://your-api-url.onrender.com/api/stock/AAPL`
