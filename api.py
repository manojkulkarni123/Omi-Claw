from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import requests
import logging
from telethon import TelegramClient
import asyncio
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Load environment variables
load_dotenv()

class TranscriptRequest(BaseModel):
    transcript_text: str

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration from environment variables
API_ID = int(os.getenv("TELEGRAM_API_ID"))
API_HASH = os.getenv("TELEGRAM_API_HASH")
PHONE = os.getenv("TELEGRAM_PHONE")
TELEGRAM_CHAT_ID = int(os.getenv("TELEGRAM_CHAT_ID"))
TELEGRAM_THREAD_ID = int(os.getenv("TELEGRAM_THREAD_ID"))
AGENT_HANDLE = os.getenv("AGENT_HANDLE")

# Groq Configuration (LangChain)
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

llm = ChatGroq(
    temperature=0,
    model_name=GROQ_MODEL,
    groq_api_key=GROQ_API_KEY
)

# Initialize Telethon client
client = TelegramClient('omi_session', API_ID, API_HASH)

@app.on_event("startup")
async def startup_event():
    """Connect Telethon client on startup."""
    logger.info("Connecting Telethon client...")
    await client.connect()
    if not await client.is_user_authorized():
        logger.error("User not authorized. Please run auth_telegram.py first.")

@app.on_event("shutdown")
async def shutdown_event():
    """Disconnect Telethon client on shutdown."""
    logger.info("Disconnecting Telethon client...")
    await client.disconnect()

async def is_actionable_for_agent(conversation_data: dict) -> bool:
    """Use Groq via LangChain to decide if the conversation requires action."""
    structured = conversation_data.get("structured", {})
    title = structured.get("title", "")
    overview = structured.get("overview", "")
    action_items = structured.get("action_items", [])
    apps_results = conversation_data.get("apps_results", [])

    prompt_template = ChatPromptTemplate.from_messages([
        ("system", "You are an intelligent gatekeeper for a Strategic AI Agent (OpenClaw) that manages a founder's workspace."),
        ("user", """
        Given the following OMI conversation summary, determine if OpenClaw should be triggered.
        
        OpenClaw Capabilities:
        - Communication: Send/draft emails (Gmail), send messages (Telegram, Signal).
        - Research: Perform web searches, competitor analysis, or info retrieval.
        - Productivity: Manage Google Calendar, Drive, Sheets, Docs, and Obsidian.
        - Automation: Set reminders, cron jobs, or automated daily logs.
        
        TRIGGER CRITERIA:
        - YES if the user explicitly asks for an action (e.g., "Email Manoj", "Research X", "Add Z to my tracker").
        - YES if there is a clear implied next step that matches OpenClaw's skills.
        - NO if the conversation is purely social, conversational fluff, or lacks a concrete follow-up.

        CONVERSATION SUMMARY:
        Title: {title}
        Overview: {overview}
        Action Items: {action_items}
        App Results: {apps_results}
        
        Response format:
        ACTIONABLE: [YES/NO]
        REASON: [Brief 1-sentence explanation of why it matches/doesn't match OpenClaw's skills]
        """)
    ])

    chain = prompt_template | llm | StrOutputParser()

    try:
        response_text = await chain.ainvoke({
            "title": title,
            "overview": overview,
            "action_items": action_items,
            "apps_results": apps_results
        })
        
        text = response_text.upper()
        logger.info(f"Groq Gating Response: {text.strip()}")
        return "ACTIONABLE: YES" in text
    except Exception as e:
        logger.error(f"Groq/LangChain error: {str(e)}")
        # Default to True on error so we don't miss important tasks
        return True

def format_summary(conversation_data: dict) -> str:
    """Format the OMI conversation summary for OpenClaw to process."""
    import json
    
    # Extract key fields
    structured = conversation_data.get("structured", {})
    title = structured.get("title", "Untitled")
    overview = structured.get("overview", "")
    category = structured.get("category", "unknown")
    action_items = structured.get("action_items", [])
    apps_results = conversation_data.get("apps_results", [])
    
    # Build message with summary data only
    message = f"📋 OMI: {title}\n"
    message += f"Category: {category}\n\n"
    
    if overview:
        message += f"Overview:\n{overview}\n\n"
    
    # Add action items if present
    if action_items:
        message += "Action Items:\n"
        for item in action_items:
            desc = item.get("description", "")
            if desc:
                message += f"• {desc}\n"
        message += "\n"
    
    # Add apps results if present
    if apps_results:
        message += "Apps Analysis:\n"
        for app in apps_results:
            content = app.get("content", "")
            if content:
                message += f"{content}\n"
        message += "\n"
    
    return message.strip()

