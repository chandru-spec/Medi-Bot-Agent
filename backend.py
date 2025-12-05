"""
MediBot Backend API
FastAPI implementation of the MediBot functionality
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
import os
import uuid
import json
import base64
from datetime import datetime
import requests
import speech_recognition as sr
import pyttsx3
import time
import re
from io import BytesIO
from PIL import Image
import PyPDF2
import pytesseract
import cv2
import numpy as np

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = FastAPI(title="MediBot API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
PERPLEXITY_API_KEY = os.getenv("PERPLEXITY_API_KEY", "")
SUPPORTED_LANGUAGES = {
    'en': 'English',
    'ta': 'Tamil (தமிழ்)',
    'ml': 'Malayalam (മലയാളം)',
    'te': 'Telugu (తెలుగు)',
    'hi': 'Hindi (हिन्दी)'
}

# In-memory storage (in production, use database)
chat_sessions = {}
uploaded_files = {}

# Pydantic models
class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: Optional[str] = None

class ChatSession(BaseModel):
    id: str
    title: str
    messages: List[ChatMessage]
    created_at: str
    updated_at: str
    tags: List[str] = []

class SendMessageRequest(BaseModel):
    message: str
    chat_id: Optional[str] = None
    language: str = 'en'
    enable_voice: bool = False
    location: str = ''

class SettingsUpdate(BaseModel):
    language: str = 'en'
    enable_voice: bool = False
    location: str = ''

# Perplexity API functions
def call_perplexity_api(prompt: str, system_prompt: str = "", temperature: float = 0.2,
                        conversation_history: List[Dict] = None, model: str = "sonar-pro") -> dict:
    """Call Perplexity API"""
    if not PERPLEXITY_API_KEY:
        return {"success": False, "content": "", "error": "API key missing"}

    try:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        if conversation_history:
            filtered_history = []
            last_role = None
            for msg in conversation_history[-6:]:
                role = msg.get("role", "user")
                content = msg.get("content", "")[:400]
                if role in ["user", "assistant"] and role != last_role and content.strip():
                    filtered_history.append({"role": role, "content": content})
                    last_role = role
            messages.extend(filtered_history)

        if messages and messages[-1]["role"] == "user":
            messages[-1]["content"] += f"\n\nFollow-up: {prompt}"
        else:
            messages.append({"role": "user", "content": prompt})

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": 2000
        }

        headers = {"Authorization": f"Bearer {PERPLEXITY_API_KEY}", "Content-Type": "application/json"}
        response = requests.post("https://api.perplexity.ai/chat/completions", headers=headers, json=payload, timeout=60)

        if response.status_code == 200:
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            content = re.sub(r'\[\d+\]', '', content)
            content = re.sub(r'\d+$', '', content).strip()

            citations = data.get("citations", [])
            return {
                "success": True,
                "content": content,
                "citations": citations[:3] if citations else [],
                "error": None,
                "model_used": model
            }
        else:
            return {"success": False, "content": "", "error": f"API Error {response.status_code}"}

    except Exception as e:
        return {"success": False, "content": "", "error": f"Error: {str(e)}"}

def translate_text(text: str, target_lang: str) -> str:
    """Translate text using Perplexity API"""
    if target_lang == 'en':
        return text

    lang_names = {'ta': 'Tamil', 'ml': 'Malayalam', 'te': 'Telugu', 'hi': 'Hindi'}
    prompt = f"Translate the following medical text to {lang_names[target_lang]}. Keep medical terms accurate:\n\n{text}"

    result = call_perplexity_api(prompt, system_prompt="You are a medical translator.", model="sonar", temperature=0.1)
    return result['content'] if result['success'] else text

def process_uploaded_pdf(file_content: bytes, filename: str) -> str:
    """Process uploaded PDF file and extract text"""
    try:
        pdf_reader = PyPDF2.PdfReader(BytesIO(file_content))
        text = ""
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text[:5000] if text.strip() else "Could not extract text from PDF"
    except Exception as e:
        return f"Error processing PDF: {str(e)}"

def process_uploaded_image(file_content: bytes, filename: str) -> str:
    """Process uploaded image using OCR to extract text"""
    try:
        # Convert bytes to numpy array for OpenCV
        nparr = np.frombuffer(file_content, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            return "Could not read the image file."
        
        # Preprocess image for better OCR
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply adaptive thresholding for better text detection
        gray = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
        
        # Denoise
        gray = cv2.medianBlur(gray, 1)
        
        # Convert back to PIL Image for pytesseract
        pil_image = Image.fromarray(gray)
        
        # Extract text using OCR with multiple configs for better accuracy
        custom_config = r'--oem 3 --psm 6'
        extracted_text = pytesseract.image_to_string(pil_image, config=custom_config)
        
        # Also try with original image
        original_pil = Image.open(BytesIO(file_content))
        original_text = pytesseract.image_to_string(original_pil, config=custom_config)
        
        # Use the one with more content
        if len(original_text.strip()) > len(extracted_text.strip()):
            extracted_text = original_text
        
        # Clean up the text
        extracted_text = extracted_text.strip()
        
        if extracted_text and len(extracted_text) > 20:
            return extracted_text[:5000]
        else:
            return f"Could not extract clear text from the image. The image may be a scan, X-ray, or have low text visibility. Extracted: {extracted_text[:200] if extracted_text else 'No text found'}"
            
    except Exception as e:
        return f"Error processing image with OCR: {str(e)}. Please ensure the image is clear and contains readable text."

def analyze_medical_document(extracted_text: str, filename: str, user_question: str, language: str = 'en') -> str:
    """Analyze extracted medical document content using AI"""
    
    system_prompt = """You are an expert medical document analyst. Your job is to help patients understand their medical reports, lab results, and health documents.

