import React, { useState, useRef } from 'react';

const MessageList = ({ messages }) => {
  const [playingAudio, setPlayingAudio] = useState(null);
  const utteranceRef = useRef(null);

  const stopVoice = () => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    setPlayingAudio(null);
  };

  const handleVoiceOutput = async (content, messageId) => {
    if (!content) return;
    
    if (playingAudio === messageId) {
      stopVoice();
      return;
    }

    stopVoice();

    try {
      if ('speechSynthesis' in window) {
        const cleanContent = (content || '')
          .replace(/\*\*/g, '')
          .replace(/\*/g, '')
          .replace(/#{1,6}\s/g, '')
          .replace(/[•\-]/g, '')
          .replace(/\n/g, '. ')
          .replace(/[🏥💬📄🖼️🗣️🌐🔄💡🎯⚕️❌✨📎📍🔊🤖👋⚠️📷]/g, '')
          .replace(/---/g, '')
          .trim();

        const utterance = new SpeechSynthesisUtterance(cleanContent);
        
        const voices = window.speechSynthesis.getVoices();
        const preferredVoices = voices.filter(v => 
          v.lang.startsWith('en') && 
          (v.name.includes('Natural') || v.name.includes('Premium') || v.name.includes('Enhanced'))
        );
        
        if (preferredVoices.length > 0) {
          utterance.voice = preferredVoices[0];
        } else if (voices.length > 0) {
          const englishVoice = voices.find(v => v.lang.startsWith('en'));
          if (englishVoice) utterance.voice = englishVoice;
        }

        utterance.rate = 0.95;
        utterance.pitch = 1.0;
        utterance.volume = 1.0;

        utterance.onend = () => setPlayingAudio(null);
        utterance.onerror = () => setPlayingAudio(null);
        
        utteranceRef.current = utterance;
        setPlayingAudio(messageId);
        window.speechSynthesis.speak(utterance);
      } else {
        alert('Text-to-speech not supported in this browser');
      }
    } catch (error) {
      console.error('Voice output error:', error);
      setPlayingAudio(null);
    }
  };

  const formatMessage = (content) => {
    // Handle null/undefined content
    if (!content) return '';
    
    let formatted = String(content)
      // Remove multiple consecutive line breaks (reduce spacing)
      .replace(/\n{3,}/g, '\n\n')
      .replace(/\n{2}/g, '\n')
      // Convert markdown headings to styled spans
      .replace(/^#{1,6}\s+(.*)$/gm, '<strong class="block text-base mt-3 mb-1">$1</strong>')
      // Bold text
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      // Italic text
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      // Numbered lists - compact
      .replace(/^\d+\.\s+(.*)$/gm, '<div class="flex gap-2 my-0.5"><span class="text-gray-500 select-none">•</span><span>$1</span></div>')
      // Bullet points - compact
      .replace(/^[-•]\s+(.*)$/gm, '<div class="flex gap-2 my-0.5"><span class="text-gray-500 select-none">•</span><span>$1</span></div>')
      // Single line breaks
      .replace(/\n/g, '<br>');
    
    // Clean up extra br tags
    formatted = formatted
      .replace(/<br><br>/g, '<br>')
      .replace(/<br>\s*<div/g, '<div')
      .replace(/<\/div>\s*<br>/g, '</div>');
    
    return formatted;
  };

  // Filter out messages with no content
  const validMessages = (messages || []).filter(msg => msg && msg.content);

  return (
    <div className="flex-1 overflow-y-auto p-4 space-y-3">
      {validMessages.map((message, index) => (
        <div
          key={index}
          className={`flex ${
            message.role === 'user' ? 'justify-end' : 'justify-start'
          }`}
        >
          <div
            className={`max-w-2xl px-5 py-3 rounded-2xl ${
              message.role === 'user'
                ? 'bg-blue-500 text-white'
                : 'bg-gray-100 dark:bg-gray-800'
            }`}
            style={{ fontFamily: "'Georgia', 'Times New Roman', serif" }}
          >
            <div
              className={`text-[15px] leading-normal ${message.role === 'user' ? 'text-white' : 'text-gray-800 dark:text-gray-200'}`}
              style={{ letterSpacing: '0.01em' }}
              dangerouslySetInnerHTML={{ __html: formatMessage(message.content) }}
            />
            {message.role === 'assistant' && message.content && (
              <div className="flex items-center gap-2 mt-2 pt-2 border-t border-gray-200 dark:border-gray-700">
                <button
                  onClick={() => handleVoiceOutput(message.content, index)}
                  className={`text-xs px-3 py-1 rounded-full transition-colors flex items-center gap-1.5 ${
                    playingAudio === index
                      ? 'bg-red-500 text-white hover:bg-red-600'
                      : 'bg-white dark:bg-gray-700 text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600 border border-gray-300 dark:border-gray-600'
                  }`}
                  style={{ fontFamily: "'Inter', 'Segoe UI', sans-serif" }}
                  title={playingAudio === index ? 'Stop' : 'Listen'}
                >
                  {playingAudio === index ? (
                    <>
                      <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                        <rect x="5" y="5" width="10" height="10" rx="1"/>
                      </svg>
                      <span>Stop</span>
                    </>
                  ) : (
                    <>
                      <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z"/>
                      </svg>
                      <span>Listen</span>
                    </>
                  )}
                </button>
              </div>
            )}
            {message.timestamp && (
              <div 
                className={`text-xs mt-1 ${message.role === 'user' ? 'text-blue-200' : 'text-gray-400 dark:text-gray-500'}`}
                style={{ fontFamily: "'Inter', 'Segoe UI', sans-serif" }}
              >
                {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              </div>
            )}
          </div>
        </div>
      ))}
    </div>
  );
};

export default MessageList;
