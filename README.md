# Omi-OpenClaw Framework

A framework for orchestrating AI agents (like OpenClaw) using Omi wearable transcripts. This bridge allows your Omi device to trigger complex, multi-step actions in your workspace via a Strategic AI Agent.

## How it Works

1.  **Omi Transcript**: Omi captures a conversation and sends it to this API.
2.  **Intelligent Gating**: The framework uses Groq (via LangChain) to analyze the transcript and determine if it's "actionable" based on OpenClaw's capabilities.
3.  **Telegram Bridge**: If actionable, a structured summary is sent to a specific Telegram topic, tagging your OpenClaw agent.
4.  **OpenClaw Execution**: OpenClaw receives the message and executes the requested task (e.g., sending an email, researching a topic, updating a CRM).

## Setup Guide

### 1. Prerequisites

-   **Omi Device / App**: To capture conversations.
-   **Groq API Key**: For intelligent gating logic.
-   **Telegram Account**: To act as the bridge between Omi and OpenClaw.
-   **OpenClaw**: Set up and listening to a Telegram topic.

### 2. Environment Variables

Create a `.env` file in the root directory:

```env
TELEGRAM_API_ID=your_api_id
TELEGRAM_API_HASH=your_api_hash
TELEGRAM_PHONE=your_phone_number
TELEGRAM_CHAT_ID=-100xxxxxxxxxx
TELEGRAM_THREAD_ID=xxxx
AGENT_HANDLE=@YourOpenClawAgentHandle
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile
```

### 3. Installation

```bash
pip install -r requirements.txt
```

### 4. Telegram Authentication

Run the authentication script once to create a session:

```bash
python auth_telegram.py
```

### 5. Running the API

```bash
python api.py
```

The API will be available at `http://localhost:8000/conversation`.

## Demo Mode

If you don't have an Omi device yet, you can simulate a conversation:

1.  Start the API: `python api.py`
2.  In a separate terminal, run: `python simulate_demo.py`

This will send a sample transcript to the `/demo-transcript` endpoint, which performs the same gating and Telegram bridging logic.

## Contribution

This is a framework meant to be extended. Feel free to add more gating logic, support for different agents, or new communication channels!
