import React from 'react';
import FileUploader from './FileUploader';
import LanguageSelector from './LanguageSelector';
import VoiceSettings from './VoiceSettings';
import LocationInput from './LocationInput';

const RightSidebar = ({ settings, onSettingsChange, onFileUpload, currentChatId }) => {
  return (
    <div className="flex flex-col h-full bg-gray-100 dark:bg-gray-800 border-l border-gray-200 dark:border-gray-700 overflow-hidden">
      <div className="flex-1 overflow-y-auto p-4 space-y-6">
        <div>
          <h2 className="text-lg font-semibold text-gray-800 dark:text-white mb-4">📎 File Upload</h2>
          <FileUploader onFileUpload={onFileUpload} disabled={!currentChatId} />
        </div>

        <div>
          <h2 className="text-lg font-semibold text-gray-800 dark:text-white mb-4">🌐 Language</h2>
          <LanguageSelector
            language={settings.language}
            onLanguageChange={(lang) => onSettingsChange({ ...settings, language: lang })}
          />
        </div>

        <div>
          <h2 className="text-lg font-semibold text-gray-800 dark:text-white mb-4">🔊 Voice Settings</h2>
          <VoiceSettings
            enableVoice={settings.enableVoice}
            onVoiceToggle={(isEnabled) => onSettingsChange({ ...settings, enableVoice: isEnabled })}
          />
        </div>

        <div>
          <h2 className="text-lg font-semibold text-gray-800 dark:text-white mb-4">📍 Location</h2>
          <LocationInput
            location={settings.location}
            onLocationChange={(loc) => onSettingsChange({ ...settings, location: loc })}
          />
        </div>
      </div>
    </div>
  );
};

export default RightSidebar;
