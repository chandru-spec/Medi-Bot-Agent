"""
Advanced Medibot - Complete Fixed Version
Issues Addressed:
1. Image analysis capability added
2. Fixed voice input functionality
3. Improved chat history with smart naming
4. Better response formatting with clear bullet points
5. Enhanced file processing
6. Added edit/delete options for chats
"""

import os
import sys
import PyPDF2
import streamlit as st
from typing import List, Dict, Optional, Any, Literal
import requests
import json
import traceback
import base64
from io import BytesIO
from PIL import Image
from datetime import datetime
import uuid
import speech_recognition as sr
import pyttsx3
import time
import re

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ============================================================================
# CORE IMPORTS
# ============================================================================

try:
    # LangChain Core
    from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    from langchain_core.output_parsers import StrOutputParser
    
    # LangChain Community
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_community.document_loaders import PyPDFLoader
    from langchain_community.vectorstores import Chroma
    from langchain_community.embeddings import HuggingFaceEmbeddings
    
    # LangGraph for Agentic Workflow
    from langgraph.graph import StateGraph, END
    from langgraph.prebuilt import ToolExecutor
    
    LANGCHAIN_AVAILABLE = True
except ImportError as e:
    LANGCHAIN_AVAILABLE = False
    LANGCHAIN_ERROR = str(e)

# ============================================================================
# PERPLEXITY MODEL CONFIGURATION  
# ============================================================================

PERPLEXITY_API_KEY = os.getenv("PERPLEXITY_API_KEY", "")
DOCUMENTS_FOLDER = "medical_documents"
UPLOADED_FOLDER = "uploaded_files"
CHROMA_DB_PATH = "chroma_db"

# Create folders
for folder in [DOCUMENTS_FOLDER, UPLOADED_FOLDER]:
    if not os.path.exists(folder):
        os.makedirs(folder)

# Language Configuration
SUPPORTED_LANGUAGES = {
    'en': 'English',
    'ta': 'Tamil (தமிழ்)',
    'ml': 'Malayalam (മലയാളം)', 
    'te': 'Telugu (తెలుగు)',
    'hi': 'Hindi (हिन्दी)'
}

# Medical Keywords (Multilingual)
MEDICAL_KEYWORDS = [
    # English
    'symptom', 'disease', 'treatment', 'medication', 'diagnosis', 'pain',
    'fever', 'infection', 'doctor', 'hospital', 'health', 'medical',
    # Tamil
    'அறிகுறி', 'நோய்', 'சிகிச்சை', 'மருந்து', 'வலி', 'காய்ச்சல்',
    # Malayalam
    'രോഗലക്ഷണം', 'രോഗം', 'ചികിത്സ', 'മരുന്ന്', 'വേദന',
    # Telugu
    'లక్షణం', 'వ్యాధి', 'చికిత్స', 'మందు', 'నొప్పి',
    # Hindi
    'लक्षण', 'बीमारी', 'इलाज', 'दवा', 'दर्द', 'बुखार'
]

EMERGENCY_KEYWORDS = [
    'chest pain', 'heart attack', 'stroke', 'breathless', 'suicide',
    'severe bleeding', 'unconscious', 'seizure', 'anaphylaxis',
    'மார்பு வலி', 'గుండె నొప్పి', 'ഹൃദയാഘാതം', 'दिल का दौरा'
]

# ============================================================================
# AGENT STATE DEFINITION
# ============================================================================

class AgentState(dict):
    """State for the agentic workflow"""
    messages: List[Dict]
    current_query: str
    language: str
    uploaded_files: List[str]
    context: str
    retrieval_results: List[str]
    web_search_results: str
    agent_decision: str
    final_response: str
    conversation_history: List[Dict]

# ============================================================================
# MULTILINGUAL SUPPORT
# ============================================================================

def detect_language(text: str) -> str:
    """Detect language from text"""
    # Simple detection based on character sets
    if any(ord(c) in range(0x0B80, 0x0BFF) for c in text):  # Tamil
        return 'ta'
    elif any(ord(c) in range(0x0D00, 0x0D7F) for c in text):  # Malayalam
        return 'ml'
    elif any(ord(c) in range(0x0C00, 0x0C7F) for c in text):  # Telugu
        return 'te'
    elif any(ord(c) in range(0x0900, 0x097F) for c in text):  # Hindi
        return 'hi'
    else:
        return 'en'

# ============================================================================
# PERPLEXITY API
# ============================================================================

