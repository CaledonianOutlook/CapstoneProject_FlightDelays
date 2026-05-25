# Flight Delay Prediction API

FastAPI application for predicting flight delays (15+ minutes) using a trained XGBoost model.

## Quick Start - Web Interface

The easiest way to use the API is through the web interface:

1. **Start the API server:**
   ```bash
   cd API
   python -m uvicorn app:app --reload
   ```

2. **Open the web interface:**
   - Open `index.html` in your browser, or
   - Visit: `file:///C:/Users/caled/repos/DataScience/CapstoneProject2_FlightDelays/API/index.html`
   - **Or try the interactive API docs**: `http://127.0.0.1:8000/docs`

3. **Make predictions:**
   - Fill in flight details (or use example buttons)
   - Click "Predict Delay"
   - See real-time prediction with probability and confidence level

### Web Interface Features
- Responsive design
- Visual probability bar with color gradient
- Confidence levels (Low/Medium/High)
- Real-time predictions
- Mobile-friendly
- Quick example buttons for testing

### About index.html

The `index.html` file is a **standalone web application** that provides a user-friendly interface for the Flight Delay Prediction API. It requires no additional dependencies or frameworks - just open it in a web browser.

**Key Features:**

- **Complete Form Interface**: Input fields for all 13 flight parameters
  - Dropdowns for categorical values (Month, Day of Week, Season, etc.)
  - Numeric inputs with validation for flight details
  - Auto-calculated weekend indicator based on day of week

- **Visual Feedback**:
  - Animated loading spinner while processing predictions
  - Large, clear prediction result (✅ On Time / ⚠️ Delay)
  - **Probability Bar**: Visual representation of delay probability with color gradient
    - Green (low risk) → Yellow (medium) → Red (high risk)
  - Confidence level badges (Low/Medium/High) with color coding

- **Quick Testing**:
  - **"High Risk Example"** button: Pre-fills form with a busy route (ORD→LAX, Summer evening)
  - **"Low Risk Example"** button: Pre-fills form with a low-risk flight (ATL→MSP, Winter morning)
  - Instant one-click testing of different scenarios

- **Detailed Results**:
  - Model name and version
  - Decision threshold used (0.45)
  - Timestamp of prediction
  - Delay probability percentage

- **Error Handling**:
  - Clear error messages if API is unavailable
  - Connection status feedback
  - Instructions for troubleshooting

**Technical Details:**
- HTML/CSS/JavaScript
- Uses Fetch API for HTTP requests
- CORS-enabled for local development
- Responsive CSS Grid layout

## Three Ways to Use the API

Choose the interface that best fits your needs:

| Interface | Best For | URL/Path | Requires Coding |
|-----------|----------|----------|-----------------|
| **index.html** | End users, demos, quick predictions | `file:///path/to/index.html` | ❌ No |
| **Swagger UI** | Developers testing API, API exploration | `http://127.0.0.1:8000/docs` | ❌ No |
| **Direct API Calls** | Integration, automation, batch processing | `http://127.0.0.1:8000/predict` | ✅ Yes |

**When to use each:**
- **index.html**: Perfect for presentations, demos, or non-technical users who need a friendly interface
- **Swagger UI** (`/docs`): Best for developers who want to test endpoints, understand request/response formats, or explore the API
- **Direct API calls**: Required for integrating predictions into other applications, scripts, or automated systems

## Overview

This API provides real-time flight delay predictions based on flight characteristics such as airline, route, departure time, and seasonal factors. The model achieves 74% recall with an optimized decision threshold of 0.45.

## Features

- **Single Prediction**: Predict delay for individual flights
- **Batch Prediction**: Process up to 100 flights at once
- **Model Information**: Get model metadata and performance metrics
- **Health Check**: Verify API status
- **Input Validation**: Automatic validation of all input parameters
- **Interactive Documentation**: Auto-generated Swagger UI

## Installation

### Prerequisites

- Python 3.8+
- pip

### Setup

1. Navigate to the API directory:
```bash
cd API
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the API

The main application file is **`app.py`** (FastAPI application). There are multiple ways to start the server:

### Option 1: Quick Start (Recommended for Development)

```bash
cd API
python -m uvicorn app:app --reload
```

**What this does:**
- `python -m uvicorn` - Runs uvicorn as a Python module
- `app:app` - Loads the `app` object from `app.py` file
- `--reload` - Auto-reloads server when code changes (development only)

The API will be available at: `http://127.0.0.1:8000`

### Option 2: Direct uvicorn Command

If uvicorn is in your PATH:
```bash
cd API
uvicorn app:app --reload
```

### Option 3: Run Python Script Directly

```bash
cd API
python app.py
```

