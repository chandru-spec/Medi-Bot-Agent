import React from 'react';

const LeftSidebar = ({ chats, currentChatId, onNewChat, onSwitchChat, onDeleteChat }) => {
  return (
    <div className="flex flex-col h-full bg-gray-100 dark:bg-gray-800 border-r border-gray-200 dark:border-gray-700 overflow-hidden">
      <div className="p-4">
        <h1 className="text-2xl font-bold text-gray-800 dark:text-white">🏥 MediBot</h1>
        <button
          onClick={onNewChat}
          className="w-full mt-4 px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
        >
          ➕ New Chat
        </button>
      </div>
      <div className="flex-1 overflow-y-auto">
        <h2 className="px-4 pt-4 text-lg font-semibold text-gray-700 dark:text-gray-300">💬 Chat History</h2>
        <ul className="px-2">
          {chats && chats.map((chat) => (
            <li
              key={chat.id}
              className={`flex justify-between items-center p-3 my-1 rounded-lg transition-colors ${
                chat.id === currentChatId
                  ? 'bg-blue-100 dark:bg-blue-900 border-l-4 border-blue-500'
                  : 'hover:bg-gray-200 dark:hover:bg-gray-700'
              }`}
            >
              <button
                onClick={() => onSwitchChat(chat.id)}
                className="flex-1 text-left text-sm truncate"
              >
                {chat.title}
              </button>
              <button
                onClick={() => onDeleteChat(chat.id)}
                className="ml-2 text-red-500 hover:text-red-700 p-1"
                title="Delete chat"
              >
                🗑️
              </button>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
};

export default LeftSidebar;