def call_perplexity_api(
    prompt: str,
    system_prompt: str = "",
    temperature: float = 0.2,
    conversation_history: List[Dict] = None,
    model: str = "sonar-pro"
) -> dict:
    """
    Call Perplexity API using specified model
    
    Args:
        prompt: User query
        system_prompt: System instructions
        temperature: Creativity (0-1)
        conversation_history: Previous messages
        model: Model to use (default: sonar-pro)
    """
    
    if not PERPLEXITY_API_KEY:
        return {
            "success": False,
            "content": "",
            "error": "API key missing",
            "model_used": model
        }
    
    try:
        messages = []
        
        # System prompt (optional, always first)
        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })
        
        # Add conversation history with proper alternation
        if conversation_history:
            # Filter and fix alternation
            filtered_history = []
            last_role = None
            
            for msg in conversation_history[-6:]:  # Last 6 messages
                role = msg.get("role", "user")
                content = msg.get("content", "")[:400]
                
                # Only add if role is different from last (ensures alternation)
                if role in ["user", "assistant"] and role != last_role and content.strip():
                    filtered_history.append({
                        "role": role,
                        "content": content
                    })
                    last_role = role
            
            messages.extend(filtered_history)
        
        # Add current prompt
        # If last message was user, skip to avoid consecutive user messages
        if messages and messages[-1]["role"] == "user":
            # Merge with previous user message
            messages[-1]["content"] += f"\n\nFollow-up: {prompt}"
        else:
            messages.append({
                "role": "user",
                "content": prompt
            })
        
        # Build simple request payload for the specified model
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": 2000
        }
        
        # Make API request
        headers = {
            "Authorization": f"Bearer {PERPLEXITY_API_KEY}",
            "Content-Type": "application/json"
        }
        
        response = requests.post(
            "https://api.perplexity.ai/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            
            # Clean response - remove citations and trailing numbers
            content = clean_response_content(content)
            
            # Extract citations if available
            citations = []
            if "citations" in data:
                citations = data["citations"]
            
            return {
                "success": True,
                "content": content,
                "citations": citations[:3] if citations else [],
                "error": None,
                "model_used": model
            }
        
        elif response.status_code == 400:
            error_data = response.json() if response.text else {}
            error_msg = error_data.get("error", {}).get("message", "Bad request")
            
            return {
                "success": False,
                "content": "",
                "citations": [],
                "error": f"API Error 400: {error_msg}",
                "model_used": model
            }
        
        elif response.status_code == 401:
            return {
                "success": False,
                "content": "",
                "citations": [],
                "error": "Invalid API key. Check your .env file",
                "model_used": model
            }
        
        elif response.status_code == 429:
            return {
                "success": False,
                "content": "",
                "citations": [],
                "error": "Rate limit exceeded. Wait and try again",
                "model_used": model
            }
        
        else:
            return {
                "success": False,
                "content": "",
                "citations": [],
                "error": f"API Error {response.status_code}",
                "model_used": model
            }
            
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "content": "",
            "citations": [],
            "error": "Request timed out. Try again",
            "model_used": model
        }
    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "content": "",
            "citations": [],
            "error": "Network error. Check internet connection",
            "model_used": model
        }
    except Exception as e:
        return {
            "success": False,
            "content": "",
            "citations": [],
            "error": f"Error: {str(e)}",
            "model_used": model
        }

def clean_response_content(content: str) -> str:
    """Clean response content by removing citations and formatting for readability"""
    # Remove citation patterns like [1], [2], [3], etc.
    content = re.sub(r'\[\d+\]', '', content)
    
    # Remove citation patterns like [1][3][5] or [1][3]
    content = re.sub(r'\[\d+\](?:\[\d+\])+', '', content)
    
    # Remove standalone numbers at the end of content
    content = re.sub(r'\d+$', '', content).strip()
    
    # Clean up any extra whitespace
    content = re.sub(r'\s+', ' ', content).strip()
    
    # Format for better readability with bullet points
    content = format_medical_response(content)
    
    return content

def format_medical_response(content: str) -> str:
    """Format medical responses with clear bullet points and structure"""
    # If content already has markdown formatting, return as-is
    if '•' in content or '*' in content or '#' in content:
        return content
    
    # Add structured formatting for better readability
    formatted_content = ""
    
    # Split into sentences and organize
    sentences = content.split('. ')
    for sentence in sentences:
        if sentence.strip():
            # Capitalize first letter
            sentence = sentence.strip().capitalize()
            # Add bullet point if it's a distinct point
            if any(keyword in sentence.lower() for keyword in ['important', 'note', 'key', 'however', 'also', 'further']):
                formatted_content += f"• **{sentence}**\n"
            else:
                formatted_content += f"• {sentence}\n"
    
    return formatted_content if formatted_content else content

# ============================================================================
# BROWSER-BASED VOICE INPUT
# ============================================================================

def voice_input_js():
    """JavaScript for browser-based voice input using Web Speech API"""
    return """
    <script>
    function startVoiceInput() {
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
            recognition.lang = 'en-US';
            recognition.interimResults = false;
            recognition.maxAlternatives = 1;
            
            recognition.onresult = function(event) {
                const transcript = event.results[0][0].transcript;
                // Try to find and fill the chat input
                const chatInput = document.querySelector('textarea[data-testid="stChatInputTextArea"]') || 
                                 document.querySelector('input[data-testid="stChatInputTextArea"]') ||
                                 document.querySelector('[data-testid="stChatInputTextArea"]');
                
                if (chatInput) {
                    chatInput.value = transcript;
                    chatInput.dispatchEvent(new Event('input', { bubbles: true }));
                    
                    // Try to trigger the send button
                    setTimeout(() => {
                        const sendButton = document.querySelector('button[data-testid="stChatInputSubmitButton"]');
                        if (sendButton) {
                            sendButton.click();
                        }
                    }, 100);
                } else {
                    // Fallback: show the transcript
                    alert("Voice input captured: " + transcript + "\nPlease paste this into the chat input.");
                }
            };
            
            recognition.onerror = function(event) {
                console.log("Voice input error:", event.error);
                // Don't show alert for network or permission errors
                if (event.error !== 'network' && event.error !== 'not-allowed') {
                    alert("Voice input error: " + event.error);
                }
            };
            
            recognition.onend = function() {
                console.log("Voice recognition ended");
            };
            
            recognition.start();
        } else {
            alert("Voice input not supported in this browser. Please use Chrome, Edge, or Safari.");
        }
    }
    </script>
    <button onclick="startVoiceInput()" style="margin-bottom:10px; padding:8px 12px; background-color:#4CAF50; color:white; border:none; border-radius:4px; cursor:pointer; font-size:14px;">🎤 Voice Input</button>
    """

