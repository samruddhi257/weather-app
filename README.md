# Weather Forecasting System

A machine learning based weather forecasting application that predicts daily maximum temperature, minimum temperature, wind speed, and air pressure for four Indian cities. The application combines historical weather data with real-time weather observations to generate 7-day forecasts through an interactive web interface.

## Features

* Predicts maximum temperature, minimum temperature, wind speed, and air pressure
* Generates 7-day weather forecasts
* Supports Mumbai, Pune, Nashik, and Nagpur
* Uses real-time weather data from the Open-Meteo API
* Interactive frontend built with React
* FastAPI backend for model inference

## Dataset

Historical weather data spanning approximately 10 years was obtained using Meteostat. The dataset includes:

* Maximum temperature
* Minimum temperature
* Wind speed
* Air pressure

## Machine Learning

The forecasting models were developed using Random Forest Regression.

Feature engineering includes:

* Cyclical encoding of month and day of the year
* Lag features (1, 2, 3, and 7 days)
* Hyperparameter tuning using GridSearchCV

Separate models were trained for:

* Maximum temperature
* Minimum temperature
* Wind speed
* Air pressure

## Tech Stack

**Frontend**

* React

**Backend**

* FastAPI
* Python

**Machine Learning**

* Scikit-learn
* Pandas
* NumPy

**API**

* Open-Meteo API


## Installation

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm start
```

## Results

The trained models achieve temperature prediction errors as low as **0.9°C MAE**, while providing daily forecasts for four Indian cities.
