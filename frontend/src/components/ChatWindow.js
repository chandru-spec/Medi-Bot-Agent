import React from 'react';
import MessageList from './MessageList';
import ChatInput from './ChatInput';

const ChatWindow = ({ messages, onSendMessage, onFileUpload, isLoading, error, isNewChat, settings, onSettingsChange }) => {
  return (
    <div className="flex flex-col h-full bg-white dark:bg-gray-900 overflow-hidden">
      {isNewChat && messages.length === 0 ? (
        <div className="flex-1 flex flex-col items-center justify-center p-8">
          <div className="text-center max-w-lg">
            <div className="text-6xl mb-4">🏥</div>
            <h1 className="text-3xl font-bold text-gray-800 dark:text-white mb-2">
              MediBot
            </h1>
            <p className="text-gray-500 dark:text-gray-400 mb-8">
              Your AI-powered medical assistant. Ask me anything about health!
            </p>
            
            <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">Need a little inspiration?</p>
            
            <div className="grid grid-cols-1 gap-3 text-left">
              <button
                onClick={() => onSendMessage("What are the symptoms of diabetes?")}
                className="flex items-center gap-3 bg-gray-100 dark:bg-gray-800 p-4 rounded-xl hover:bg-gray-200 dark:hover:bg-gray-700 transition-colors text-left"
              >
                <span className="text-xl">💉</span>
                <span className="text-sm text-gray-700 dark:text-gray-300">What are the symptoms of diabetes?</span>
              </button>
              <button
                onClick={() => onSendMessage("How can I improve my sleep quality?")}
                className="flex items-center gap-3 bg-gray-100 dark:bg-gray-800 p-4 rounded-xl hover:bg-gray-200 dark:hover:bg-gray-700 transition-colors text-left"
              >
                <span className="text-xl">😴</span>
                <span className="text-sm text-gray-700 dark:text-gray-300">How can I improve my sleep quality?</span>
              </button>
              <button
                onClick={() => onSendMessage("What should I do for a headache?")}
                className="flex items-center gap-3 bg-gray-100 dark:bg-gray-800 p-4 rounded-xl hover:bg-gray-200 dark:hover:bg-gray-700 transition-colors text-left"
              >
                <span className="text-xl">🤕</span>
                <span className="text-sm text-gray-700 dark:text-gray-300">What should I do for a headache?</span>
              </button>
            </div>

            <p className="text-xs text-gray-400 dark:text-gray-500 mt-8">
              ⚕️ For educational purposes only. Always consult a healthcare professional.
            </p>
          </div>
        </div>
      ) : (
        <MessageList messages={messages} />
      )}

      {error && (
        <div className="px-4 py-2 bg-red-50 dark:bg-red-900/30 border-l-4 border-red-500 text-red-700 dark:text-red-300">
          <p className="text-sm">⚠️ {error}</p>
        </div>
      )}

      {isLoading && (
        <div className="px-4 py-3 flex items-center gap-3">
          <div className="flex gap-1">
            <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
            <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
            <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
          </div>
          <p className="text-sm text-gray-500 dark:text-gray-400">MediBot is thinking...</p>
        </div>
      )}

      <ChatInput 
        onSendMessage={onSendMessage} 
        onFileUpload={onFileUpload}
        settings={settings}
        onSettingsChange={onSettingsChange}
        disabled={isLoading} 
      />
    </div>
  );
};

export default ChatWindow;