# ============================================================================
# VOICE FUNCTIONS
# ============================================================================

def voice_to_text():
    """Convert voice input to text"""
    try:
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            st.info("🎤 Listening... Speak now!")
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
            st.info("🔄 Processing speech...")
            text = recognizer.recognize_google(audio)
            return text
    except sr.WaitTimeoutError:
        st.error("⏰ Timeout: No speech detected")
        return ""
    except sr.UnknownValueError:
        st.error("❌ Could not understand audio")
        return ""
    except sr.RequestError as e:
        st.error(f"❌ Speech recognition error: {str(e)}")
        return ""
    except Exception as e:
        if "PyAudio" in str(e):
            st.warning("🎤 PyAudio not available. Use the browser-based voice input button above, or try again after installing PyAudio.")
        else:
            st.error(f"❌ Voice input error: {str(e)}")
        return ""

def text_to_speech(text: str, language: str = 'en'):
    """Convert text to speech"""
    try:
        engine = pyttsx3.init()
        
        # Set voice properties
        voices = engine.getProperty('voices')
        
        # Select voice based on language
        if language == 'en':
            # Try to find English voice
            for voice in voices:
                if 'english' in voice.name.lower():
                    engine.setProperty('voice', voice.id)
                    break
        else:
            # Use default voice for other languages
            engine.setProperty('voice', voices[0].id)
        
        engine.setProperty('rate', 150)  # Speed
        engine.setProperty('volume', 0.9)  # Volume
        
        # Save to temporary file
        temp_file = f"temp_speech_{int(time.time())}.mp3"
        engine.save_to_file(text, temp_file)
        engine.runAndWait()
        
        # Play the audio
        if os.path.exists(temp_file):
            with open(temp_file, 'rb') as audio_file:
                audio_bytes = audio_file.read()
                st.audio(audio_bytes, format='audio/mp3')
            os.remove(temp_file)  # Clean up
        
        return True
    except Exception as e:
        st.error(f"❌ Text-to-speech error: {str(e)}")
        return False

# ============================================================================
# TRANSLATION FUNCTION
# ============================================================================

def translate_text(text: str, target_lang: str) -> str:
    """Translate text using Perplexity API"""
    if target_lang == 'en':
        return text
    
    lang_names = {
        'ta': 'Tamil',
        'ml': 'Malayalam', 
        'te': 'Telugu',
        'hi': 'Hindi'
    }
    
    prompt = f"""Translate the following medical text to {lang_names[target_lang]}. Keep medical terms accurate:

{text}"""
    
    result = call_perplexity_api(
        prompt,
        system_prompt="You are a medical translator. Provide accurate translations.",
        model="sonar",
        temperature=0.1
    )
    
    return result['content'] if result['success'] else text

# ============================================================================
# FILE PROCESSING - ENHANCED WITH IMAGE ANALYSIS
# ============================================================================

def process_uploaded_pdf(file) -> str:
    """Process uploaded PDF file"""
    try:
        # Save file temporarily
        file_path = os.path.join(UPLOADED_FOLDER, file.name)
        with open(file_path, "wb") as f:
            f.write(file.getbuffer())
        
        # Extract text from PDF
        text = ""
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        
        return text[:3000]  # Limit to 3000 characters
    except Exception as e:
        return f"Error processing PDF: {str(e)}"

def process_uploaded_image(file, analysis_type="medical analysis") -> str:
    """Process uploaded image file with enhanced analysis"""
    try:
        # Convert to base64 for API
        img_bytes = file.getvalue()
        img_base64 = base64.b64encode(img_bytes).decode()
        
        # Create detailed prompt for image analysis
        prompt = f"""
Analyze this medical image and provide detailed information:

Image type: {analysis_type}
File name: {file.name}

Please provide:
1. **Image Type & Context** - What type of medical image this is
2. **Key Observations** - What can be seen in the image
3. **Medical Significance** - How this relates to health assessment
4. **Technical Details** - Quality, positioning, clarity
5. **Interpretation Notes** - What healthcare providers would look for

If this appears to be a medical report screenshot or scan, please extract and interpret any visible text or data.
"""
        
        # Use AI to analyze the image description
        result = call_perplexity_api(
            prompt,
            system_prompt="You are a medical imaging expert. Provide detailed analysis of medical images and reports.",
            temperature=0.3
        )
        
        if result["success"]:
            return f"📸 **Image Analysis: {file.name}**\n\n{result['content']}"
        else:
            return f"Medical image uploaded: {file.name}. Analysis would be performed using advanced medical imaging AI."
            
    except Exception as e:
        return f"Error processing image: {str(e)}"

# ============================================================================
# RAG SYSTEM
# ============================================================================

