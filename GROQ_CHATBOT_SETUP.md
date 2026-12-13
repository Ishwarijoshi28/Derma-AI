# Groq AI Chatbot Integration Documentation

## Overview

This document explains the Groq API-powered AI chatbot integration for Derma AI. The chatbot replaces the previous rule-based system with a modern LLM-powered conversational AI that can handle natural language questions, maintain conversation context, and provide detailed skincare and haircare advice.

## Modified Files

1. **app.py**
   - Changed import from `chatbot_engine` to `groq_chatbot`
   - Updated `render_chatbot_panel()` function with modern UI and Groq integration
   - Added conversation memory support via session IDs
   - Implemented error handling for API failures

2. **requirements.txt**
   - Added `groq>=0.5.0` dependency

## Newly Created Files

1. **groq_chatbot.py**
   - Complete Groq API integration
   - Conversation memory management
   - Error handling for various API issues
   - Mock chatbot fallback when API key is not configured

## How the Chatbot Works

### Architecture

The chatbot uses a modular architecture:

1. **GroqChatbot Class**: Main chatbot interface
   - Manages API connections to Groq
   - Handles conversation history per session
   - Provides error handling and fallbacks

2. **Conversation Class**: Manages conversation memory
   - Stores message history (user and assistant messages)
   - Maintains context for follow-up questions
   - Automatically trims old messages to prevent memory bloat

3. **Message Dataclass**: Represents individual messages
   - Stores role (user/assistant/system)
   - Stores content

### System Prompt

The chatbot is configured with a specialized system prompt that:

- Specializes in dermatology, skincare, haircare, beauty, and healthy lifestyle
- Provides scientific explanations for skin/hair conditions
- Includes medical disclaimers for serious conditions
- Handles general knowledge questions naturally
- Maintains a friendly, conversational tone

### Conversation Memory

- Each user session has a unique session ID (based on user ID)
- Conversation history is maintained for follow-up questions
- Last 10 message exchanges are kept (configurable)
- System prompt is always included for context

### Error Handling

The chatbot gracefully handles:

- **Missing API Key**: Returns helpful message to configure API key
- **Invalid API Key**: Returns authentication error message
- **Network Errors**: Returns connection error message
- **Rate Limits**: Returns quota/rate limit message
- **Timeouts**: Returns timeout error message
- **Unexpected Errors**: Returns generic error with details

## Installation Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install the Groq Python SDK along with other project dependencies.

### 2. Set Up Environment Variable

Set the `GROQ_API_KEY` environment variable with your Groq API key:

**Windows (Command Prompt):**
```cmd
set GROQ_API_KEY=your_api_key_here
```

**Windows (PowerShell):**
```powershell
$env:GROQ_API_KEY="your_api_key_here"
```

**Linux/Mac:**
```bash
export GROQ_API_KEY=your_api_key_here
```

**Permanent Setup (Windows):**
1. Right-click " This PC" → Properties → Advanced system settings
2. Environment Variables → New
3. Variable name: `GROQ_API_KEY`
4. Variable value: `your_api_key_here`

**Permanent Setup (Linux/Mac):**
Add to `~/.bashrc` or `~/.zshrc`:
```bash
export GROQ_API_KEY="your_api_key_here"
```

### 3. Get a Groq API Key

