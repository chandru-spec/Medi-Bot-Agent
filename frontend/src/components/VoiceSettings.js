import React from 'react';

const VoiceSettings = ({ enableVoice, onVoiceToggle }) => {
  return (
    <div>
      <h3 className="text-lg font-semibold mb-2">Voice Settings</h3>
      <label className="flex items-center">
        <input
          type="checkbox"
          checked={enableVoice}
          onChange={(e) => onVoiceToggle(e.target.checked)}
          className="mr-2"
        />
        Enable Voice Output
      </label>
    </div>
  );
};

export default VoiceSettings;