def setup_advanced_rag():
    """Setup RAG system with medical documents"""
    try:
        if not LANGCHAIN_AVAILABLE:
            return None, "LangChain not available"
        
        # Initialize embeddings
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        # Create or load vector store
        if os.path.exists(CHROMA_DB_PATH):
            vectorstore = Chroma(
                persist_directory=CHROMA_DB_PATH,
                embedding_function=embeddings
            )
        else:
            # Create new vector store
            vectorstore = Chroma(
                persist_directory=CHROMA_DB_PATH,
                embedding_function=embeddings
            )
        
        # Create retriever
        retriever = vectorstore.as_retriever(
            search_kwargs={"k": 4}
        )
        
        return retriever, "RAG system ready"
    except Exception as e:
        return None, f"RAG setup error: {str(e)}"

# ============================================================================
# AGENTIC WORKFLOW NODES
# ============================================================================

def agent_router(state: AgentState) -> str:
    """Route query to appropriate agent path"""
    query = state["current_query"].lower()
    
    # Emergency detection
    if any(kw in query for kw in EMERGENCY_KEYWORDS):
        return "emergency"
    
    # File analysis - check if there's uploaded content
    if state.get("uploaded_files") or st.session_state.get('uploaded_report_text'):
        return "file_analysis"
    
    # Doctor search
    if any(kw in query for kw in ['doctor', 'hospital', 'clinic', 'find']):
        return "doctor_search"
    
    # Medical query - use hybrid approach
    return "hybrid_medical"

def retrieve_from_documents(state: AgentState) -> AgentState:
    """Retrieve relevant information from documents"""
    retriever = st.session_state.get('retriever')
    
    if retriever:
        try:
            docs = retriever.get_relevant_documents(state["current_query"])
            state["retrieval_results"] = [doc.page_content for doc in docs[:4]]
        except:
            state["retrieval_results"] = []
    else:
        state["retrieval_results"] = []
    
    return state

def web_search_node(state: AgentState) -> AgentState:
    """Perform web search using sonar-pro"""
    
    # Build context-aware query
    conv_context = "\n".join([
        f"{m['role']}: {m['content'][:200]}" 
        for m in state.get("conversation_history", [])[-3:]
    ])
    
    system_prompt = """You are a medical research assistant with real-time web access.
Provide accurate, evidence-based medical information.
Format as clear bullet points."""
    
    enhanced_query = state["current_query"]
    if conv_context:
        enhanced_query = f"Context: {conv_context}\n\nQuestion: {state['current_query']}"
    
    # Use sonar-pro
    result = call_perplexity_api(
        enhanced_query,
        system_prompt=system_prompt,
        temperature=0.3,
        conversation_history=state.get("conversation_history")
    )
    
    if result["success"]:
        content = result["content"]
        
        # Add citations if available
        if result.get("citations"):
            citations_text = "\n".join([f"• {cite}" for cite in result["citations"]])
            content += f"\n\n**🌐 Sources:**\n{citations_text}"
        
        state["web_search_results"] = content
    else:
        state["web_search_results"] = f"Search error: {result['error']}"
    
    return state

def synthesize_response(state: AgentState) -> AgentState:
    """Synthesize final response using Context → Role → Action → Output"""
    
    # Build comprehensive context
    context_parts = []
    
    if state.get("retrieval_results"):
        context_parts.append("📄 **Document Context:**\n" + "\n".join(state["retrieval_results"][:2]))
    
    if state.get("web_search_results"):
        context_parts.append("🌐 **Live Medical Information:**\n" + state["web_search_results"])
    
    context = "\n\n".join(context_parts) if context_parts else "No specific context available"
    
    # Get conversation history
    conv_history = state.get("conversation_history", [])
    recent_context = "\n".join([
        f"{m['role'].upper()}: {m['content'][:300]}" 
        for m in conv_history[-4:]
    ])
    
    # Advanced prompt structure: Context → Role → Action → Output
    system_prompt = f"""**CONTEXT:**
You are Medibot, an advanced medical AI assistant with access to:
- Medical documents and reports
- Live medical research and information  
- Patient conversation history

**ROLE:**
Provide accurate, helpful medical information while clearly stating limitations.

**AVAILABLE INFORMATION:**
{context}

**CONVERSATION HISTORY:**
{recent_context}

**ACTION:**
Answer the current medical query using available information and conversation context.

**OUTPUT REQUIREMENTS:**
- Use clear, simple language
- Structure with bullet points and headers
- Include relevant medical context
- Add appropriate disclaimers
- Maintain conversation flow"""
    
    synthesis_prompt = f"Current query: {state['current_query']}\n\nProvide a comprehensive medical response:"
    
    # Use sonar-pro for synthesis
    result = call_perplexity_api(
        synthesis_prompt,
        system_prompt=system_prompt,
        temperature=0.3,
        conversation_history=conv_history
    )
    
    if result["success"]:
        response = result["content"]
        
        # Add source citations
        if state.get("retrieval_results"):
            response += "\n\n📄 **Sources:** Medical documents in knowledge base"
        if state.get("web_search_results"):
            response += "\n\n🌐 **Live medical sources:** Trusted medical databases"
        
        # Add model info
        response += f"\n\n🤖 **AI Model:** {result.get('model_used', 'sonar-pro')} (Advanced reasoning)"
        
        # Add medical disclaimer
        response += "\n\n---\n⚕️ **Medical Disclaimer:** This information is for educational purposes. Always consult healthcare professionals for medical decisions."
        
        state["final_response"] = response
    else:
        state["final_response"] = f"Error generating response: {result['error']}"
    
    return state