1. Visit [console.groq.com](https://console.groq.com)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key and set it as environment variable

## Running the Project

### Start the Application

```bash
streamlit run app.py
```

### Testing the Chatbot

1. Log in to the application
2. The chatbot panel appears in the sidebar
3. Type a question in the chat input
4. The AI will respond with a detailed answer

### Example Questions

**Skincare:**
- "What causes acne and how can I treat it?"
- "What's the difference between niacinamide and retinol?"
- "How should I layer my skincare products?"

**Haircare:**
- "What causes dandruff and how do I treat it?"
- "How can I prevent hair loss?"
- "What's the best routine for oily scalp?"

**General:**
- "What should I eat for healthy skin?"
- "How does stress affect my skin?"
- "Can you explain what SPF means?"

**Programming/General Knowledge:**
- "How do I write a Python function?"
- "What's the capital of France?"

## Replacing the Groq API Key

If you need to change your API key:

1. Update the environment variable with the new key
2. Restart the Streamlit application
3. The chatbot will automatically use the new key

## Features

### Modern Chat UI

- **Chat Bubbles**: Distinct styling for user (gradient) and assistant (white) messages
- **Typing Indicator**: Shows "Thinking..." while AI generates response
- **Auto-scroll**: Chat automatically scrolls to latest messages
- **Clear Chat**: Button to clear conversation history
- **Session Display**: Shows current session ID

### Conversation Features

- **Context Awareness**: Remembers previous messages in conversation
- **Follow-up Questions**: Understands references to previous topics
- **Profile Integration**: Uses user profile data for personalized responses
- **Scan Integration**: Incorporates latest scan results when available

### Mobile-Friendly

- Responsive design works on all screen sizes
- Touch-friendly chat input
- Optimized for mobile browsers

## Troubleshooting

### Chatbot Not Responding

**Problem**: Chatbot shows error or doesn't respond

**Solutions**:
1. Check if `GROQ_API_KEY` environment variable is set
2. Verify the API key is valid
3. Check internet connection
4. Restart the application

### API Key Errors

**Problem**: "API key not configured" message

**Solution**:
1. Set the `GROQ_API_KEY` environment variable
2. Restart the Streamlit application

### Rate Limit Errors

**Problem**: "Too many requests" message

**Solution**:
1. Wait a moment and try again
2. Consider upgrading your Groq plan for higher limits

### Network Errors

**Problem**: "Connection error" message

**Solution**:
1. Check internet connection
2. Verify firewall settings
3. Try again later

## Model Information

The chatbot uses **Qwen 3.6 27B** model from Groq by default:

- **Default Model ID**: `qwen/qwen3.6-27b`
- **Capabilities**: Advanced reasoning, natural language understanding
- **Speed**: Fast inference via Groq's optimized infrastructure

### Model Configuration

The model can be configured via the `GROQ_MODEL` environment variable:

**Valid Groq Models (check your Groq console for current availability):**
- `qwen/qwen3.6-27b` (recommended, tested and working)
- `openai/gpt-oss-20b` (alternative model)
- `openai/gpt-oss-120b` (larger model if available)
- `allam-2-7b` (smaller model)

**Deprecated Models (DO NOT USE):**
- `mixtral-8x7b-32768` (decommissioned)
- `llama-3.3-70b-versatile` (does not exist)
- `llama3-70b-8192` (not available in current account)
- `llama3-8b-8192` (not available in current account)
- `llama-3.1-8b-instant` (not available in current account)
- `gemma2-9b-it` (not available in current account)

The application automatically validates the model and rejects deprecated models. If a deprecated model is configured, it will automatically fall back to `qwen/qwen3.6-27b`.

## API Configuration

The chatbot uses the following default parameters:

- **Temperature**: 0.7 (balanced creativity and accuracy)
- **Max Tokens**: 1024 (response length limit)
- **Top P**: 0.9 (nucleus sampling)

These can be modified in `groq_chatbot.py` if needed.

## Security Considerations

- **API Key**: Never hardcode API keys in code
- **Environment Variables**: Use environment variables for sensitive data
- **Session Isolation**: Each user session has isolated conversation history
- **No Data Persistence**: Conversation history is not stored in database

## Performance

- **Response Time**: Typically 1-3 seconds per message
- **Memory Usage**: Minimal (last 10 exchanges only)
- **Scalability**: Handles multiple concurrent users via session isolation

## Future Enhancements

Potential improvements for future versions:

1. **Streaming Responses**: Show responses as they're generated
2. **Voice Input**: Add speech-to-text for mobile users
3. **Image Analysis**: Integrate with scan images for visual Q&A
4. **Multi-language**: Support for multiple languages
5. **Citations**: Add source citations for medical information

## Support

For issues or questions:

1. Check this documentation first
2. Review Groq API documentation at [console.groq.com/docs](https://console.groq.com/docs)
3. Check the application logs for detailed error messages
4. Contact support if issues persist

## License

This chatbot integration is part of the Derma AI project. The Groq SDK is licensed under its own terms.
