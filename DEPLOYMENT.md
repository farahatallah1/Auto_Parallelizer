# StencilGuard - Deployment Guide

This guide covers deploying StencilGuard to various platforms. Since GitHub Pages only hosts static content, Flask apps require alternative hosting.

## Local Development

```bash
cd "path/to/farah project"
python -m src.stencilguard.app --port 6060
```

Then visit: `http://127.0.0.1:6060`

## Option 1: GitHub Pages + Documentation

Use GitHub Pages for your project documentation and paper, while hosting the live app elsewhere.

### Setup:
1. Create a `gh-pages` branch or use `docs/` folder
2. Add your paper and project info to GitHub Pages
3. Link to live deployment from documentation

```bash
git branch gh-pages
# Push documentation to github pages
```

## Option 2: Deploy to Heroku (Free for Educational Use)

### Prerequisites:
- Heroku account (free tier available for students)
- `Procfile` (included below)

### Setup:

**Create `Procfile`:**
```
web: python -m src.stencilguard.app --host 0.0.0.0 --port $PORT
```

**Create `runtime.txt`:**
```
python-3.13.4
```

**Deploy:**
```bash
# Install Heroku CLI
# Login
heroku login

# Create app
heroku create stencilguard-app

# Deploy
git push heroku main

# View logs
heroku logs --tail
```

## Option 3: Deploy to Render.com

### Setup:

1. Push to GitHub
2. Visit render.com and create account
3. Connect GitHub repository
4. Create new Web Service:
   - Name: `stencilguard`
   - Environment: `Python`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python -m src.stencilguard.app --host 0.0.0.0 --port 10000`

5. Add environment variables if needed
6. Deploy!

**Cost:** Free tier available

## Option 4: Deploy to PythonAnywhere

### Setup:

1. Create account at pythonanywhere.com
2. Upload files via web interface or git
3. Set up a new web app with Flask
4. Configure WSGI file:

```python
# /var/www/username_pythonanywhere_com_wsgi.py
import sys
path = '/home/username/stencilguard'
if path not in sys.path:
    sys.path.append(path)

from src.stencilguard.app import app as application
```

5. Reload web app from dashboard

**Cost:** Free tier available with limitations

## Option 5: GitHub Actions + Static Export

Create a GitHub Action to build and deploy a static version:

**Create `.github/workflows/deploy.yml`:**
```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: 3.13
      - run: pip install -r requirements.txt
      - run: mkdir -p docs/
      - run: |
          # Build static site
          python scripts/build_static.py
      - uses: peaceiris/actions-gh-pages@v3
        with:
          github_token: ${{ secrets.GITHUB_TOKEN }}
          publish_dir: ./docs
```

## Recommended for CSCI465/ECEN433

For a class project, I recommend:

1. **Local development** - Keep running locally for demos
2. **Render.com** - Free deployment for live demos
3. **GitHub Pages** - Host project documentation and paper

### Quick Setup (Render.com):

```bash
# Create Procfile
echo "web: python -m src.stencilguard.app --host 0.0.0.0 --port 10000" > Procfile

# Commit
git add Procfile
git commit -m "Add Render deployment config"
git push origin main

# Visit render.com, connect repo, and deploy
```

## Environment Variables

If needed, create `.env`:
```
FLASK_ENV=production
FLASK_DEBUG=0
```

## Troubleshooting

### Port Issues
- Heroku/Render provide PORT env var
- Ensure app reads from environment: `--port $PORT`

### Module Import Issues
- Verify `src/stencilguard/__init__.py` exists
- Check Python path in startup command

### Static Files
- Ensure Flask serves `/static/` correctly
- In production, use nginx or similar to serve static files

## References

- [Heroku Python Deployment](https://devcenter.heroku.com/articles/getting-started-with-python)
- [Render Deployment](https://render.com/docs/deploy-flask)
- [GitHub Pages](https://pages.github.com/)
- [PythonAnywhere](https://help.pythonanywhere.com/pages/Flask/)
