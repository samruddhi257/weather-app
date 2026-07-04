import './App.css';
import React, { useState } from 'react';
import Search from './components/search/search';
import CurrentWeather from './components/current-weather/current-weather';
import Forecast from './components/forecast/forecast';
import { Routes, Route, useNavigate, Navigate } from "react-router-dom";
import Navbar from './components/navbar/navbar';

function App() {

  // const [selectedCity, setSelectedCity] = useState(null);
  const [forecastData, setForecastData] = useState(null);
  const [predictionData, setPredictionData] = useState(null);
  // const [showPredictionPage, setShowPredictionPage] = useState(false);
  const [loadingPrediction, setLoadingPrediction] = useState(false);
  const navigate = useNavigate();

  // for getting current-forecast
  const handleSearchChange = (cityData) => {
    // setSelectedCity(cityData);

    fetch(
      `https://api.openweathermap.org/data/2.5/forecast?lat=${cityData.lat}&lon=${cityData.lon}&appid=4283026c76c7fca373268a7ae63a53b7&units=metric`
    )
      .then((response) => response.json())
      .then((result) => {
        console.log(result);
        setForecastData({
          ...result,
          city: cityData.label
        });
        navigate("/weather");
      });
  }

  // for getting prediction-forecast
  const handleForecastClick = () => {
    setLoadingPrediction(true);
    fetch(`http://127.0.0.1:8000/ml-prediction/${forecastData.city.toLowerCase()}`)
      .then((response) => response.json())
      .then((data) => {

        setPredictionData({
          city: forecastData.city,
          predictions: data.predictions
        });
        setLoadingPrediction(false);
        // setShowPredictionPage(true);
        navigate("/forecast");

      });
  }

  return (
    <div className="App">
      <Navbar />
      <Routes>
        <Route
          path="/"
          element={
            <Search onSearchChange={handleSearchChange} />
          }
        />
        <Route
          path="/weather"
          element={
            forecastData ? (
              <CurrentWeather
                data={forecastData}
                onForecastClick={handleForecastClick}
                loadingPrediction={loadingPrediction}
              />
            ) : (
              <Navigate to="/" />
            )
          }
        />

        <Route
          path="/forecast"
          element={
            predictionData ? (
              <Forecast
                data={predictionData}
              />
            ) : (
              <Navigate to="/" />
            )
          }
        />

      </Routes>
    </div>
  );
}

export default App;
