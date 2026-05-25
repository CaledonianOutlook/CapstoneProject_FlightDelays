```mermaid
flowchart LR
    A["<u>Input Features</u><br/>- Flight details<br/>- Time features<br/>- Route features"]
    B["<u>Prediction API</u><br/>- FastAPI app<br/>- Input checks<br/>- Threshold 0.45"]
    C["<u>Web Interface</u><br/>- HTML/JS form<br/>- Shows risk %<br/>- Shows decision"]
    D["<u>ML Artifacts</u><br/>- xgboost.pkl<br/>- scaler.pkl<br/>- encoders.pkl"]

    A --> B
    C --> B
    A --> D
```