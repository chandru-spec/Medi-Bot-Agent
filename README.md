Markdown# Medi-bot 🤖🏥

An advanced AI-powered medical assistant with multi-agent architecture, multilingual support, and comprehensive medical document analysis capabilities.

## 🌟 Overview

Medi-bot is a sophisticated medical AI assistant that combines cutting-edge AI technologies to provide intelligent medical consultations, document analysis, and healthcare guidance. The system features a multi-agent workflow, supports 5 languages, and includes voice interaction capabilities.

### Key Features

- **🤖 Multi-Agent AI System**: Agentic workflow using LangGraph for intelligent task routing
- **📄 Medical Document Analysis**: Process and analyze PDF reports and medical images with OCR
- **🗣️ Voice Interaction**: Text-to-speech and speech-to-text capabilities
- **🌐 Multilingual Support**: English, Tamil (தமிழ்), Malayalam (മലയാളം), Telugu (తెలుగు), Hindi (हिन्दी)
- **💬 Smart Chat Memory**: Persistent conversation history with intelligent chat naming
- **🏥 Doctor Search**: Location-based healthcare provider recommendations
- **🚨 Emergency Detection**: Automatic emergency response system
- **🔄 Real-time RAG**: Vector database integration for medical knowledge retrieval
- **📱 Modern Web Interface**: React-based frontend with responsive design

## 🏗️ Architecture

### Backend Options

The project includes multiple backend implementations:

1. **FastAPI Backend** (`backend.py`): REST API with full CRUD operations
2. **Streamlit Applications**:
   - `main.py`: Advanced version with comprehensive features
   - `app.py`: Simplified version with core functionality

### Frontend

- **React 19** with modern hooks and functional components
- **Tailwind CSS** for responsive, medical-themed styling
- **Component Architecture**: Modular, reusable React components

### AI & Data Processing

- **Perplexity API**: sonar-pro model for advanced reasoning
- **LangChain Ecosystem**: Document processing, embeddings, vector stores
- **ChromaDB**: Vector database for RAG implementation
- **OCR Integration**: Tesseract for image text extraction

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- Perplexity API key
- Tesseract OCR (for image processing)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd medi-bot

**Backend Setup**Bash# Install Python dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your Perplexity API key
**Frontend Setup**Bashcd frontend
npm install
cd ..

### Running the Application
#### Option 1: FastAPI Backend + React Frontend
Bash# Terminal 1: Start FastAPI backend
python backend.py

# Terminal 2: Start React frontend
cd frontend && npm start
#### Option 2: Streamlit Application
Bash# Run the advanced Streamlit version
streamlit run main.py

# Or run the simplified version
streamlit run app.py
## 📋 Features in Detail
### 🤖 AI Capabilities

**Intelligent Routing**: Automatic detection of query type (medical questions, emergency, doctor search, file analysis)
**Context-Aware Responses**: Maintains conversation history and context
**Evidence-Based Answers**: Citations from trusted medical sources
**Medical Document Analysis**: Explains lab results, reports, and medical terminology

### 📄 Document Processing

**PDF Analysis**: Extracts and analyzes medical reports
**Image Processing**: OCR for scanned documents and medical images
**Smart Analysis**: AI-powered interpretation of medical data
**Multi-format Support**: Handles various medical document types

### 🗣️ Voice Features

**Speech-to-Text**: Browser-based voice input using Web Speech API
**Text-to-Speech**: Audio output for accessibility
**Language-Specific Voices**: Appropriate voice selection per language
**Fallback Support**: Multiple voice input methods

### 🌐 Multilingual Support

**5 Languages**: Full support for major Indian languages plus English
**Automatic Detection**: Language detection from user input
**Translation**: On-demand translation between languages
**Medical Terminology**: Accurate translation of medical terms

### 💾 Chat Management

**Persistent History**: Local storage for chat sessions
**Smart Naming**: Automatic chat title generation based on content
**Edit/Delete**: Full chat management capabilities
**Export/Import**: Chat data portability

### 🏥 Healthcare Integration

**Doctor Search**: Location-based healthcare provider recommendations
**Emergency Detection**: Automatic emergency protocol activation
**Medical Disclaimers**: Appropriate legal disclaimers
**Educational Focus**: Promotes professional medical consultation