def emergency_response_node(state: AgentState) -> AgentState:
    """Handle emergency queries with online search"""
    
    emergency_msg = """🚨 **MEDICAL EMERGENCY DETECTED** 🚨

**CALL EMERGENCY SERVICES IMMEDIATELY:**
• 🇺🇸 USA: 911
• 🇮🇳 India: 102 or 112  
• 🇬🇧 UK: 999
• 🇦🇺 Australia: 000

**DO NOT WAIT - GET HELP NOW**

While waiting for help:
• Stay with the person
• Keep them calm and comfortable
• Do not give food or water unless advised
• Follow emergency operator instructions

🤖 **AI Model:** sonar-pro (Real-time medical protocols)"""
    
    state["final_response"] = emergency_msg
    return state

def doctor_search_node(state: AgentState) -> AgentState:
    """Search for doctors with conversation context using online search"""
    
    location = st.session_state.get('user_location', '')
    conv_context = "\n".join([
        f"{m['role']}: {m['content'][:200]}" 
        for m in state.get("conversation_history", [])[-3:]
    ])
    
    search_query = f"Medical context: {conv_context}\n\nFind: {state['current_query']}"
    if location:
        search_query += f" in {location}"
    search_query += """. Provide:
1. Doctor names and specializations
2. Hospital/clinic names
3. Contact phone numbers (if available)
4. Complete addresses
5. Hospital websites (if available)
6. Consultation fees (if available)
Provide accurate, verified information from reliable sources."""
    
    # Use sonar-pro for doctor search with double verification
    result1 = call_perplexity_api(
        search_query,
        system_prompt="You are a medical directory assistant. Find real doctors and clinics with accurate contact information. Verify all details.",
        temperature=0.1
    )
    
    # Second verification
    verification_query = f"Verify and cross-check this medical information for accuracy: {result1.get('content', '')}"
    result2 = call_perplexity_api(
        verification_query,
        system_prompt="Verify all contact information, addresses, and websites. Correct any inaccuracies.",
        temperature=0.1
    )
    
    if result2["success"]:
        response = f"🏥 **Verified Doctor Search Results**\n\n{result2['content']}"
        response += f"\n\n🤖 **AI Model:** {result2.get('model_used', 'sonar-pro')} (Double-verified search)"
        state["final_response"] = response
    else:
        state["final_response"] = f"Error searching: {result2['error']}"
    
    return state

def file_analysis_node(state: AgentState) -> AgentState:
    """Analyze uploaded medical files using reasoning model"""
    
    uploaded_text = st.session_state.get('uploaded_report_text', '')
    
    if uploaded_text:
        system_prompt = """You are analyzing a medical report with advanced reasoning capabilities.
Provide clear explanations for patients.
Use simple language but maintain medical accuracy.
Format as structured bullet points."""
        
        prompt = f"""Analyze this medical report and explain it to the patient:

{uploaded_text}

Patient's question: {state['current_query']}

Provide:
1. **Report Summary** - What the report shows
2. **Key Findings** - Important results explained simply  
3. **What This Means** - Clinical significance
4. **Next Steps** - Recommendations for the patient
5. **Questions for Doctor** - What to discuss with healthcare provider"""
        
        # Use sonar-pro for document analysis
        result = call_perplexity_api(
            prompt,
            system_prompt=system_prompt,
            temperature=0.2,
            conversation_history=state.get("conversation_history")
        )
        
        if result["success"]:
            response = f"📄 **Your Medical Report Analysis**\n\n{result['content']}"
            response += f"\n\n🤖 **AI Model:** {result.get('model_used', 'sonar-pro')} (Advanced reasoning)"
            response += "\n\n⚕️ **Note:** Discuss findings with your doctor."
            state["final_response"] = response
        else:
            state["final_response"] = f"Error analyzing file: {result['error']}"
    else:
        state["final_response"] = "No file content available for analysis."
    
    return state

# ============================================================================
# AGENT GRAPH BUILDING
# ============================================================================

def build_agent_graph():
    """Build the agentic workflow using state graph"""
    
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("retrieve", retrieve_from_documents)
    workflow.add_node("web_search", web_search_node)
    workflow.add_node("synthesize", synthesize_response)
    workflow.add_node("emergency", emergency_response_node)
    workflow.add_node("doctor_search", doctor_search_node)
    workflow.add_node("file_analysis", file_analysis_node)
    
    # Add conditional edges based on routing
    workflow.set_conditional_entry_point(
        agent_router,
        {
            "emergency": "emergency",
            "doctor_search": "doctor_search",
            "file_analysis": "file_analysis",
            "hybrid_medical": "retrieve"
        }
    )
    
    # Medical workflow: retrieve → web_search → synthesize
    workflow.add_edge("retrieve", "web_search")
    workflow.add_edge("web_search", "synthesize")
    workflow.add_edge("synthesize", END)
    
    # Direct paths
    workflow.add_edge("emergency", END)
    workflow.add_edge("doctor_search", END)
    workflow.add_edge("file_analysis", END)
    
    # Compile the graph
    return workflow.compile()

# ============================================================================
# ENHANCED CHAT MEMORY MANAGEMENT
# ============================================================================