async def send_to_telegram(summary: str) -> bool:
    """Send summary from user account to specific topic and tag the agent."""
    try:
        # Tag the agent so it receives a notification and knows to act
        trigger_message = f"{summary}\n\n{AGENT_HANDLE} Execute the above."
        
        logger.info(f"Sending to Telegram chat: {TELEGRAM_CHAT_ID}, thread: {TELEGRAM_THREAD_ID}")
        
        # Send message to specific thread
        await client.send_message(
            TELEGRAM_CHAT_ID,
            trigger_message,
            reply_to=TELEGRAM_THREAD_ID
        )
        
        logger.info("Successfully sent to Telegram from user account")
        return True
            
    except Exception as e:
        logger.error(f"Failed to send to Telegram: {str(e)}")
        return False

async def analyze_raw_transcript(transcript_text: str) -> dict:
    """Use Groq to turn a raw transcript into a structured OMI-style summary."""
    prompt_template = ChatPromptTemplate.from_messages([
        ("system", "You are an AI that extracts intent and structure from conversation transcripts. Return a JSON-like structure."),
        ("user", """
        Analyze the following transcript between a Founder and a Customer/Contact.
        Extract:
        1. A concise title.
        2. A 2-3 sentence overview of the conversation.
        3. A list of specific 'apps_results' (intents like CRM logging, Research, or Email).
        
        TRANSCRIPT:
        {transcript}
        """)
    ])
    
    chain = prompt_template | llm | StrOutputParser()
    
    try:
        response_text = await chain.ainvoke({"transcript": transcript_text})
        # Simulate OMI structure
        return {
            "structured": {
                "title": "Raw Transcript Analysis",
                "overview": response_text,
                "category": "business"
            },
            "apps_results": [{"content": response_text}]
        }
    except Exception as e:
        logger.error(f"Error analyzing raw transcript: {e}")
        return None

@app.post('/demo-transcript')
async def demo_transcript_webhook(request: TranscriptRequest):
    """Demo endpoint that accepts raw transcript text and triggers the OpenClaw flow."""
    logger.info("Received raw transcript for demo simulation.")
    
    # 1. First, use Groq to understand the raw transcript
    simulated_omi_data = await analyze_raw_transcript(request.transcript_text)
    
    if not simulated_omi_data:
        return {"message": "Failed to analyze transcript", "processed": False}
    
    # 2. Now pass it through the standard gating logic
    actionable = await is_actionable_for_agent(simulated_omi_data)
    
    if actionable:
        logger.info("Demo transcript is actionable. Formatting and sending to Telegram...")
        
        # 3. Format and send
        formatted_summary = format_summary(simulated_omi_data)
        success = await send_to_telegram(formatted_summary)
        
        if success:
            return {
                "message": "Demo processed and sent to Telegram!",
                "analysis": simulated_omi_data["structured"]["overview"],
                "processed": True
            }
        else:
            return {"message": "Failed to send to Telegram", "processed": False}
    else:
        logger.info("Demo transcript was not actionable. Skipping.")
        return {
            "message": "Transcript analyzed but not actionable, skipped.",
            "analysis": simulated_omi_data["structured"]["overview"],
            "processed": False
        }

@app.post('/conversation')
async def webhook(transcript: dict, uid: str):
    """Handle incoming conversation summaries from OMI."""
    logger.info(f"Received conversation from UID: {uid}")
    # 1. Check if the conversation requires action
    actionable = await is_actionable_for_agent(transcript)
    
    if actionable:
        logger.info("Conversation is actionable, proceeding to send to Telegram.")
        
        # 2. Format the summary for Telegram
        formatted_summary = format_summary(transcript)
        logger.info(f"Formatted summary:\n{formatted_summary}")
        
        # 3. Send to Telegram from personal account
        success = await send_to_telegram(formatted_summary)
        
        if success:
            return {"message": "Sent to Telegram successfully", "processed": True}
        else:
            return {"message": "Failed to send to Telegram", "processed": False}
    else:
        logger.info("Conversation is NOT actionable for Gmail/Calendar/Tasks. Skipping.")
        return {"message": "Conversation not actionable, skipped", "processed": False}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)

