import React from "react";
import "./current-weather.css";
import { useNavigate } from "react-router-dom";

function CurrentWeather({ data, onForecastClick, loadingPrediction }) {
    const navigate = useNavigate();
    const weekDays = [
        "Sunday",
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday"
    ];

    const dailyForecasts = {};
    data.list.forEach((item) => {
        const date = item.dt_txt.split(" ")[0];
        if (!dailyForecasts[date]) {
            dailyForecasts[date] = {
                day: weekDays[new Date(item.dt_txt).getDay()],
                icon: item.weather[0].icon,
                description: item.weather[0].description,
                max: item.main.temp_max,
                min: item.main.temp_min
            };
        } else {
            dailyForecasts[date].max = Math.max(dailyForecasts[date].max, item.main.temp_max);
            dailyForecasts[date].min = Math.min(dailyForecasts[date].min, item.main.temp_min);
        }
    });

    return (
        <div className="forecast-container">

            <div className="forecast-header">
                <button
                    className="back-button"
                    onClick={() => navigate("/")}
                >
                    Back
                </button>
                <h2>
                    {data.city} Forecast
                </h2>

                <button
                    className="forecast-button"
                    onClick={onForecastClick}
                    disabled={loadingPrediction}
                >
                    {loadingPrediction ? "Loading..." : "Forecast"}
                </button>
            </div>
            <div className="weather-cards">
                {Object.values(dailyForecasts).map((item, index) => (
                    <div className="weather-card" key={index}>
                        <div className="left-section">
                            <img
                                className="weather-icon"
                                src={`https://openweathermap.org/img/wn/${item.icon}@2x.png`}
                                alt="weather icon"
                            />
                            <h3>
                                {item.day}
                            </h3>
                        </div>
                        <div className="right-section">
                            <p className="temperature-section">
                                <span className="max-temp">
                                    {item.max.toFixed(1)}°C
                                </span>

                                <span className="slash">
                                    /
                                </span>

                                <span className="min-temp">
                                    {item.min.toFixed(1)}°C
                                </span>
                            </p>
                            <p className="description">
                                {item.description}
                            </p>
                        </div>


                    </div>


                ))}
            </div>

        </div>
    );

}

export default CurrentWeather;