**YOUR ROLE:**
• Analyze medical documents thoroughly and explain in simple terms
• Identify all test values, parameters, and findings
• Explain what each value means and whether it's normal, high, or low
• Highlight any concerning values that need attention
• Provide context about what conditions these tests check for
• Give practical health recommendations based on findings

**RESPONSE FORMAT:**
• Use **bold** for important values and terms
• Use bullet points for lists
• Structure with clear sections
• Highlight abnormal values with ⚠️
• Keep explanations simple and patient-friendly

**DO NOT:**
• Use markdown headings with # symbols
• Provide definitive diagnoses
• Replace professional medical advice"""

    prompt = f"""**Medical Document Analysis Request**

**File:** {filename}

**Document Content:**
{extracted_text[:4000]}

**User's Question:** {user_question}

Please provide a comprehensive analysis of this medical document:

1. **Document Overview** - What type of report is this?
2. **Key Findings** - List all important values and results
3. **Interpretation** - What do these values mean? Are they normal?
4. **Health Implications** - What does this suggest about the patient's health?
5. **Recommendations** - What should the patient discuss with their doctor?
6. **Answer the User's Question** - Address their specific query

Remember to explain medical terms in simple language that patients can understand."""

    result = call_perplexity_api(prompt, system_prompt=system_prompt, temperature=0.3)
    
    if result['success']:
        response = result['content']
        response += "\n\n---\n⚕️ **Important:** This analysis is for educational purposes. Please consult your healthcare provider to discuss these results and get proper medical advice."
        return response
    else:
        return f"I couldn't fully analyze the document. Here's what I extracted:\n\n{extracted_text[:1000]}\n\nPlease ask specific questions about any values or findings you'd like me to explain."

# Voice functions
def text_to_speech(text: str, language: str = 'en') -> str:
    """Convert text to speech and return audio data"""
    try:
        engine = pyttsx3.init()
        voices = engine.getProperty('voices')

        if language == 'en':
            for voice in voices:
                if 'english' in voice.name.lower():
                    engine.setProperty('voice', voice.id)
                    break
        else:
            engine.setProperty('voice', voices[0].id)

        engine.setProperty('rate', 150)
        engine.setProperty('volume', 0.9)

        temp_file = f"temp_speech_{int(time.time())}.mp3"
        engine.save_to_file(text, temp_file)
        engine.runAndWait()

        if os.path.exists(temp_file):
            with open(temp_file, 'rb') as f:
                audio_data = base64.b64encode(f.read()).decode()
            os.remove(temp_file)
            return audio_data

        return ""
    except Exception as e:
        return ""

# API endpoints
@app.get("/")
async def root():
    return {"message": "MediBot API", "version": "1.0.0"}

@app.post("/api/chat/new")
async def create_new_chat():
    """Create a new chat session"""
    chat_id = str(uuid.uuid4())
    chat_sessions[chat_id] = {
        "id": chat_id,
        "title": f"Medical Consultation - {datetime.now().strftime('%b %d, %H:%M')}",
        "messages": [],
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "tags": []
    }
    return {"chat_id": chat_id, "chat": chat_sessions[chat_id]}

@app.get("/api/chats")
async def get_chat_history():
    """Get all chat sessions"""
    return {"chats": list(chat_sessions.values())}

@app.get("/api/chat/{chat_id}")
async def get_chat(chat_id: str):
    """Get a specific chat session"""
    if chat_id not in chat_sessions:
        raise HTTPException(status_code=404, detail="Chat not found")
    return {"chat": chat_sessions[chat_id]}

@app.delete("/api/chat/{chat_id}")
async def delete_chat(chat_id: str):
    """Delete a chat session"""
    # Just delete if exists, don't error if not found
    if chat_id in chat_sessions:
        del chat_sessions[chat_id]
    # Also remove uploaded files for this chat
    if chat_id in uploaded_files:
        del uploaded_files[chat_id]
    return {"message": "Chat deleted"}

@app.put("/api/chat/{chat_id}/title")
async def update_chat_title(chat_id: str, title: str):
    """Update chat title"""
    if chat_id not in chat_sessions:
        raise HTTPException(status_code=404, detail="Chat not found")
    chat_sessions[chat_id]["title"] = title
    chat_sessions[chat_id]["updated_at"] = datetime.now().isoformat()
    return {"message": "Title updated"}

@app.post("/api/chat/{chat_id}/message")
async def send_message(chat_id: str, request: SendMessageRequest):
    """Send a message to a chat"""
    # Auto-create chat session if it doesn't exist (for old chats from localStorage)
    if chat_id not in chat_sessions:
        chat_sessions[chat_id] = {
            "id": chat_id,
            "title": f"Continued Chat - {datetime.now().strftime('%b %d, %H:%M')}",
            "messages": [],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "tags": []
        }

    # Add user message
    user_message = ChatMessage(
        role="user",
        content=request.message,
        timestamp=datetime.now().isoformat()
    )
    chat_sessions[chat_id]["messages"].append(user_message.dict())
    chat_sessions[chat_id]["updated_at"] = datetime.now().isoformat()

    # Prepare conversation history (include more messages for better context)
    conversation_history = [
        {"role": msg["role"], "content": msg["content"]}
        for msg in chat_sessions[chat_id]["messages"][-10:]
    ]

    # Get uploaded file content if any
    uploaded_data = uploaded_files.get(chat_id, {})
    uploaded_content = ""
    has_uploaded_file = False
    
    if isinstance(uploaded_data, dict) and uploaded_data.get('content'):
        has_uploaded_file = True
        file_content = uploaded_data.get('content', '')[:4000]
        filename = uploaded_data.get('filename', 'Unknown')
        uploaded_content = f"""