**Note**: `app.py` includes a main block that starts uvicorn when run directly.

### Option 4: Custom Port and Host

```bash
cd API
python -m uvicorn app:app --host 127.0.0.1 --port 8000 --reload
```

**Available Parameters:**
- `--host` - Bind to specific IP (127.0.0.1 for localhost, 0.0.0.0 for all interfaces)
- `--port` - Port number (default: 8000)
- `--reload` - Enable auto-reload for development
- `--workers` - Number of worker processes (production)
- `--log-level` - Set logging level (debug, info, warning, error)

### Development Mode (Recommended)

Start with auto-reload for development:
```bash
python -m uvicorn app:app --reload
```

**Access points:**
- API: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- Health Check: `http://127.0.0.1:8000/health`

### Production Mode

For production deployment (no auto-reload, multiple workers):
```bash
python -m uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
```

**Production recommendations:**
- Remove `--reload` flag
- Use `--workers 4` (or more based on CPU cores)
- Set `--host 0.0.0.0` to accept external connections
- Consider using a process manager (systemd, supervisor, PM2)
- Use a reverse proxy (nginx, Apache) in front of uvicorn

### Verifying the Server is Running

Once started, verify the server is running:

1. **Check the terminal** - You should see:
   ```
   INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
   INFO:     Started reloader process
   INFO:     Started server process
   INFO:     Waiting for application startup.
   INFO:     Application startup complete.
   ```

2. **Test the health endpoint**:
   ```bash
   curl http://127.0.0.1:8000/health
   ```

3. **Open Swagger UI**: Visit `http://127.0.0.1:8000/docs` in your browser

### Troubleshooting

**Port already in use:**
```bash
# Use a different port
python -m uvicorn app:app --reload --port 8001
```

**Module not found errors:**
```bash
# Ensure you're in the API directory
cd API
# Verify dependencies are installed
pip install -r requirements.txt
```

**Models not found:**
```bash
# Ensure model files exist in the API directory:
# - xgboost.pkl
# - scaler.pkl
# - label_encoders.pkl
# - model_config.json
```

## API Endpoints

### Root
- **GET** `/`
- Welcome message with available endpoints

### Health Check
- **GET** `/health`
- Returns API health status and model info

### Model Information
- **GET** `/model-info`
- Returns model metadata, features, and performance metrics

### Single Prediction
- **POST** `/predict`
- Predict delay for a single flight

**Request Body:**
```json
{
  "YEAR": 2023,
  "MONTH": 7,
  "DAY_OF_WEEK": 4,
  "IS_WEEKEND": 0,
  "DEP_HOUR": 17,
  "AIRLINE_CODE": "AA",
  "ORIGIN": "ORD",
  "DEST": "LAX",
  "SEASON": "Summer",
  "TIME_OF_DAY": "Evening",
  "COVID_ERA": "Post-COVID",
  "DISTANCE": 1745.0,
  "CRS_ELAPSED_TIME": 240.0
}
```

**Response:**
```json
{
  "delay_predicted": true,
  "delay_probability": 0.6234,
  "threshold": 0.45,
  "confidence": "High",
  "model_name": "XGBoost",
  "prediction_timestamp": "2026-04-21T15:30:45.123456"
}
```

### Batch Prediction
- **POST** `/predict/batch`
- Predict delays for multiple flights (max 100)

**Request Body:**
```json
[
  {
    "YEAR": 2023,
    "MONTH": 7,
    ...
  },
  {
    "YEAR": 2023,
    "MONTH": 8,
    ...
  }
]
```

## Interactive API Documentation

FastAPI automatically generates interactive API documentation. Once the server is running, you can explore and test all endpoints directly in your browser:

### Swagger UI (Recommended for Testing)
**URL**: `http://127.0.0.1:8000/docs`

The Swagger UI provides an interactive interface where you can:
- Browse all available endpoints with detailed descriptions
- **Test API calls directly** from the browser (click "Try it out")
- See request/response schemas with examples
- Validate your requests before sending
- View all response codes and error messages
- Download the OpenAPI specification

**How to test an endpoint:**
1. Visit `http://127.0.0.1:8000/docs`
2. Click on any endpoint (e.g., `/predict`)
3. Click the **"Try it out"** button
4. Fill in the request body with your flight data
5. Click **"Execute"** to see the live response

### ReDoc (Better for Reading)
**URL**: `http://127.0.0.1:8000/redoc`

ReDoc provides a clean, readable documentation format:
- Three-panel layout for easy navigation
- Search functionality
- Mobile-friendly design
- Better for understanding the full API structure

Both documentation interfaces are automatically updated when you modify the API code.

## Input Parameters

### Required Fields

