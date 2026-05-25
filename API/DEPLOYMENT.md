# Flight Delay Prediction API - Deployment Guide

Complete guide for deploying the Flight Delay Prediction API to Render.com cloud platform.

## Overview

- **Platform**: Render.com (Free Tier)
- **Runtime**: Python 3.12
- **Framework**: FastAPI + Uvicorn
- **Model**: XGBoost V1 (13 features, F1=0.388)
- **Auto-deploy**: Via GitHub integration

---

## Prerequisites

1. **GitHub Account** - Already set up (you have an active repo at `DataScience`)

2. **Render Account**
   - Sign up at https://render.com (free)
   - Connect your GitHub account during signup

---

## Step 1: Push API Files to GitHub

Your repository is already on GitHub. Just make sure the API files (including model `.pkl` files) are committed and pushed:

```powershell
cd C:\Users\caled\repos\DataScience

# Confirm model files are present
Get-ChildItem CapstoneProject2_FlightDelays\API\*.pkl

# Stage all API files (including pkl files if not already tracked)
git add CapstoneProject2_FlightDelays/API/
git add render.yaml
git commit -m "Add Flight Delay Prediction API for Render deployment"
git push origin main
```

> Note: If `.pkl` files are excluded by `.gitignore`, check with `git status` and force-add if needed:
> ```powershell
> git add -f CapstoneProject2_FlightDelays/API/*.pkl
> ```
>
> `render.yaml` is located at the **repository root** (`DataScience/render.yaml`) so Render auto-detects it — no Root Directory config needed on the dashboard.

---

## Step 2: Deploy to Render

### Create Web Service

1. **Log in to Render**: https://dashboard.render.com
2. Click **"New +"** → **"Web Service"**
3. **Connect Repository**:
   - Click "Connect account" if not connected
   - Select your GitHub repository
   - Click "Connect"

### Configure Service

**Basic Settings:**
- **Name**: `flight-delay-predictor` (or your choice)
- **Region**: Oregon (US West) - closest to you, or choose preferred
- **Branch**: `main`
- **Root Directory**: Leave blank (Render will use render.yaml)
- **Runtime**: Python 3

**Build Settings** (Auto-detected from render.yaml):
- **Root Directory**: `CapstoneProject2_FlightDelays/API` (configured in `render.yaml`)
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `uvicorn app:app --host 0.0.0.0 --port $PORT`

**Plan:**
- Select **"Free"** (750 hours/month, auto-sleep after 15min)

**Environment Variables** (Optional):
- Render auto-sets `PORT` - no manual config needed
- `PYTHON_VERSION`: 3.12.11 (set in render.yaml)

### Deploy

1. Click **"Create Web Service"**
2. Render will:
   - Clone your repository
   - Install dependencies (`pip install -r requirements.txt`)
   - Start the API (`uvicorn app:app`)
   - Assign a URL: `https://flight-delay-predictor-XXXX.onrender.com`

**Deployment takes 2-5 minutes** - watch the logs in real-time.

---

## Step 3: Verify Deployment

### Check Health Endpoint

Once deployed, visit (replace with your URL):
```
https://your-app-name.onrender.com/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_name": "xgboost.pkl",
  "api_version": "1.0.0"
}
```

### Test Web Interface

Visit the root URL in your browser:
```
https://your-app-name.onrender.com/
```

You should see the flight delay prediction form.

### Check API Metadata Endpoint

Visit:
```
https://your-app-name.onrender.com/api
```

Expected response is JSON with API version and endpoint paths.

### Test Prediction

Fill out the form and click "Predict Delay" - should return a probability and prediction.

### API Documentation

Interactive API docs:
```
https://your-app-name.onrender.com/docs
```

---

## Step 4: Update Code & Redeploy

Render auto-deploys when you push to GitHub:

```powershell
# Make code changes
git add .
git commit -m "Update API feature"
git push origin main

# Render automatically detects push and redeploys
```

Watch deployment status on Render dashboard.

---

## Free Tier Limitations

### Auto-Sleep
- **Behavior**: Service sleeps after 15 minutes of inactivity
- **Cold Start**: First request after sleep takes 30-60 seconds
- **Solution for Demos**: Warm up 5 minutes before presenting by visiting the URL

### Hours Limit
- **750 hours/month** = ~31 days continuous uptime
- Plenty for development and demos
- Resets monthly

### Memory
- **512MB RAM** - sufficient for XGBoost V1 model
- Models are ~500KB total

---

## Troubleshooting

### Build Fails: "ModuleNotFoundError"

