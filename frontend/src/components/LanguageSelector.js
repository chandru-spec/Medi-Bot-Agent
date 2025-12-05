import React from 'react';

const SUPPORTED_LANGUAGES = {
  'en': 'English',
  'ta': 'Tamil (தமிழ்)',
  'ml': 'Malayalam (മലയാളം)',
  'te': 'Telugu (తెలుగు)',
  'hi': 'Hindi (हिन्दी)'
};

const LanguageSelector = ({ language, onLanguageChange }) => {
  return (
    <div>
      <h3 className="text-lg font-semibold mb-2">Language</h3>
      <select
        value={language}
        onChange={(e) => onLanguageChange(e.target.value)}
        className="w-full p-2 border rounded-lg"
      >
        {Object.entries(SUPPORTED_LANGUAGES).map(([code, name]) => (
          <option key={code} value={code}>{name}</option>
        ))}
      </select>
    </div>
  );
};

export default LanguageSelector;