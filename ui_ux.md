# Medibot Frontend - UI/UX Design

This document outlines the UI/UX design and component architecture for the React-based frontend of Medibot. The design is inspired by the functionalities present in the existing Streamlit application but is adapted for a modern, component-based web framework.

## 1. Overall Layout

The application will use a three-column layout, which is common for chatbot interfaces and provides a clean, organized user experience.

-   **Left Sidebar (Navigation):** Contains chat history and controls for creating a new chat.
-   **Main Content Area (Chat Window):** The primary area for displaying the conversation.
-   **Right Sidebar (Tools & Information):** Contains controls for file uploads, settings, and other features.

```
+--------------------------------+--------------------------------------+--------------------------------+
|                                |                                      |                                |
|  **Sidebar (Left)**            |         **Main Chat Area**           |       **Sidebar (Right)**      |
|                                |                                      |                                |
|  - New Chat Button             |  +--------------------------------+  |  - File Uploader               |
|  - Chat History List           |  | Welcome Message / Chat Log     |  |  - Language Selection          |
|  - App Title & Logo            |  +--------------------------------+  |  - Voice Settings              |
|                                |  +--------------------------------+  |  - Location Input              |
|                                |  | User Input Bar                 |  |  - Feature List                |
|                                |  |  - Text Field                  |  |                                |
|                                |  |  - Send Button                 |  |                                |
|                                |  |  - Voice Input Button          |  |                                |
|                                |  +--------------------------------+  |                                |
|                                |                                      |                                |
+--------------------------------+--------------------------------------+--------------------------------+
```

## 2. Component Breakdown

Here is a breakdown of the React components we will create.

### `App.js` (Root Component)

-   **State:** Manages the overall application state, including `currentChatId`, `allChats`, `userSettings`, etc.
-   **Logic:** Handles switching between chats, creating new chats, and passing data down to child components.
-   **Layout:** Renders the main layout components: `LeftSidebar`, `ChatWindow`, and `RightSidebar`.

### `LeftSidebar.js`

-   **Purpose:** Displays chat history and allows chat management.
-   **Props:**
    -   `chats`: An array of chat objects (`{ id, title }`).
    -   `onNewChat`: Function to create a new chat session.
    -   `onSwitchChat`: Function to switch the active chat.
    -   `onDeleteChat`: Function to delete a chat.
-   **UI Elements:**
    -   "New Chat" button.
    -   A scrollable list of past conversations. Each item will have the chat title and a delete icon.

### `ChatWindow.js`

-   **Purpose:** The core of the application where the user interacts with the bot.
-   **Props:**
    -   `messages`: An array of message objects (`{ role: 'user' | 'assistant', content: '...' }`).
    -   `onSendMessage`: Function to handle sending a new message.
-   **UI Elements:**
    -   **`MessageList.js`:** A scrollable area that renders messages.
        -   It will display a welcome message if the chat is new.
        -   It will differentiate between `user` and `assistant` messages (e.g., different background colors and alignment).
        -   Assistant messages will include a "Listen" button for text-to-speech.
    -   **`ChatInput.js`:** The input form at the bottom.
        -   A text area for typing messages.
        -   A "Send" button.
        -   A "Microphone" button to trigger voice input.

### `RightSidebar.js`

-   **Purpose:** Houses all auxiliary tools and settings.
-   **Props:**
    -   `settings`: An object containing `language`, `enableVoice`, `location`.
    -   `onSettingsChange`: A function to update the settings.
    -   `onFileUpload`: A function to handle file uploads.
-   **UI Elements:**
    -   **`FileUploader.js`:** An area to drag-and-drop or select files (`.pdf`, `.png`, `.jpg`). Includes a "Process File" button.
    -   **`LanguageSelector.js`:** A dropdown to select the conversation language.
    -   **`VoiceSettings.js`:** A checkbox to enable or disable voice output.
    -   **`LocationInput.js`:** A text input for the user's location to improve doctor searches.

## 3. Functionality & API Endpoints

To support this frontend, the backend (refactored `app.py`) will need to expose the following REST API endpoints:

| Endpoint              | Method | Description                                                               |
| --------------------- | ------ | ------------------------------------------------------------------------- |
| `/api/chat`           | POST   | Sends a user message and returns the assistant's response.                  |
| `/api/chats`          | GET    | Retrieves the list of all past chat sessions (titles and IDs).              |
| `/api/chats/{chat_id}`| GET    | Retrieves the full message history for a specific chat.                   |
| `/api/chats`          | PUT    | Creates a new, empty chat session.                                        |
| `/api/chats/{chat_id}`| DELETE | Deletes a specific chat session.                                          |
| `/api/upload`         | POST   | Uploads a file (PDF, image) for analysis.                                 |
| `/api/tts`            | POST   | Sends text and returns an audio file or a link to it for text-to-speech.  |
| `/api/stt`            | POST   | Sends an audio blob and returns the transcribed text.                      |

## 4. Styling (Tailwind CSS)

-   **Theme:** A clean, professional, and medical-themed color palette (e.g., blues, greens, and whites).
-   **Typography:** Clear, legible fonts (e.g., Inter, Lato).
-   **Spacing:** Consistent padding and margins for a spacious layout.
-   **Responsiveness:** The layout will be responsive to work on both desktop and mobile devices. On smaller screens, the sidebars might be collapsible or stack vertically.

### Example Tailwind CSS Classes:

-   **`LeftSidebar`:** `bg-gray-100 dark:bg-gray-800 border-r border-gray-200 dark:border-gray-700`
-   **`ChatInput`:** `p-4 bg-white dark:bg-gray-900 border-t`
-   **User Message:** `bg-blue-500 text-white self-end rounded-lg p-3`
-   **Assistant Message:** `bg-gray-200 dark:bg-gray-700 self-start rounded-lg p-3`

This design provides a solid foundation for building the React frontend. The next step will be to set up the React project and begin creating these components.
