# HFPS — Human Fatigue Prediction System

An AI-powered **Human Fatigue Prediction System (HFPS)** that uses machine learning to estimate workplace fatigue/burnout risk from workload, mental fatigue, designation, and work-from-home conditions.

The project combines a **React-based web interface**, a **FastAPI machine-learning backend**, a **Random Forest classifier**, and **SQLite-based prediction history** to provide real-time risk assessment and trend analysis.

## Overview

Workplace fatigue and burnout can develop gradually due to factors such as excessive workload and increasing mental fatigue. HFPS aims to provide an early indication of potential fatigue risk by analyzing key workplace-related factors.

The system:

* Accepts workplace and fatigue-related inputs.
* Uses a trained Random Forest classification model to estimate risk.
* Categorizes the prediction into **LOW**, **MEDIUM**, or **HIGH** risk.
* Identifies the most influential model features.
* Stores predictions in a SQLite database.
* Provides access to recent prediction history.
* Calculates a simple future-risk estimate from recent predictions.
* Provides a React-based interface for interacting with the system.

## Key Features

### Machine Learning Prediction

HFPS uses a **Random Forest Classifier** trained on processed burnout data.

The current model uses four primary features:

| Feature          | Description                                       |
| ---------------- | ------------------------------------------------- |
| `Workload`       | Resource/workload allocation                      |
| `Mental_Fatigue` | Mental fatigue score                              |
| `Designation`    | Employee designation/job level                    |
| `WFH`            | Work-from-home availability (`1` = Yes, `0` = No) |

The model is configured with:

* 200 decision trees
* Maximum tree depth of 6
* Random state of 42
* 80/20 train-test split

The training pipeline saves the trained model as:

```text
backend/models/hfps_model.pkl
```

## Risk Classification

The predicted probability is converted into three risk levels:

|  Probability | Risk Level |
| -----------: | ---------- |
|      `< 30%` | LOW        |
| `30% – <60%` | MEDIUM     |
|      `≥ 60%` | HIGH       |

The prediction endpoint also returns the model's feature-importance ranking to provide an indication of which factors contribute most strongly to the model's prediction.

## System Architecture

```text
                    ┌──────────────────────┐
                    │    React Frontend    │
                    │      hfps-ui         │
                    └──────────┬───────────┘
                               │
                               │ HTTP / REST API
                               ▼
                    ┌──────────────────────┐
                    │    FastAPI Backend   │
                    │      main.py         │
                    └──────────┬───────────┘
                               │
                 ┌─────────────┼─────────────┐
                 │             │             │
                 ▼             ▼             ▼
          ┌────────────┐ ┌──────────┐ ┌─────────────┐
          │ Random     │ │ SQLite   │ │ Risk /      │
          │ Forest     │ │ Database │ │ Forecasting │
          │ Model      │ │          │ │ Logic       │
          └────────────┘ └──────────┘ └─────────────┘
```

## Project Structure

```text
HFPS/
│
├── backend/
│   ├── models/
│   │   └── hfps_model.pkl
│   │
│   ├── hfps.db
│   ├── main.py
│   └── requirements.txt
│
├── data/
│   ├── raw/
│   │   └── burnout.csv
│   │
│   └── processed/
│       └── clean_burnout.csv
│
├── frontend/
│   └── hfps-ui/
│       ├── public/
│       ├── src/
│       ├── package.json
│       └── package-lock.json
│
├── scripts/
│   ├── clean_data.py
│   ├── predict.py
│   └── train_model.py
│
└── chech_data.py
```

## Technology Stack

### Frontend

* React
* JavaScript
* HTML/CSS
* Create React App

The frontend is located in `frontend/hfps-ui`.

### Backend

* Python
* FastAPI
* Uvicorn
* Pydantic
* SQLite

The backend exposes REST endpoints for prediction, history, and forecasting.

### Machine Learning

* Scikit-learn
* Random Forest
* Pandas
* NumPy
* Joblib

These dependencies are listed in the backend requirements file.

## Data Processing

The preprocessing pipeline reads the raw burnout dataset from:

```text
data/raw/burnout.csv
```

Missing records are removed and relevant columns are renamed into easier-to-use feature names.

The `WFH Setup Available` field is converted from:

```text
Yes → 1
No  → 0
```

The processed dataset is saved as:

```text
data/processed/clean_burnout.csv
```

The current risk-labeling logic marks an observation as high risk when:

```text
Mental_Fatigue > 6.5
AND
Workload > 5
```

This produces the `Risk` target used for model training.

## Model Training

The model can be trained using:

```bash
python scripts/train_model.py
```

The training script:

1. Loads the cleaned dataset.
2. Separates features and the `Risk` target.
3. Splits the data into training and testing sets.
4. Trains a Random Forest classifier.
5. Evaluates the model using accuracy and a classification report.
6. Saves the trained model to:

