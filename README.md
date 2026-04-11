# Medi-Bot-Agent 🤖🏥

![Python](https://img.shields.io/badge/Python-3.9+-185FA5?style=flat-square)
![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-1D9E75?style=flat-square)
![Perplexity](https://img.shields.io/badge/Perplexity-sonar--pro-534AB7?style=flat-square)
![LangChain](https://img.shields.io/badge/LangChain-Orchestration-D85A30?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-639922?style=flat-square)

> **Architected & mentored by [Chandru Jaiganesh](https://github.com/chandru-spec)**  
> Developed in collaboration with Giriprasath Selvadurai

An advanced full-stack healthcare AI system with multi-agent orchestration,
real-time RAG, multilingual support, and voice interaction — built for
real-world patient assistance and clinical workflows.

📽 **Demo:** [Watch on LinkedIn](https://www.linkedin.com/posts/chandru-jaiganesh_aiautomation-invoiceprocessing-documentai-activity-7405330815448121344-5AFm)  
🌐 **Portfolio:** [chandruspec.github.io](https://chandruspec.github.io/chandrujaiganesh)

---

## What Makes This Different

Most medical chatbots are single-prompt wrappers. Medi-Bot-Agent is a
**true multi-agent system** — a LangGraph orchestration layer routes each
user query to a specialized agent based on intent detection, then aggregates
responses with real-time citations from Perplexity's sonar-pro model.

---

## Architecture

```
User Input (text / voice)
         │
         ▼
  Language Detector
  (EN / TA / HI / TE / ML)
         │
         ▼
  LangGraph Orchestrator
         │
    ┌────┴──────────────────────────┐
    │         │          │          │
    ▼         ▼          ▼          ▼
Emergency  Symptom    Doctor     File
  Agent   Reasoning   Search   Analysis
           Agent      Agent     Agent
    │         │          │          │
    └────┬──────────────────────────┘
         │
         ▼
   Perplexity API
   (live data + citations)
         │
         ▼
  Streamed Response
```

---

## Key Features

| Feature | Details |
|---|---|
| Multi-agent routing | LangGraph coordinates 4 specialized agents |
| Real-time search | Perplexity sonar-pro — live guidelines + citations |
| Medical document analysis | PDF reports + scanned images via OCR |
| Voice interaction | Speech-to-text + text-to-speech |
| Multilingual | English, Tamil, Hindi, Telugu, Malayalam |
| RAG pipeline | ChromaDB vector store + session memory |
| Emergency detection | Automatic emergency protocol activation |
| Doctor search | Location-based healthcare provider recommendations |
| Frontend | React 19 + Tailwind CSS — responsive, streaming UI |

---

## Project Structure
Medi-Bot-Agent/
├── backend.py          # FastAPI REST backend (full CRUD + file upload)
├── main.py             # Advanced Streamlit version (recommended)
├── app.py              # Lightweight Streamlit version
├── requirements.txt
├── .env.example
├── frontend/
│   ├── src/
│   │   └── components/ # Modular React components
│   ├── public/
│   └── package.json
├── chroma_db/          # Persistent vector database
└── medical_documents/  # Sample medical PDFs and images

---

## Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- Tesseract OCR — [install guide](https://github.com/tesseract-ocr/tesseract)
- Perplexity API key — [get one here](https://perplexity.ai/settings/api)

### Option 1 — Streamlit (Recommended)

```bash
# Clone
git clone https://github.com/chandru-spec/Medi-Bot-Agent.git
cd Medi-Bot-Agent

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Open .env and add your PERPLEXITY_API_KEY

# Run
streamlit run main.py
```

### Option 2 — FastAPI + React Frontend

```bash
# Terminal 1: Start FastAPI backend
uvicorn backend:app --reload --port=8000

# Terminal 2: Start React frontend
cd frontend
npm install
npm start

# Open → http://localhost:3000
```

---

## Environment Variables

```env
PERPLEXITY_API_KEY=your_perplexity_api_key_here
```

---

## API Endpoints (FastAPI)

| Endpoint | Method | Description |
|---|---|---|
| `/api/chat/new` | POST | Create new chat session |
| `/api/chats` | GET | Get all chat sessions |
| `/api/chat/{chat_id}` | GET / POST / DELETE | Chat operations |
| `/api/upload/{chat_id}` | POST | Upload & analyze medical file |
| `/api/voice/recognize` | POST | Speech-to-text |
| `/api/languages` | GET | Get supported languages |
| `/api/translate` | POST | Text translation |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Agent orchestration | LangGraph, LangChain |
| LLM | Perplexity sonar-pro |
| Embeddings | sentence-transformers/all-MiniLM-L6-v2 |
| Vector DB | ChromaDB |
| OCR | Tesseract |
| Voice | Google Speech Recognition, pyttsx3 |
| Backend | FastAPI, Streamlit |
| Frontend | React 19, Tailwind CSS |
| Language | Python 3.9+ |

---

## Use Cases

- **Symptom triage** — evidence-based guidance with citations
- **Medical report interpretation** — upload a PDF or image, get plain-language explanation
- **Doctor discovery** — location-based specialist recommendations
- **Rural healthcare access** — multilingual + voice for low-literacy users
- **Telemedicine support** — conversational context across a full session

---

## Medical Disclaimer

This application is for **educational purposes only** and is not a substitute
for professional medical advice, diagnosis, or treatment. Always consult a
qualified healthcare professional for medical concerns.

---

## License

MIT License — free to use and modify with attribution.

---

## Connect

**Chandru Jaiganesh** — AI Engineer | Agentic AI & RAG Specialist

[![Portfolio](https://img.shields.io/badge/Portfolio-chandruspec.github.io-0F6E56?style=flat-square)](https://chandruspec.github.io/chandrujaiganesh)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-chandru--jaiganesh-0C447C?style=flat-square)](https://linkedin.com/in/chandru-jaiganesh)
[![GitHub](https://img.shields.io/badge/GitHub-chandru--spec-2C2C2A?style=flat-square)](https://github.com/chandru-spec)
[![Medium](https://img.shields.io/badge/Medium-@jpjchandru-444441?style=flat-square)](https://medium.com/@jpjchandru)