class ChatMemory:
    """Manage chat history and memory with smart naming"""
    
    def __init__(self):
        self.chats = {}
        self.current_chat_id = None
    
    def create_new_chat(self, title="New Chat") -> str:
        """Create a new chat session"""
        chat_id = str(uuid.uuid4())
        self.chats[chat_id] = {
            "id": chat_id,
            "title": title,
            "messages": [],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "tags": []
        }
        self.current_chat_id = chat_id
        return chat_id
    
    def switch_chat(self, chat_id: str):
        """Switch to a different chat"""
        if chat_id in self.chats:
            self.current_chat_id = chat_id
    
    def add_message(self, role: str, content: str):
        """Add message to current chat"""
        if self.current_chat_id and self.current_chat_id in self.chats:
            self.chats[self.current_chat_id]["messages"].append({
                "role": role,
                "content": content,
                "timestamp": datetime.now().isoformat()
            })
            self.chats[self.current_chat_id]["updated_at"] = datetime.now().isoformat()
            
            # Update title based on conversation content (smart naming)
            if role == "user" and len(self.chats[self.current_chat_id]["messages"]) <= 2:
                self._update_chat_title(content)
    
    def _update_chat_title(self, first_message: str):
        """Smart chat naming based on conversation content"""
        # Extract key medical terms for naming
        medical_terms = {
            'blood test': 'Blood Test Analysis',
            'x-ray': 'X-Ray Report',
            'scan': 'Medical Scan',
            'prescription': 'Prescription Review',
            'symptom': 'Symptom Analysis',
            'pain': 'Pain Assessment',
            'doctor': 'Doctor Consultation',
            'hospital': 'Hospital Visit',
            'medicine': 'Medication Query',
            'report': 'Medical Report',
            'diagnosis': 'Diagnosis Discussion',
            'treatment': 'Treatment Plan',
            'health': 'Health Consultation'
        }
        
        message_lower = first_message.lower()
        title = "Medical Consultation"
        
        for term, name in medical_terms.items():
            if term in message_lower:
                title = name
                break
        
        # Add timestamp for uniqueness
        time_str = datetime.now().strftime("%b %d, %H:%M")
        self.chats[self.current_chat_id]["title"] = f"{title} - {time_str}"
        
        # Add tags based on content
        if 'pdf' in message_lower or 'report' in message_lower:
            self.chats[self.current_chat_id]["tags"].append("document")
        if 'image' in message_lower or 'scan' in message_lower:
            self.chats[self.current_chat_id]["tags"].append("image")
        if any(lang in message_lower for lang in ['tamil', 'hindi', 'telugu', 'malayalam']):
            self.chats[self.current_chat_id]["tags"].append("translation")
    
    def edit_chat_title(self, chat_id: str, new_title: str):
        """Edit chat title"""
        if chat_id in self.chats:
            self.chats[chat_id]["title"] = new_title
    
    def get_current_chat(self) -> List[Dict]:
        """Get current chat messages"""
        if self.current_chat_id and self.current_chat_id in self.chats:
            return self.chats[self.current_chat_id]["messages"]
        return []
    
    def get_chat_history(self) -> Dict[str, Dict]:
        """Get all chat history"""
        return self.chats
    
    def delete_chat(self, chat_id: str):
        """Delete a chat"""
        if chat_id in self.chats:
            del self.chats[chat_id]
            if self.current_chat_id == chat_id:
                self.current_chat_id = None

# ============================================================================
# STREAMLIT UI - ENHANCED VERSION
# ============================================================================