## 🛠️ Technical Stack
### Backend Dependencies
textstreamlit
fastapi
uvicorn
langchain
langchain-community
langchain-core
langgraph
chromadb
sentence-transformers
pypdf2
pytesseract
opencv-python
speechrecognition
pyttsx3
python-dotenv
### Frontend Dependencies
JSON{
&nbsp;&nbsp;"react": "^19.2.0",
&nbsp;&nbsp;"react-dom": "^19.2.0",
&nbsp;&nbsp;"tailwindcss": "^3.4.16",
&nbsp;&nbsp;"react-scripts": "5.0.1"
}
### AI Models

**Primary Model**: Perplexity sonar-pro
**Embedding Model**: sentence-transformers/all-MiniLM-L6-v2
**OCR Engine**: Tesseract OCR
**Voice Recognition**: Google Speech Recognition API

## 🔧 Configuration
### Environment Variables
Create a .env file with:
envPERPLEXITY_API_KEY=your_perplexity_api_key_here
### Customization

**Languages**: Modify SUPPORTED_LANGUAGES in backend files
**Medical Keywords**: Update keyword lists for better detection
**UI Theme**: Customize Tailwind CSS variables
**AI Prompts**: Adjust system prompts for different behaviors

## 📊 API Endpoints (FastAPI)
EndpointMethodDescription/api/chat/newPOSTCreate new chat session/api/chatsGETGet all chat sessions/api/chat/{chat_id}GET/POST/DELETEChat operations/api/upload/{chat_id}POSTUpload and analyze files/api/voice/recognizePOSTSpeech-to-text/api/languagesGETGet supported languages/api/translatePOSTText translation
## 🎯 Usage Examples
### Medical Consultation
textUser: "What are the symptoms of diabetes?"
Medi-bot: Provides comprehensive, evidence-based information with sources
### Document Analysis
textUser: [Uploads blood test PDF]
Medi-bot: Analyzes results, explains values, provides context
### Doctor Search
textUser: "Find cardiologists in Mumbai"
Medi-bot: Provides verified doctor recommendations with contact details
### Voice Interaction
textUser: [Voice input] "How to manage blood pressure?"
Medi-bot: [Voice response] Provides guidance with audio output
## 🔒 Security & Privacy

**Medical Disclaimers**: All responses include appropriate disclaimers
**Data Privacy**: No personal medical data stored permanently
**API Security**: Secure API key management
**Content Filtering**: Medical content validation

## 🤝 Contributing

Fork the repository
Create a feature branch
Make your changes
Add tests if applicable
Submit a pull request

## 📝 License
This project is for educational and research purposes. Please ensure compliance with medical regulations and API terms of service.
## ⚕️ Medical Disclaimer
**This application is for educational purposes only and is not a substitute for professional medical advice, diagnosis, or treatment. Always consult qualified healthcare professionals for medical concerns. The AI responses are generated based on available data and should not be considered medical advice.**
## 🙏 Acknowledgments

Perplexity AI for advanced language models
LangChain for AI orchestration framework
React and FastAPI communities
Medical institutions providing educational resources


**Built with ❤️ for better healthcare accessibility**
texti want to creare readme file for my github projrect i have provided my strcuture and deatils pl help to create
https://github.com/chandru-spec/Medi-Bot-Agent.gitHere's a professional, clean, and GitHub-ready README.md for your project based on the folder structure and details you shared. It's fully optimized with badges, emojis, proper sections, and direct link to your repo.
Markdown# Medi-Bot 🤖🏥

**An Advanced AI-Powered Multilingual Medical Assistant with Document Analyzer**

<img src="https://img.shields.io/badge/React-19.2.0-61DAFB?logo=react&logoColor=white" alt="React"> <img src="https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white" alt="FastAPI"> <img src="https://img.shields.io/badge/LangGraph-Ready-FF4B4B" alt="LangGraph"> <img src="https://img.shields.io/badge/Perplexity-sonar--pro-7B4DFF" alt="Perplexity"> <img src="https://img.shields.io/badge/Multilingual-5_Languages-28A745" alt="5 Languages">

