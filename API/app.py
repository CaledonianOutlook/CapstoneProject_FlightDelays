"""
Flight Delay Prediction API

FastAPI application for predicting flight delays using XGBoost model.
Predicts whether a flight will be delayed by 15+ minutes based on flight characteristics.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional, List
import joblib
import pandas as pd
import numpy as np
from pathlib import Path
import json
from datetime import datetime

# Initialize FastAPI app
app = FastAPI(
    title="Flight Delay Prediction API",
    description="Predict flight delays (15+ minutes) using machine learning",
    version="1.0.0"
)

# Enable CORS for web interface
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
MODEL_DIR = Path(__file__).parent
API_DIR = Path(__file__).parent
OPTIMAL_THRESHOLD = 0.45

# Load model and preprocessing artifacts
model = joblib.load(MODEL_DIR / "xgboost.pkl")
scaler = joblib.load(MODEL_DIR / "scaler.pkl")
label_encoders = joblib.load(MODEL_DIR / "label_encoders.pkl")

# Load model configuration
with open(API_DIR / "model_config.json", "r") as f:
    model_config = json.load(f)

app.mount("/assets", StaticFiles(directory=API_DIR), name="assets")

# Feature list from config
EXPECTED_FEATURES = model_config["features"]


class FlightInput(BaseModel):
    """Input schema for flight delay prediction"""
    
    YEAR: int = Field(..., ge=2019, le=2030, description="Year of flight")
    MONTH: int = Field(..., ge=1, le=12, description="Month (1-12)")
    DAY_OF_WEEK: int = Field(..., ge=0, le=6, description="Day of week (0=Monday, 6=Sunday)")
    IS_WEEKEND: int = Field(..., ge=0, le=1, description="Weekend indicator (0 or 1)")
    DEP_HOUR: int = Field(..., ge=0, le=23, description="Departure hour (0-23)")
    
    AIRLINE_CODE: str = Field(..., description="Airline code (e.g., 'AA', 'DL', 'UA')")
    ORIGIN: str = Field(..., min_length=3, max_length=3, description="Origin airport code (3 letters)")
    DEST: str = Field(..., min_length=3, max_length=3, description="Destination airport code (3 letters)")
    SEASON: str = Field(..., description="Season (Spring, Summer, Fall, Winter)")
    TIME_OF_DAY: str = Field(..., description="Time of day (Morning, Afternoon, Evening, Night)")
    COVID_ERA: str = Field(..., description="COVID era (Pre-COVID, During-COVID, Post-COVID)")
    
    DISTANCE: float = Field(..., gt=0, description="Flight distance in miles")
    CRS_ELAPSED_TIME: float = Field(..., gt=0, description="Scheduled flight time in minutes")
    
    @field_validator('SEASON')
    @classmethod
    def validate_season(cls, v):
        valid_seasons = ['Spring', 'Summer', 'Fall', 'Winter']
        if v not in valid_seasons:
            raise ValueError(f"Season must be one of {valid_seasons}")
        return v
    
    @field_validator('TIME_OF_DAY')
    @classmethod
    def validate_time_of_day(cls, v):
        valid_times = ['Morning', 'Afternoon', 'Evening', 'Night']
        if v not in valid_times:
            raise ValueError(f"TIME_OF_DAY must be one of {valid_times}")
        return v
    
    @field_validator('COVID_ERA')
    @classmethod
    def validate_covid_era(cls, v):
        valid_eras = ['Pre-COVID', 'During-COVID', 'Post-COVID']
        if v not in valid_eras:
            raise ValueError(f"COVID_ERA must be one of {valid_eras}")
        return v
    
    @field_validator('ORIGIN', 'DEST')
    @classmethod
    def validate_airport_codes(cls, v):
        return v.upper()
    
    @field_validator('AIRLINE_CODE')
    @classmethod
    def validate_airline_code(cls, v):
        return v.upper()

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "YEAR": 2023,
                "MONTH": 7,
                "DAY_OF_WEEK": 4,
                "IS_WEEKEND": 0,
                "DEP_HOUR": 14,
                "AIRLINE_CODE": "AA",
                "ORIGIN": "DFW",
                "DEST": "LAX",
                "SEASON": "Summer",
                "TIME_OF_DAY": "Afternoon",
                "COVID_ERA": "Post-COVID",
                "DISTANCE": 1235.0,
                "CRS_ELAPSED_TIME": 180.0
            }
        }
    )


class PredictionResponse(BaseModel):
    """Response schema for predictions"""
    
    delay_predicted: bool = Field(..., description="Whether delay (15+ min) is predicted")
    delay_probability: float = Field(..., description="Probability of delay (0-1)")
    threshold: float = Field(..., description="Decision threshold used")
    confidence: str = Field(..., description="Confidence level (Low, Medium, High)")
    model_name: str = Field(..., description="Model used for prediction")
    prediction_timestamp: str = Field(..., description="When prediction was made")


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    model_loaded: bool
    model_name: str
    api_version: str


class ModelInfoResponse(BaseModel):
    """Model information response"""
    model_name: str
    features: List[str]
    feature_count: int
    optimal_threshold: float
    performance: dict
    training_date: str
    dataset_info: dict


def preprocess_input(flight_data: FlightInput) -> pd.DataFrame:
    """
    Preprocess input data for model prediction.
    
    Args:
        flight_data: FlightInput object with flight characteristics
        
    Returns:
        Preprocessed DataFrame ready for model prediction
    """
    # Convert to dictionary
    data_dict = flight_data.dict()
    
    # Create DataFrame with correct column order
    df = pd.DataFrame([data_dict], columns=EXPECTED_FEATURES)
    
    # Identify categorical features
    categorical_features = ['AIRLINE_CODE', 'ORIGIN', 'DEST', 'SEASON', 'TIME_OF_DAY', 'COVID_ERA']
    
    # Features that were scaled during training (numeric continuous features only)
    features_to_scale = ['IS_WEEKEND', 'DEP_HOUR', 'DISTANCE', 'CRS_ELAPSED_TIME']
    
    # Encode categorical features IN PLACE
    for col in categorical_features:
        if col in label_encoders:
            encoder = label_encoders[col]
            # Handle unseen categories by using the most common class (0)
            try:
                df[col] = encoder.transform(df[col])
            except ValueError:
                # Unseen category - assign most common class
                df[col] = 0
    
    # Ensure all values are numeric
    df = df.astype(float)
    
    # Scale only the features that were scaled during training
    df_to_scale = df[features_to_scale].values
    scaled_values = scaler.transform(df_to_scale)
    df[features_to_scale] = scaled_values
    
    return df


def get_confidence_level(probability: float, threshold: float) -> str:
    """
    Determine confidence level based on how far probability is from threshold.
    
    Args:
        probability: Predicted probability
        threshold: Decision threshold
        
    Returns:
        Confidence level string
    """
    distance = abs(probability - threshold)
    
    if distance >= 0.3:
        return "High"
    elif distance >= 0.15:
        return "Medium"
    else:
        return "Low"


@app.get("/", include_in_schema=False)
async def root():
    """Serve the web interface at the root URL."""
    return FileResponse(API_DIR / "index.html")


@app.get("/api", tags=["General"])
async def api_root():
    """API metadata endpoint."""
    return {
        "message": "Flight Delay Prediction API",
        "version": "1.0.0",
        "endpoints": {
            "web_interface": "/",
            "predict": "/predict (POST)",
            "health": "/health (GET)",
            "model_info": "/model-info (GET)",
            "docs": "/docs (GET)"
        }
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint to verify API is running"""
    return HealthResponse(
        status="healthy",
        model_loaded=model is not None,
        model_name=model_config["model_name"],
        api_version="1.0.0"
    )