| Parameter | Type | Range/Values | Description |
|-----------|------|-------------|-------------|
| YEAR | int | 2019-2030 | Year of flight |
| MONTH | int | 1-12 | Month of year |
| DAY_OF_WEEK | int | 0-6 | Day of week (0=Monday) |
| IS_WEEKEND | int | 0-1 | Weekend indicator |
| DEP_HOUR | int | 0-23 | Departure hour |
| AIRLINE_CODE | str | - | Airline code (e.g., 'AA', 'DL') |
| ORIGIN | str | 3 chars | Origin airport code |
| DEST | str | 3 chars | Destination airport code |
| SEASON | str | Spring, Summer, Fall, Winter | Season |
| TIME_OF_DAY | str | Morning, Afternoon, Evening, Night | Time category |
| COVID_ERA | str | Pre-COVID, During-COVID, Post-COVID | COVID period |
| DISTANCE | float | >0 | Flight distance (miles) |
| CRS_ELAPSED_TIME | float | >0 | Scheduled flight time (minutes) |

### Categorical Value Options

**SEASON:**
- Spring
- Summer
- Fall
- Winter

**TIME_OF_DAY:**
- Morning (5-11)
- Afternoon (12-16)
- Evening (17-20)
- Night (21-4)

**COVID_ERA:**
- Pre-COVID (before 2020)
- During-COVID (2020-2021)
- Post-COVID (2022+)

## Testing

Run the test suite to verify all endpoints:

```bash
# Start the API server first
uvicorn app:app --reload

# In another terminal, run tests
python test_api.py
```

The test suite covers:
- Health check
- Model info retrieval
- Single predictions (high-risk and low-risk flights)
- Batch predictions
- Input validation

## Example Usage

### Using Python requests

```python
import requests

# Single prediction
flight = {
    "YEAR": 2023,
    "MONTH": 7,
    "DAY_OF_WEEK": 4,
    "IS_WEEKEND": 0,
    "DEP_HOUR": 17,
    "AIRLINE_CODE": "AA",
    "ORIGIN": "ORD",
    "DEST": "LAX",
    "SEASON": "Summer",
    "TIME_OF_DAY": "Evening",
    "COVID_ERA": "Post-COVID",
    "DISTANCE": 1745.0,
    "CRS_ELAPSED_TIME": 240.0
}

response = requests.post("http://localhost:8000/predict", json=flight)
result = response.json()

print(f"Delay predicted: {result['delay_predicted']}")
print(f"Probability: {result['delay_probability']:.2%}")
print(f"Confidence: {result['confidence']}")
```

### Using curl

```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "YEAR": 2023,
    "MONTH": 7,
    "DAY_OF_WEEK": 4,
    "IS_WEEKEND": 0,
    "DEP_HOUR": 17,
    "AIRLINE_CODE": "AA",
    "ORIGIN": "ORD",
    "DEST": "LAX",
    "SEASON": "Summer",
    "TIME_OF_DAY": "Evening",
    "COVID_ERA": "Post-COVID",
    "DISTANCE": 1745.0,
    "CRS_ELAPSED_TIME": 240.0
  }'
```

## Model Performance

- **Model**: XGBoost Classifier
- **Optimal Threshold**: 0.45
- **Test Set Performance**:
  - Recall: 74.5% (optimized for this metric)
  - F1 Score: 0.388
  - ROC-AUC: 0.687
  - Precision: 25.5%

The model is optimized for high recall (capturing delays) at the cost of precision, suitable for applications where false positives are acceptable but missing delays is costly.

## Error Handling

The API includes comprehensive error handling:

- **400**: Invalid request (e.g., batch size > 100)
- **422**: Validation error (invalid input values)
- **500**: Server error (prediction failure)

All error responses include descriptive messages.

## Deployment Notes

### Production Considerations

1. **Scaling**: Use multiple workers (`--workers N`) for handling concurrent requests
2. **HTTPS**: Deploy behind a reverse proxy (nginx/Traefik) with SSL
3. **Monitoring**: Add logging and monitoring (Prometheus, Grafana)
4. **Rate Limiting**: Implement rate limiting to prevent abuse
5. **Authentication**: Add API key authentication if needed

### Docker Deployment (Optional)

Create a `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t flight-delay-api .
docker run -p 8000:8000 flight-delay-api
```

## Project Structure

```
API/
├── app.py              # Main FastAPI application
├── requirements.txt    # Python dependencies
├── test_api.py        # Test suite
├── README.md          # This file
├── model_config.json  # Model metadata
└── xgboost.pkl       # Trained model
```

## Support

For questions or issues, contact the project team or refer to the main project documentation.

## License

Part of the Flight Delay Prediction Capstone Project (2026)