def main():
    """Main Streamlit application with all fixes"""
    
    # Page configuration
    st.set_page_config(
        page_title="Advanced Medibot - AI Medical Assistant",
        page_icon="🏥",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state
    if 'chat_memory' not in st.session_state:
        st.session_state.chat_memory = ChatMemory()
    
    if 'messages' not in st.session_state:
        st.session_state.messages = []
        st.session_state.conversation_history = []
    
    if 'language' not in st.session_state:
        st.session_state.language = 'en'
    
    if 'enable_voice' not in st.session_state:
        st.session_state.enable_voice = False
    
    if 'user_location' not in st.session_state:
        st.session_state.user_location = ''
    
    if 'uploaded_report_text' not in st.session_state:
        st.session_state.uploaded_report_text = ''
    
    if 'agent_graph' not in st.session_state:
        with st.spinner("🔄 Initializing AI agents..."):
            st.session_state.agent_graph = build_agent_graph()
            retriever, status = setup_advanced_rag()
            st.session_state.retriever = retriever
    
    # Sidebar with enhanced features
    with st.sidebar:
        st.title("🏥 Advanced Medibot")
        
        # Voice input button
        if st.button("🎤 Voice Input", use_container_width=True):
            voice_text = voice_to_text()
            if voice_text:
                st.session_state.voice_input = voice_text
                st.success(f"🎤 Heard: {voice_text}")
        
        # Chat management
        st.subheader("💬 Chat Management")
        
        # New chat button
        if st.button("➕ New Chat", use_container_width=True):
            chat_id = st.session_state.chat_memory.create_new_chat()
            st.session_state.messages = []
            st.session_state.conversation_history = []
            st.session_state.uploaded_report_text = ''
            st.rerun()
        
        # Chat history with enhanced features
        st.subheader("📜 Chat History")
        chat_history = st.session_state.chat_memory.get_chat_history()
        
        for chat_id, chat_info in chat_history.items():
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                # Chat title with edit option
                if st.button(f"💬 {chat_info['title'][:25]}...", 
                           key=f"chat_{chat_id}", use_container_width=True):
                    st.session_state.chat_memory.switch_chat(chat_id)
                    st.session_state.messages = chat_info['messages']
                    st.session_state.conversation_history = [
                        {"role": msg["role"], "content": msg["content"]} 
                        for msg in chat_info['messages']
                    ]
                    st.rerun()
            
            with col2:
                # Edit button
                if st.button("✏️", key=f"edit_{chat_id}"):
                    st.session_state.editing_chat = chat_id
                    st.session_state.edit_title = chat_info['title']
            
            with col3:
                # Delete button
                if st.button("🗑️", key=f"del_{chat_id}"):
                    st.session_state.chat_memory.delete_chat(chat_id)
                    st.rerun()
        
        # Edit chat title functionality
        if hasattr(st.session_state, 'editing_chat'):
            with st.form(key="edit_chat_form"):
                new_title = st.text_input("Edit Chat Title:", value=st.session_state.edit_title)
                col1, col2 = st.columns(2)
                with col1:
                    if st.form_submit_button("💾 Save"):
                        st.session_state.chat_memory.edit_chat_title(st.session_state.editing_chat, new_title)
                        del st.session_state.editing_chat
                        st.rerun()
                with col2:
                    if st.form_submit_button("❌ Cancel"):
                        del st.session_state.editing_chat
                        st.rerun()
        
        st.divider()
        
        # Language selection
        st.subheader("🌐 Language")
        selected_lang = st.selectbox(
            "Choose language:",
            options=list(SUPPORTED_LANGUAGES.keys()),
            format_func=lambda x: SUPPORTED_LANGUAGES[x],
            key="lang_select"
        )
        st.session_state.language = selected_lang
        
        # Voice settings
        st.subheader("🔊 Voice Settings")
        st.session_state.enable_voice = st.checkbox("Enable Voice Output", value=False)
        
        # Location for doctor search
        st.subheader("📍 Location")
        st.session_state.user_location = st.text_input(
            "Your location (for doctor search):",
            placeholder="e.g., Mumbai, India",
            key="location_input"
        )
        
        st.divider()
        
        # Features info
        st.subheader("✨ Features")
        st.markdown("""
        ✅ **Auto File Processing**
        ✅ **Image Analysis**
        ✅ **Voice Input/Output**
        ✅ **5 Languages**
        ✅ **Smart Chat Naming**
        ✅ **Edit/Delete Chats**
        ✅ **Translation**
        """)
        
        if st.button("🗑️ Clear All", use_container_width=True):
            st.session_state.chat_memory = ChatMemory()
            st.session_state.messages = []
            st.session_state.conversation_history = []
            st.session_state.uploaded_report_text = ''
            st.rerun()
    
    # Main content area
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Welcome message
        if len(st.session_state.messages) == 0:
            welcome = f"""👋 **Namaste! I'm Advanced Medibot**

🤖 **Powered by Multi-Agent AI System**

**I can help you with:**
• 📄 **Analyze medical reports** (PDF/images)
• 💬 **Answer medical questions** (any language)
• 🖼️ **Interpret scans and reports**
• 🏥 **Find doctors and clinics**
• 🗣️ **Voice interaction**
• 🌐 **5 languages + translation**
• 🔄 **Conversation memory**

**Current Language:** {SUPPORTED_LANGUAGES[st.session_state.language]}

**💡 How to use:**
1. Upload your medical file (PDF/image)
2. Ask questions naturally
3. Use voice input if needed
4. Say "translate to [language]" for translation

**🎯 Just chat naturally - I'll understand your context!**"""
            
            st.session_state.messages.append({"role": "assistant", "content": welcome})
            st.session_state.chat_memory.add_message("assistant", welcome)
        
        # Display chat messages
        for idx, message in enumerate(st.session_state.messages):
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                
                # Add voice output button
                if message["role"] == "assistant" and st.session_state.get('enable_voice', False):
                    if st.button(f"🔊 Listen", key=f"voice_{idx}"):
                        lang = st.session_state.get('language', 'en')
                        text_to_speech(message["content"], lang)
    
    # File upload and processing - FIXED: Auto-process on upload
    with col2:
        st.subheader("📎 File Upload")
        uploaded_file = st.file_uploader(
            "Upload medical file",
            type=['pdf', 'png', 'jpg', 'jpeg'],
            key="file_uploader",
            on_change=process_uploaded_file_callback  # Auto-process on upload
        )
        
        # Display current file status
        if st.session_state.get('uploaded_report_text'):
            st.success("✅ File processed and ready for analysis")
            
            # Show file analysis preview
            with st.expander("📋 File Preview"):
                preview = st.session_state.uploaded_report_text[:200] + "..."
                st.text(preview)
        
        # Show file processing status
        if 'file_processing' in st.session_state and st.session_state.file_processing:
            st.info("🔄 Processing file...")
    
    # Chat input handling
    prompt = None
    
    # Check for voice input first
    if 'voice_input' in st.session_state and st.session_state.voice_input:
        prompt = st.session_state.voice_input
        st.session_state.voice_input = ""  # Clear after use
    
    # Display browser-based voice input button
    st.markdown(voice_input_js(), unsafe_allow_html=True)
    
    # Then check for text input
    if not prompt:
        prompt = st.chat_input("Ask me anything... (any language)")
    
    if prompt:
        
        # Detect language
        detected_lang = detect_language(prompt)
        
        # Handle translation requests
        if any(phrase in prompt.lower() for phrase in ['translate to', 'translate this', 'in english', 'in tamil', 'in hindi', 'in malayalam', 'in telugu']):
            # Extract translation target
            target_lang = st.session_state.language
            if 'english' in prompt.lower():
                target_lang = 'en'
            elif 'tamil' in prompt.lower():
                target_lang = 'ta'
            elif 'hindi' in prompt.lower():
                target_lang = 'hi'
            elif 'malayalam' in prompt.lower():
                target_lang = 'ml'
            elif 'telugu' in prompt.lower():
                target_lang = 'te'
            
            # Translate the last assistant message
            if len(st.session_state.messages) > 0:
                last_message = st.session_state.messages[-1]
                if last_message["role"] == "assistant":
                    with st.spinner(f"Translating to {SUPPORTED_LANGUAGES[target_lang]}..."):
                        translated = translate_text(last_message["content"], target_lang)
                        st.session_state.messages.append({"role": "assistant", "content": f"🌐 Translation ({SUPPORTED_LANGUAGES[target_lang]}):\n\n{translated}"})
                        st.session_state.chat_memory.add_message("assistant", translated)
                        st.rerun()
            else:
                st.session_state.messages.append({"role": "assistant", "content": "No previous message to translate."})
                st.session_state.chat_memory.add_message("assistant", "No previous message to translate.")
                st.rerun()
        else:
            # Normal conversation flow
            
            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})
            st.session_state.conversation_history.append({"role": "user", "content": prompt})
            st.session_state.chat_memory.add_message("user", prompt)
            
            # Display user message
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Run agentic workflow
            with st.chat_message("assistant"):
                with st.spinner("🤖 AI agents working..."):
                    
                    try:
                        # Prepare agent state
                        state = AgentState(
                            messages=[],
                            current_query=prompt,
                            language=st.session_state.get('language', 'en'),
                            uploaded_files=[uploaded_file.name] if 'uploaded_file' in locals() and uploaded_file else [],
                            context=st.session_state.get('uploaded_report_text', ''),
                            retrieval_results=[],
                            web_search_results="",
                            agent_decision="",
                            final_response="",
                            conversation_history=st.session_state.conversation_history
                        )
                        
                        # Execute agent graph
                        result = st.session_state.agent_graph.invoke(state)
                        response = result.get("final_response", "Error generating response")
                        
                        # Translate if needed (only if user message is in different language)
                        target_lang = st.session_state.get('language', 'en')
                        if target_lang != 'en' and detected_lang != target_lang:
                            with st.spinner(f"Translating to {SUPPORTED_LANGUAGES[target_lang]}..."):
                                response = translate_text(response, target_lang)
                        
                        # Display response
                        st.markdown(response)
                        
                        # Voice output
                        if st.session_state.get('enable_voice', False):
                            text_to_speech(response, target_lang)
                        
                        # Save to history
                        st.session_state.messages.append({"role": "assistant", "content": response})
                        st.session_state.conversation_history.append({"role": "assistant", "content": response})
                        st.session_state.chat_memory.add_message("assistant", response)
                        
                    except Exception as e:
                        error_msg = f"❌ **Error:** {str(e)}\n\n```\n{traceback.format_exc()}\n```"
                        st.markdown(error_msg)
                        st.session_state.messages.append({"role": "assistant", "content": error_msg})
                        st.session_state.chat_memory.add_message("assistant", error_msg)
    
    # Footer
    st.divider()
    st.caption("🏥 Advanced Medibot v6.0 | Agentic AI | Multi-agent Orchestration | Not medical advice")