```text
models/hfps_model.pkl
```

The current implementation uses an 80/20 train-test split and a Random Forest with 200 estimators and a maximum depth of 6.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Flybird12/HFPS.git
cd HFPS
```

### 2. Set up the Python environment

It is recommended to create a virtual environment:

```bash
python -m venv venv
```

Activate it on macOS/Linux:

```bash
source venv/bin/activate
```

On Windows:

```bash
venv\Scripts\activate
```

### 3. Install backend dependencies

```bash
cd backend
pip install -r requirements.txt
```

The backend currently requires FastAPI, Uvicorn, Scikit-learn, Pandas, NumPy, and Joblib.

## Running the Backend

From the `backend` directory:

```bash
uvicorn main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

FastAPI's interactive API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

## Running the Frontend

Open another terminal:

```bash
cd frontend/hfps-ui
```

Install the frontend dependencies:

```bash
npm install
```

Start the development server:

```bash
npm start
```

The React application will normally be available at:

```text
http://localhost:3000
```

The frontend is based on Create React App and supports the standard `npm start`, `npm test`, and `npm run build` commands.

## API Endpoints

### `GET /`

Checks whether the HFPS API is running.

Example response:

```json
{
  "message": "HFPS API is running"
}
```

### `POST /predict`

Generates a fatigue/burnout-risk prediction.

Request:

```json
{
  "workload": 7,
  "mental_fatigue": 8.2,
  "designation": 2,
  "wfh": 1
}
```

Response:

```json
{
  "risk_probability": 72.45,
  "risk_level": "HIGH",
  "top_factors": [
    "Mental_Fatigue (...)",
    "Workload (...)",
    "Designation (...)",
    "WFH (...)"
  ]
}
```

The backend stores each prediction in the SQLite database while returning the prediction result and feature-importance information.

### `GET /history`

Returns the most recent stored predictions.

The API currently returns up to the latest 20 prediction records.

### `GET /forecast`

Provides a simple future-risk estimate based on recent prediction probabilities.

At least three previous predictions are required before a forecast can be generated. The current implementation uses a simple trend-based linear projection rather than a dedicated time-series forecasting model.

## Standalone Prediction

The project also includes:

```bash
python scripts/predict.py
```

This loads the trained model and demonstrates a sample prediction using workload, mental fatigue, designation, and WFH status.

## Workflow

```text
Raw Dataset
     │
     ▼
Data Cleaning
     │
     ▼
Feature Selection
     │
     ▼
Risk Label Generation
     │
     ▼
Random Forest Training
     │
     ▼
Trained Model
     │
     ▼
FastAPI Backend
     │
     ▼
React Frontend
     │
     ▼
Risk Prediction
     │
     ├── Risk Probability
     ├── Risk Level
     ├── Top Factors
     └── Prediction History
```

## Example

Given:

```text
Workload       = 7
Mental Fatigue = 8.2
Designation    = 2
WFH            = Yes
```

HFPS processes these inputs through the trained Random Forest model and returns:

```text
Risk Probability → Model-dependent probability
Risk Level       → LOW / MEDIUM / HIGH
Top Factors      → Ranked model features
```

The example values above are also used by the project's standalone prediction script.

## Limitations

HFPS is intended as a machine-learning project and should not be treated as a clinical or professional diagnostic system.

Important limitations include:

* The current risk label is generated using a rule based on workload and mental fatigue.
* The model is trained on the available burnout dataset and may not generalize to every workplace or population.
* Feature importance indicates model-level importance; it should not automatically be interpreted as causal influence.
* The forecasting component uses a simple trend projection rather than a dedicated forecasting algorithm.
* Prediction accuracy depends on the quality and distribution of the training data.

## Future Improvements

Potential improvements include:

* Larger and more diverse datasets.
* More workplace and behavioral features.
* Hyperparameter optimization.
* Cross-validation and additional evaluation metrics.
* SHAP-based explainability.
* Personalized risk thresholds.
* More robust time-series forecasting.
* Authentication and role-based access.
* Cloud database support.
* Docker-based deployment.
* Automated model retraining.
* Model monitoring and drift detection.
* Employee wellness recommendations based on risk factors.

## Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a feature branch:

```bash
git checkout -b feature/your-feature
```

3. Make your changes.
4. Commit your changes:

```bash
git commit -m "Add your feature"
```

5. Push the branch:

```bash
git push origin feature/your-feature
```

6. Open a Pull Request.

## License

This project currently does not specify a license in the repository.

If you intend to distribute HFPS as open-source software, add an appropriate `LICENSE` file to the repository.

## Author

**Flybird12**

GitHub: [Flybird12](https://github.com/Flybird12)

## Repository

[HFPS — Human Fatigue Prediction System](https://github.com/Flybird12/HFPS)

---

**HFPS** — Predict fatigue risk early. Understand the factors. Make better workplace decisions.