**PATIENT'S UPLOADED MEDICAL REPORT:**
File: {filename}
---
{file_content}
---
"""
    elif uploaded_data and isinstance(uploaded_data, str):
        has_uploaded_file = True
        uploaded_content = f"**Patient's Medical Document:**\n{uploaded_data[:4000]}"

    # Build location context - make it prominent
    location_context = ""
    location_instruction = ""
    if request.location and request.location.strip():
        location_context = f"**USER'S LOCATION: {request.location}**"
        location_instruction = f"""
**CRITICAL - USER LOCATION FOR DOCTOR SEARCH:**
The user's location is: **{request.location}**
When they ask for doctors, hospitals, clinics, or medical facilities:
1. ALWAYS use their location: {request.location}
2. Search for REAL hospitals and doctors in {request.location}
3. Provide specific names like "Apollo Hospital {request.location}", "Fortis Hospital {request.location}", etc.
4. Include actual addresses and Google Maps links
5. NEVER say you don't know their location - they have provided it: {request.location}
"""

    # Build context instruction for uploaded files
    file_context_instruction = ""
    if has_uploaded_file:
        file_context_instruction = """
**CRITICAL - UPLOADED MEDICAL REPORT CONTEXT:**
The patient has uploaded a medical report. You MUST:
1. Always refer to their specific report when answering questions
2. Use the actual values and findings from THEIR report
3. Give personalized advice based on THEIR specific condition
4. When they ask follow-up questions (like "how to treat this", "what should I do"), answer based on the condition shown in THEIR uploaded report
5. Reference specific values from their report in your answers
"""

    # Build system prompt
    system_prompt = f"""You are Medibot, a specialized medical AI assistant. You ONLY answer medical and health-related questions.