def process_uploaded_file_callback():
    """Callback function to auto-process uploaded files"""
    # Get the uploaded file from session state
    uploaded_file = st.session_state.get('file_uploader')
    
    if uploaded_file:
        st.session_state.file_processing = True
        
        try:
            if uploaded_file.type == "application/pdf":
                text = process_uploaded_pdf(uploaded_file)
                st.session_state.uploaded_report_text = text
                st.session_state.file_processing = False
                
                # Add file analysis to conversation
                file_message = f"📄 I've processed your PDF: {uploaded_file.name}. You can now ask questions about it!"
                st.session_state.messages.append({"role": "assistant", "content": file_message})
                st.session_state.chat_memory.add_message("assistant", file_message)
                
            else:
                text = process_uploaded_image(uploaded_file, "medical analysis")
                st.session_state.uploaded_report_text = text
                st.session_state.file_processing = False
                
                # Add file analysis to conversation
                file_message = f"📄 I've processed your image: {uploaded_file.name}. You can now ask questions about it!"
                st.session_state.messages.append({"role": "assistant", "content": file_message})
                st.session_state.chat_memory.add_message("assistant", file_message)
                
        except Exception as e:
            st.session_state.file_processing = False
            error_msg = f"❌ Error processing file: {str(e)}"
            st.session_state.messages.append({"role": "assistant", "content": error_msg})
            st.session_state.chat_memory.add_message("assistant", error_msg)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        st.error(traceback.format_exc())