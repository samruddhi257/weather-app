import React, { useState } from "react";
import Select from 'react-select';
import "./search.css";

function Search({ onSearchChange }) {
    const [selectedCity, setSelectedCity] = useState(null);

    const cityOptions = [
        { 
            value: "Mumbai",
            label: "Mumbai",
            lat: 19.1167,
            lon: 72.85
        },
        {
            value: "Nashik",
            label: "Nashik",
            lat: 20,
            lon: 73.7833
        },
        {
            value: "Pune",
            label: "Pune",
            lat: 18.5333,
            lon: 73.85
        },
        {
            value: "Nagpur",
            label: "Nagpur",
            lat: 21.15,
            lon: 79.1167
        }
    ];

    const handleChange = (selectedOption) => {
        setSelectedCity(selectedOption);
        onSearchChange(selectedOption);
    }

    return (
        <div className="search-container">
            <h2>Select City</h2>

            <Select
                options={cityOptions}
                value={selectedCity}
                onChange={handleChange}
                placeholder="Choose a city"
            />
        </div>
    )
}

export default Search;