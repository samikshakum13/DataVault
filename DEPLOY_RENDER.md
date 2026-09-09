# Deploy DataVault on Render (Free)

## Quick Deploy Steps

### 1. Go to Render.com
- Visit https://render.com
- Sign up with GitHub account

### 2. Create New Web Service
- Click "New" → "Web Service"
- Select your DataVault GitHub repo
- Branch: `main`

### 3. Configure
- **Name:** datavault (or any name)
- **Environment:** Python
- **Build Command:** `pip install -r requirements.txt && python -m spacy download en_core_web_sm`
- **Start Command:** `python src/app.py`
- **Free Plan:** Selected automatically

### 4. Deploy
- Click "Create Web Service"
- Wait 5-10 minutes for deployment
- Get your live URL!

## Environment Variables (Auto-set by Render)
- PORT: 10000 (Render's default)
- PYTHON_VERSION: 3.13

## Expected Deployment Time
- First deploy: 5-10 minutes
- Subsequent redeploys: 2-3 minutes

## Live URL Format
- `https://datavault-xxxx.onrender.com`

## Notes
- Free tier sleeps after 15 min inactivity (cold start on next request)
- Perfect for portfolio/demos
- Upgrade anytime to paid plan for always-on

---

That's it! Your app will be live in minutes! 🚀