@app.get("/model-info", response_model=ModelInfoResponse, tags=["Model"])
async def get_model_info():
    """Get information about the model"""
    return ModelInfoResponse(
        model_name=model_config["model_name"],
        features=model_config["features"],
        feature_count=len(model_config["features"]),
        optimal_threshold=OPTIMAL_THRESHOLD,
        performance=model_config["performance"],
        training_date=model_config["training_date"],
        dataset_info=model_config["dataset_info"]
    )


@app.post("/predict", response_model=PredictionResponse, tags=["Prediction"])
async def predict_delay(flight: FlightInput):
    """
    Predict flight delay based on flight characteristics.
    
    Returns prediction of whether flight will be delayed by 15+ minutes.
    """
    try:
        # Preprocess input
        X = preprocess_input(flight)
        
        # Get prediction probability - use .values to convert to numpy array and avoid feature name issues
        delay_probability = float(model.predict_proba(X.values)[0, 1])
        
        # Apply optimal threshold
        delay_predicted = delay_probability >= OPTIMAL_THRESHOLD
        
        # Determine confidence
        confidence = get_confidence_level(delay_probability, OPTIMAL_THRESHOLD)
        
        return PredictionResponse(
            delay_predicted=delay_predicted,
            delay_probability=round(delay_probability, 4),
            threshold=OPTIMAL_THRESHOLD,
            confidence=confidence,
            model_name=model_config["model_name"],
            prediction_timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )


@app.post("/predict/batch", tags=["Prediction"])
async def predict_batch(flights: List[FlightInput]):
    """
    Predict delays for multiple flights at once.
    
    Returns list of predictions for each flight.
    """
    if len(flights) > 100:
        raise HTTPException(
            status_code=400,
            detail="Batch size limited to 100 flights"
        )
    
    try:
        predictions = []
        
        for flight in flights:
            # Preprocess input
            X = preprocess_input(flight)
            
            # Get prediction probability - use .values to convert to numpy array
            delay_probability = float(model.predict_proba(X.values)[0, 1])
            
            # Apply optimal threshold
            delay_predicted = delay_probability >= OPTIMAL_THRESHOLD
            
            # Determine confidence
            confidence = get_confidence_level(delay_probability, OPTIMAL_THRESHOLD)
            
            predictions.append({
                "delay_predicted": delay_predicted,
                "delay_probability": round(delay_probability, 4),
                "threshold": OPTIMAL_THRESHOLD,
                "confidence": confidence
            })
        
        return {
            "predictions": predictions,
            "count": len(predictions),
            "model_name": model_config["model_name"],
            "prediction_timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Batch prediction failed: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