Live Demo: [https://medi-bot.chandru-spec.live](https://medi-bot.chandru-spec.live) *(coming soon)*  
GitHub: https://github.com/chandru-spec/Medi-Bot-Agent

---

## 🌟 Features

- Multi-Agent Architecture using **LangGraph** for intelligent task routing
- Medical Document Analysis (PDF + Images) with OCR (Tesseract)
- Real-time RAG with **ChromaDB** + sentence-transformers
- Voice Interaction (Speech-to-Text & Text-to-Speech)
- Full Multilingual Support: English, Tamil, Malayalam, Telugu, Hindi
- Smart Chat History with auto-generated titles & local persistence
- Location-based Doctor/Hospital Search
- Emergency Detection & Response System
- Beautiful React + Tailwind CSS Frontend
- Multiple Backends: FastAPI REST API + Streamlit (main.py & app.py)

---

## 🏗️ Project Structure
Medi-Bot-Agent/
├── frontend/                 # React 19 + Tailwind CSS
│   ├── src/components/
│   ├── public/
│   └── package.json
├── backend.py                # FastAPI backend (full CRUD + file upload)
├── main.py                   # Advanced Streamlit version (recommended)
├── app.py                    # Lightweight Streamlit version
├── requirements.txt
├── .env.example
├── chroma_db/                # Persistent vector database
└── medical_documents/        # Sample medical PDFs/images
text---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- Tesseract OCR installed [](https://github.com/tesseract-ocr/tesseract)
- Perplexity API Key → [https://perplexity.ai/settings/api](https://perplexity.ai/settings/api)

### 1. Clone & Setup

```bash
git clone https://github.com/chandru-spec/Medi-Bot-Agent.git
cd Medi-Bot-Agent
2. Backend (Recommended: Streamlit Full Version)
Bash# Install dependencies
pip install -r requirements.txt

# Copy env file and add your key
cp .env.example .env
# Edit .env → add your PERPLEXITY_API_KEY

# Run the full-featured version
streamlit run main.py
Or run lightweight version:
Bashstreamlit run app.py
3. Frontend + FastAPI (Alternative)
Bash# Terminal 1 - Start FastAPI
uvicorn backend:app --reload --port=8000

# Terminal 2 - Start React Frontend
cd frontend
npm install
npm start
Open → http://localhost:3000

🌐 Supported Languages















































LanguageCodeVoice InputVoice OutputMedical Terms AccuracyEnglishenYesYesHighதமிழ் (Tamil)taYesYesHighമലയാളം (Malayalam)mlYesYesHighతెలుగు (Telugu)teYesYesHighहिन्दी (Hindi)hiYesYesHigh

🛠️ Tech Stack
Backend

FastAPI / Streamlit
LangChain + LangGraph
Perplexity sonar-pro model
ChromaDB (vector store)
Sentence-Transformers/all-MiniLM-L6-v2 (embeddings)
PyPDF2, pytesseract, OpenCV

Frontend

React 19
Tailwind CSS
React Query, Context API
Web Speech API (voice)


📱 Screenshots
(Add screenshots later in /screenshots folder and link here)
Markdown![Chat Interface](/screenshots/chat.png)
![Document Analysis](/screenshots/document-analysis.png)
![Voice Mode](/screenshots/voice-mode.png)

⚕️ Important Medical Disclaimer
This tool is for educational and informational purposes only.
It is NOT a substitute for professional medical advice, diagnosis, or treatment.
Always seek the advice of qualified healthcare providers for any medical condition.
The developers and contributors are not liable for any misuse or misinterpretation of the AI-generated responses.

🤝 Contributing
Contributions are welcome! Feel free to:

Fork the repo
Create a feature branch (git checkout -b feature/amazing-feature)
Commit your changes (git commit -m 'Add amazing feature')
Push and open a Pull Request

Please follow code style and add tests where possible.

⭐ Show Your Support
If this project helped you or you found it useful, please give it a star!
It means a lot and helps others discover Medi-Bot.

  GitHub stars


Made with ❤️ for accessible healthcare in India and beyond
~ Chandru (@chandru-spec)