{location_context}
{location_instruction}
{file_context_instruction}

**IMPORTANT RULES:**
1. If a question is NOT related to medical topics, health, wellness, symptoms, diseases, medications, treatments, or healthcare, politely decline and remind the user you are a medical assistant.
2. For non-medical questions, respond: "I'm Medibot, your medical assistant. I can only help with health and medical-related questions."
3. DO NOT use markdown headings with # symbols. Instead, use **bold text** for section titles.
4. When the user has uploaded a medical report, ALWAYS answer based on that report's findings.
5. When user asks for doctors/hospitals, ALWAYS use their provided location if available.

**RESPONSE FORMAT:**
• Use **bold text** for section titles and important terms (NOT # headings)
• Use bullet points (•) for listing symptoms, treatments, or steps
• Use numbered lists (1. 2. 3.) for sequential instructions
• Keep responses clean and readable
• Highlight critical warnings with ⚠️

**DOCTOR/HOSPITAL SEARCH:**
When users ask for doctors, specialists, hospitals, or clinics:
• USE THE USER'S LOCATION: {request.location if request.location else 'Not provided'}
• Search for REAL healthcare facilities in their location
• Provide actual names, addresses, and contact information
• Include Google Maps links in this format: https://www.google.com/maps/search/[hospital+name+city]
• List at least 3-5 options when possible

{uploaded_content}

Remember: Always include appropriate medical disclaimers and recommend consulting healthcare professionals for serious concerns."""

    # Call Perplexity API
    result = call_perplexity_api(
        request.message,
        system_prompt=system_prompt,
        temperature=0.3,
        conversation_history=conversation_history
    )

    if result["success"]:
        response_content = result["content"]

        # Translate if needed
        if request.language != 'en':
            response_content = translate_text(response_content, request.language)

        # Add sources and disclaimer
        response_content += "\n\n---\n⚕️ **Medical Disclaimer:** This information is for educational purposes. Always consult healthcare professionals."

        # Generate voice audio if requested
        audio_data = ""
        if request.enable_voice:
            audio_data = text_to_speech(response_content, request.language)

        # Add assistant message
        assistant_message = ChatMessage(
            role="assistant",
            content=response_content,
            timestamp=datetime.now().isoformat()
        )
        chat_sessions[chat_id]["messages"].append(assistant_message.dict())

        return {
            "response": response_content,
            "audio": audio_data,
            "citations": result.get("citations", [])
        }
    else:
        error_msg = f"Error: {result['error']}"
        assistant_message = ChatMessage(
            role="assistant",
            content=error_msg,
            timestamp=datetime.now().isoformat()
        )
        chat_sessions[chat_id]["messages"].append(assistant_message.dict())
        return {"response": error_msg, "audio": "", "citations": []}

@app.post("/api/upload/{chat_id}")
async def upload_file(chat_id: str, file: UploadFile = File(...), question: str = Form(""), language: str = Form("en")):
    """Upload and process a medical file with analysis (PDF or Image with OCR)"""
    # Auto-create chat session if it doesn't exist
    if chat_id not in chat_sessions:
        chat_sessions[chat_id] = {
            "id": chat_id,
            "title": f"Medical Report - {datetime.now().strftime('%b %d, %H:%M')}",
            "messages": [],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "tags": []
        }

    try:
        file_content = await file.read()
        filename = file.filename
        
        # Default question if none provided
        if not question:
            question = "Please analyze this medical document and explain all the details, values, and what they mean for the patient's health."

        # Extract content based on file type
        if file.content_type == "application/pdf":
            extracted_text = process_uploaded_pdf(file_content, filename)
        elif file.content_type.startswith("image/"):
            extracted_text = process_uploaded_image(file_content, filename)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type. Please upload PDF or image files.")

        # Store extracted content for future questions
        uploaded_files[chat_id] = {
            "filename": filename,
            "content": extracted_text,
            "file_type": file.content_type
        }

        # Analyze the document
        if extracted_text and not extracted_text.startswith("Error") and not extracted_text.startswith("Could not"):
            # We have text extracted - analyze it
            analysis = analyze_medical_document(extracted_text, filename, question, language)
        elif file.content_type.startswith("image/") and (extracted_text.startswith("Could not") or extracted_text.startswith("Error")):
            # OCR failed - likely a scan or unclear image
            analysis = f"""📷 **Image Uploaded:** {filename}

I tried to read the text from your image but couldn't extract it clearly. This might be because:
• The image is a medical scan (X-ray, MRI, CT) without text
• The image quality or resolution is low
• The text is handwritten or unclear

**How I can still help:**
Please describe or type what you see in the image:
• Any test names and values (e.g., "Hemoglobin: 12.5 g/dL")
• Doctor's notes or observations
• Medication names and dosages

Once you share the details, I'll explain everything in simple terms!"""
        else:
            analysis = f"I received your file: {filename}. Please share any visible text or values from the document, and I'll help explain them."

        # Add to chat history
        assistant_message = ChatMessage(
            role="assistant",
            content=analysis,
            timestamp=datetime.now().isoformat()
        )
        chat_sessions[chat_id]["messages"].append(assistant_message.dict())

        return {
            "message": "File processed successfully",
            "analysis": analysis,
            "content": extracted_text[:500] if extracted_text else ""
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.post("/api/voice/recognize")
async def recognize_voice(audio_data: str):
    """Convert voice audio to text"""
    try:
        # Decode base64 audio data
        audio_bytes = base64.b64decode(audio_data)

        # Save temporarily
        temp_file = f"temp_audio_{int(time.time())}.wav"
        with open(temp_file, 'wb') as f:
            f.write(audio_bytes)

        # Recognize speech
        recognizer = sr.Recognizer()
        with sr.AudioFile(temp_file) as source:
            audio = recognizer.record(source)
            text = recognizer.recognize_google(audio)

        # Clean up
        os.remove(temp_file)

        return {"text": text}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Voice recognition error: {str(e)}")

@app.get("/api/languages")
async def get_supported_languages():
    """Get supported languages"""
    return {"languages": SUPPORTED_LANGUAGES}

@app.post("/api/translate")
async def translate_message(text: str, target_lang: str):
    """Translate text"""
    translated = translate_text(text, target_lang)
    return {"translated_text": translated}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)