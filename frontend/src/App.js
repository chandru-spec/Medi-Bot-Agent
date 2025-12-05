import React, { useState, useEffect } from 'react';
import LeftSidebar from './components/LeftSidebar';
import ChatWindow from './components/ChatWindow';
import './index.css';

const API_BASE_URL = 'http://localhost:8000';

function App() {
  const [chats, setChats] = useState([]);
  const [currentChatId, setCurrentChatId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [settings, setSettings] = useState({
    language: 'en',
    enableVoice: false,
    location: '',
  });
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [isNewChat, setIsNewChat] = useState(true);

  useEffect(() => {
    const savedChats = localStorage.getItem('medibot_chats');
    const savedCurrentChatId = localStorage.getItem('medibot_current_chat_id');
    const savedSettings = localStorage.getItem('medibot_settings');

    if (savedChats) {
      try {
        const parsedChats = JSON.parse(savedChats);
        // Clean up chats - ensure all messages have valid content
        const cleanedChats = parsedChats.map(chat => ({
          ...chat,
          messages: (chat.messages || []).filter(
            msg => msg && msg.content && typeof msg.content === 'string'
          )
        }));
        setChats(cleanedChats);
        
        if (savedCurrentChatId && cleanedChats.some(chat => chat.id === savedCurrentChatId)) {
          setCurrentChatId(savedCurrentChatId);
          setIsNewChat(false);
        } else if (cleanedChats.length > 0) {
          setCurrentChatId(cleanedChats[0].id);
          setIsNewChat(false);
        }
      } catch (e) {
        console.error('Error loading chats:', e);
        localStorage.removeItem('medibot_chats');
        handleNewChat();
      }
    } else {
      handleNewChat();
    }

    if (savedSettings) {
      try {
        setSettings(JSON.parse(savedSettings));
      } catch (e) {
        console.error('Error loading settings:', e);
      }
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (chats.length > 0) {
      localStorage.setItem('medibot_chats', JSON.stringify(chats));
    }
  }, [chats]);

  useEffect(() => {
    if (currentChatId) {
      localStorage.setItem('medibot_current_chat_id', currentChatId);
    }
  }, [currentChatId]);

  useEffect(() => {
    localStorage.setItem('medibot_settings', JSON.stringify(settings));
  }, [settings]);

  useEffect(() => {
    if (currentChatId) {
      const currentChat = chats.find(chat => chat.id === currentChatId);
      if (currentChat) {
        // Filter out any messages with undefined/null content
        const validMessages = (currentChat.messages || []).filter(
          msg => msg && msg.content && typeof msg.content === 'string'
        );
        setMessages(validMessages);
        setIsNewChat(validMessages.length === 0);
      } else {
        setMessages([]);
        setIsNewChat(true);
      }
    } else {
      setMessages([]);
      setIsNewChat(true);
    }
  }, [currentChatId, chats]);

  const handleNewChat = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/chat/new`, {
        method: 'POST',
      });
      const data = await response.json();

      setChats(prev => [...prev, { ...data.chat, messages: [] }]);
      setCurrentChatId(data.chat_id);
      setMessages([]);
      setIsNewChat(true);

    } catch (err) {
      setError('Failed to create new chat');
      console.error('Error creating new chat:', err);
    }
  };

  const handleSwitchChat = (chatId) => {
    setCurrentChatId(chatId);
  };

  const handleDeleteChat = async (chatId) => {
    try {
      await fetch(`${API_BASE_URL}/api/chat/${chatId}`, {
        method: 'DELETE',
      });

      setChats(prev => prev.filter(chat => chat.id !== chatId));

      if (currentChatId === chatId) {
        const remainingChats = chats.filter(chat => chat.id !== chatId);
        if (remainingChats.length > 0) {
          setCurrentChatId(remainingChats[0].id);
        } else {
          await handleNewChat();
        }
      }
    } catch (err) {
      setError('Failed to delete chat');
      console.error('Error deleting chat:', err);
    }
  };

  const generateChatTitle = (message) => {
    const cleanMessage = message.replace(/[^\w\s]/g, '').trim();
    if (cleanMessage.length <= 30) return cleanMessage;
    return cleanMessage.substring(0, 30) + '...';
  };

  const handleSendMessage = async (message) => {
    if (!currentChatId) return;

    setIsLoading(true);
    setError(null);
    setIsNewChat(false);

    const userMessage = {
      role: 'user',
      content: message,
      timestamp: new Date().toISOString()
    };
    setMessages(prev => [...prev, userMessage]);

    const currentChat = chats.find(chat => chat.id === currentChatId);
    if (currentChat && (!currentChat.messages || currentChat.messages.length === 0)) {
      const newTitle = generateChatTitle(message);
      setChats(prev => prev.map(chat =>
        chat.id === currentChatId
          ? { ...chat, title: newTitle }
          : chat
      ));
    }

    try {
      const response = await fetch(`${API_BASE_URL}/api/chat/${currentChatId}/message`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message,
          chat_id: currentChatId,
          language: settings.language,
          enable_voice: settings.enableVoice,
          location: settings.location,
        }),
      });

      const data = await response.json();

      const assistantMessage = {
        role: 'assistant',
        content: data.response,
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, assistantMessage]);

      if (data.audio && settings.enableVoice) {
        const audio = new Audio(`data:audio/mp3;base64,${data.audio}`);
        audio.play();
      }

      setChats(prev => prev.map(chat =>
        chat.id === currentChatId
          ? { ...chat, messages: [...(chat.messages || []), userMessage, assistantMessage] }
          : chat
      ));

    } catch (err) {
      setError('Failed to send message');
      console.error('Error sending message:', err);

      const errorMessage = {
        role: 'assistant',
        content: '❌ Sorry, I encountered an error. Please try again.',
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleFileUpload = async (file) => {
    if (!currentChatId) return;

    setIsLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('file', file);

      await fetch(`${API_BASE_URL}/api/upload/${currentChatId}`, {
        method: 'POST',
        body: formData,
      });

      const fileMessage = {
        role: 'assistant',
        content: `📄 **File processed:** ${file.name}\n\nYou can now ask questions about it!`,
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, fileMessage]);
      setChats(prev => prev.map(chat =>
        chat.id === currentChatId
          ? { ...chat, messages: [...(chat.messages || []), fileMessage] }
          : chat
      ));
      setIsNewChat(false);

    } catch (err) {
      setError('Failed to upload file');
      console.error('Error uploading file:', err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex h-screen bg-gray-50 dark:bg-gray-900 overflow-hidden">
      {/* Left Sidebar */}
      <div className="w-64 h-full flex-shrink-0">
        <LeftSidebar
          chats={chats}
          currentChatId={currentChatId}
          onNewChat={handleNewChat}
          onSwitchChat={handleSwitchChat}
          onDeleteChat={handleDeleteChat}
        />
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 h-full flex flex-col overflow-hidden">
        <ChatWindow
          messages={messages}
          onSendMessage={handleSendMessage}
          onFileUpload={handleFileUpload}
          isLoading={isLoading}
          error={error}
          isNewChat={isNewChat}
          settings={settings}
          onSettingsChange={setSettings}
        />
      </div>
    </div>
  );
}

export default App;
