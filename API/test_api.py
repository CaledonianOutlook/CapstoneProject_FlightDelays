"""
Test script for Flight Delay Prediction API

Run this script after starting the API server to test endpoints.
"""

import requests
import json
from typing import Dict, Any

# API base URL (adjust if running on different host/port)
BASE_URL = "http://localhost:8000"


def test_health_check():
    """Test the health check endpoint"""
    print("\n" + "="*80)
    print("Testing Health Check Endpoint")
    print("="*80)
    
    response = requests.get(f"{BASE_URL}/health")
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    print("Health check passed")


def test_model_info():
    """Test the model info endpoint"""
    print("\n" + "="*80)
    print("Testing Model Info Endpoint")
    print("="*80)
    
    response = requests.get(f"{BASE_URL}/model-info")
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    assert response.status_code == 200
    assert "model_name" in response.json()
    print("Model info retrieved successfully")


def test_single_prediction():
    """Test single flight prediction"""
    print("\n" + "="*80)
    print("Testing Single Prediction Endpoint")
    print("="*80)
    
    # Test case 1: High-risk flight (busy route, peak time, summer)
    flight_data_high_risk = {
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
    
    print("\nTest Case 1: High-risk flight (ORD→LAX, Summer evening)")
    print(f"Input: {json.dumps(flight_data_high_risk, indent=2)}")
    
    response = requests.post(
        f"{BASE_URL}/predict",
        json=flight_data_high_risk
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    assert response.status_code == 200
    result = response.json()
    print(f"\nPrediction: {'DELAY' if result['delay_predicted'] else 'ON TIME'}")
    print(f"Probability: {result['delay_probability']:.2%}")
    print(f"Confidence: {result['confidence']}")
    
    # Test case 2: Low-risk flight (early morning, winter, less busy route)
    flight_data_low_risk = {
        "YEAR": 2023,
        "MONTH": 1,
        "DAY_OF_WEEK": 1,
        "IS_WEEKEND": 0,
        "DEP_HOUR": 6,
        "AIRLINE_CODE": "DL",
        "ORIGIN": "ATL",
        "DEST": "MSP",
        "SEASON": "Winter",
        "TIME_OF_DAY": "Morning",
        "COVID_ERA": "Post-COVID",
        "DISTANCE": 906.0,
        "CRS_ELAPSED_TIME": 135.0
    }
    
    print("\n" + "-"*80)
    print("\nTest Case 2: Low-risk flight (ATL→MSP, Winter morning)")
    print(f"Input: {json.dumps(flight_data_low_risk, indent=2)}")
    
    response = requests.post(
        f"{BASE_URL}/predict",
        json=flight_data_low_risk
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    assert response.status_code == 200
    result = response.json()
    print(f"\nPrediction: {'DELAY' if result['delay_predicted'] else 'ON TIME'}")
    print(f"Probability: {result['delay_probability']:.2%}")
    print(f"Confidence: {result['confidence']}")
    
    print("\nSingle predictions passed")


def test_batch_prediction():
    """Test batch prediction endpoint"""
    print("\n" + "="*80)
    print("Testing Batch Prediction Endpoint")
    print("="*80)
    
    flights = [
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
        },
        {
            "YEAR": 2023,
            "MONTH": 1,
            "DAY_OF_WEEK": 1,
            "IS_WEEKEND": 0,
            "DEP_HOUR": 6,
            "AIRLINE_CODE": "DL",
            "ORIGIN": "ATL",
            "DEST": "MSP",
            "SEASON": "Winter",
            "TIME_OF_DAY": "Morning",
            "COVID_ERA": "Post-COVID",
            "DISTANCE": 906.0,
            "CRS_ELAPSED_TIME": 135.0
        }
    ]
    
    print(f"\nPredicting {len(flights)} flights...")
    
    response = requests.post(
        f"{BASE_URL}/predict/batch",
        json=flights
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    assert response.status_code == 200
    result = response.json()
    print(f"\nBatch prediction completed: {result['count']} predictions")
    
    for i, pred in enumerate(result['predictions'], 1):
        print(f"\nFlight {i}:")
        print(f"  Prediction: {'DELAY' if pred['delay_predicted'] else 'ON TIME'}")
        print(f"  Probability: {pred['delay_probability']:.2%}")
        print(f"  Confidence: {pred['confidence']}")
    
    print("\nBatch predictions passed")


def test_invalid_input():
    """Test API validation with invalid input"""
    print("\n" + "="*80)
    print("Testing Input Validation")
    print("="*80)
    
    # Invalid month
    invalid_data = {
        "YEAR": 2023,
        "MONTH": 13,  # Invalid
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
    
    print("\nTest Case: Invalid month (13)")
    response = requests.post(
        f"{BASE_URL}/predict",
        json=invalid_data
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    assert response.status_code == 422  # Validation error
    print("Validation correctly rejected invalid input")


def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("FLIGHT DELAY PREDICTION API - TEST SUITE")
    print("="*80)
    print(f"Testing API at: {BASE_URL}")
    
    try:
        test_health_check()
        test_model_info()
        test_single_prediction()
        test_batch_prediction()
        test_invalid_input()
        
        print("\n" + "="*80)
        print("ALL TESTS PASSED")
        print("="*80 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\nERROR: Could not connect to API")
        print("Make sure the API server is running:")
        print("  cd API")
        print("  uvicorn app:app --reload")
        
    except AssertionError as e:
        print(f"\nTEST FAILED: {e}")
        
    except Exception as e:
        print(f"\nUNEXPECTED ERROR: {e}")


if __name__ == "__main__":
    main()
