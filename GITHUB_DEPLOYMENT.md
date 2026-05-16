# GitHub Deployment Guide

Your project is now ready to push to GitHub! Follow these steps:

## Step 1: Create a GitHub Repository

1. Go to **https://github.com/new**
2. Fill in the repository details:
   - **Repository name:** `stencilguard` (or your preferred name)
   - **Description:** "CSCI465/ECEN433 - Auto-parallelization tool for image and stencil kernels"
   - **Public** (so it's visible to instructors)
   - **Do NOT initialize with README, .gitignore, or license** (we already have these)
3. Click **Create repository**

## Step 2: Connect Local Repo to GitHub

After creating the repository, you'll see instructions. Run these commands:

```powershell
cd "C:\Users\farah\Downloads\farah project\farah project"

# Add GitHub as remote
git remote add origin https://github.com/YOUR_USERNAME/stencilguard.git

# Rename branch to main (if needed)
git branch -M main

# Push code to GitHub
git push -u origin main
```

Replace `YOUR_USERNAME` with your actual GitHub username.

## Step 3: Verify on GitHub

1. Visit `https://github.com/YOUR_USERNAME/stencilguard`
2. You should see all your files:
   - ✅ Source code (`src/stencilguard/`)
   - ✅ C codebases (`codebases/`)
   - ✅ Documentation (`DEPLOYMENT.md`, `UI_UPDATE_SUMMARY.md`)
   - ✅ Deployment config (`Procfile`, `runtime.txt`)

## Step 4: Deploy to Render.com (Live URL)

To make your app live on the internet:

1. Go to **https://render.com**
2. Sign up with GitHub (easier!)
3. Click **New +** → **Web Service**
4. **Connect Repository:**
   - Authorize GitHub access
   - Select `stencilguard` repo
5. **Configure:**
   - **Name:** `stencilguard`
   - **Environment:** Python
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python -m src.stencilguard.app --host 0.0.0.0 --port $PORT`
6. Click **Create Web Service**
7. **Wait ~2-3 minutes for deployment**
8. Get your live URL: `https://stencilguard-xxxx.onrender.com`

## Step 5: Share with Your Instructor

Once deployed, you can provide:
- **GitHub Repository:** `https://github.com/YOUR_USERNAME/stencilguard`
- **Live Demo URL:** `https://stencilguard-xxxx.onrender.com`
- **Project Documentation:** Included in repo

## Current Git Status

```
✅ Repository initialized
✅ Files committed (27 files)
✅ Ready to push to GitHub
```

## Useful Git Commands

```powershell
# Check status
git status

# View commit history
git log --oneline

# Make changes and commit
git add .
git commit -m "Your message"
git push

# Create a new branch (for features)
git checkout -b feature-name
```

## GitHub Repository Structure

Your repo will have:

```
stencilguard/
├── README.md                    # Project overview
├── DEPLOYMENT.md               # Deployment instructions
├── UI_UPDATE_SUMMARY.md        # UI changes documentation
├── requirements.txt            # Python dependencies
├── Procfile                    # Cloud deployment config
├── runtime.txt                 # Python version
├── .gitignore                  # Git ignore rules
├── src/stencilguard/          # Main application
│   ├── app.py                 # Flask server
│   ├── analyzer.py            # Dependence analyzer
│   ├── runner.py              # Compilation/execution
│   ├── scenarios.py           # Test cases
│   ├── templates/
│   │   └── index.html         # Modern UI (Tailwind)
│   └── static/
│       ├── app.js             # Frontend logic
│       └── styles.css         # CSS styles
├── codebases/                 # C code examples
│   ├── mandelbrot.c
│   ├── box_blur.c
│   ├── jacobi_heat.c
│   └── gauss_seidel.c
├── docs/                      # Documentation
├── paper/                     # Project paper
└── scripts/                   # Utility scripts
```

## Next Steps

1. **Create GitHub repo** (Step 1 above)
2. **Push code** (Step 2 above)
3. **Deploy to Render** (Step 4 above)
4. **Test live URL** (share in class!)

---

**Questions?** Check `DEPLOYMENT.md` for alternative hosting options.