**Cause**: Missing dependency in requirements.txt

**Solution**:
1. Check API/requirements.txt contains all packages:
   ```
   fastapi==0.109.0
   uvicorn==0.27.0
   pydantic==2.5.3
   scikit-learn==1.4.0
   xgboost==2.0.3
   pandas==2.2.0
   numpy==1.26.3
   joblib==1.3.2
   python-multipart==0.0.6
   ```
2. Commit and push changes

### Build Fails: "FileNotFoundError: xgboost.pkl"

**Cause**: Model files not in repository

**Solution**:
1. Verify files exist locally:
   ```powershell
   Get-ChildItem C:\Users\caled\repos\DataScience\CapstoneProject2_FlightDelays\API\*.pkl
   ```
2. Should show: xgboost.pkl, scaler.pkl, label_encoders.pkl
3. Ensure files are not in .gitignore
4. Add and push:
   ```powershell
   git add API/*.pkl
   git commit -m "Add model files for deployment"
   git push origin main
   ```

### Service Won't Start: "Address already in use"

**Cause**: Port conflict (usually only local)

**Render handles ports automatically** - this shouldn't occur in cloud deployment.

### API Returns 500 Error

**Check Logs**:
1. Go to Render Dashboard
2. Click your service
3. Click "Logs" tab
4. Look for Python errors

**Common Issues**:
- Model file paths incorrect (should be in API/ folder)
- Missing model_config.json
- Dependency version mismatch

### Cold Start Takes Too Long

**Workarounds**:
1. **Keep-Alive Service**: Use UptimeRobot (free) to ping every 5-10 minutes
2. **Upgrade to Paid**: $7/month = no sleep, faster cold starts
3. **Pre-warm**: Visit URL 5 min before demos/presentations

---

## Production Enhancements (Future)

### Custom Domain
1. Go to service Settings → Custom Domain
2. Add your domain (e.g., flightdelay.yourdomain.com)
3. Update DNS records (Render provides instructions)

### Upgrade to V2 Model (73% Recall)
Requires database for historical aggregate features:
1. Add PostgreSQL database on Render ($7/month for 256MB)
2. Update API to query historical delay rates
3. Retrain with 25 features instead of 13

### HTTPS Certificate
- **Automatic**: Render provides free SSL/TLS certificates
- No configuration needed

### Monitoring
- **Logs**: Built-in log viewer on Render dashboard
- **Metrics**: Render provides basic CPU/memory metrics
- **External**: Add Sentry for error tracking (optional)

---

## API Endpoints

### GET /
- **Purpose**: Serves the web prediction interface
- **Response**: HTML page with the flight delay form

### GET /api
- **Purpose**: API metadata and endpoint list
- **Response**: JSON with API version and available endpoints

### GET /health
- **Purpose**: Health check for monitoring
- **Response**: Status, model loaded, API version

### GET /model-info
- **Purpose**: Model metadata and performance metrics
- **Response**: Features, threshold, performance stats

### POST /predict
- **Purpose**: Single flight delay prediction
- **Input**: Flight characteristics (13 fields)
- **Response**: Prediction, probability, confidence level

### POST /predict/batch
- **Purpose**: Batch predictions (up to 100 flights)
- **Input**: Array of flight objects
- **Response**: Array of predictions

### GET /docs
- **Purpose**: Interactive API documentation (Swagger UI)
- **Response**: HTML interface for testing endpoints

---

## Cost Summary

### Free Tier (Current)
- **Cost**: $0/month
- **Hours**: 750/month
- **Auto-sleep**: After 15 min
- **RAM**: 512MB
- **Perfect for**: Demos, development, capstone presentation

### Paid Tier (Optional Upgrade)
- **Cost**: $7/month
- **Hours**: Unlimited
- **No sleep**: Always on
- **RAM**: 512MB (or upgrade to 2GB for $25/month)
- **Good for**: Production, portfolio projects

---

## Next Steps

1. Push API files to GitHub (Step 1)
2. Connect Render to your GitHub repo (Step 2)
3. Verify all endpoints work (Step 3)
4. Save your Render URL for the capstone presentation
5. Warm up the API 5 minutes before presenting (free tier auto-sleeps)

---

## Questions?

- **Render Docs**: https://render.com/docs
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **API Code**: See `API/app.py` for implementation details
- **Model Details**: See `Capstone_Flight_Delays.ipynb` for training process

---

**Last Updated**: April 26, 2026
**API Version**: 1.0.0
**Model Version**: XGBoost V1 (13 features)
