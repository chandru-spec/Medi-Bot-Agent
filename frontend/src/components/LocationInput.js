import React from 'react';

const LocationInput = ({ location, onLocationChange }) => {
  return (
    <div>
      <h3 className="text-lg font-semibold mb-2">Location</h3>
      <input
        type="text"
        value={location}
        onChange={(e) => onLocationChange(e.target.value)}
        className="w-full p-2 border rounded-lg"
        placeholder="e.g., Mumbai, India"
      />
    </div>
  );
};

export default LocationInput;