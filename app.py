from flask import Flask, request, jsonify, render_template_string
import requests
import os
import logging
import json
import sys
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Configuration
DEVSTRAL_API_KEY = os.getenv("DEVSTRAL_API_KEY", "")
DEVSTRAL_API_URL = os.getenv("DEVSTRAL_API_URL", "https://openrouter.ai/api/v1/chat/completions")
DEVSTRAL_MODEL = os.getenv("DEVSTRAL_MODEL", "mistralai/devstral-2512:free")
MINIMAX_MODEL = os.getenv("MINIMAX_MODEL", "minimax-m2:cloud")  # Local Ollama model name
MINIMAX_API_URL = os.getenv("MINIMAX_API_URL", "http://localhost:11434/api/generate")
DEBUG_MODE = os.getenv("DEBUG_MODE", "False").lower() == "true"

# Request timeout
TIMEOUT = 30

class APIError(Exception):
    """Custom exception for API errors"""
    pass

def call_minimax(user_message: str) -> dict:
    """
    Call local MiniMax (Ollama) instance for completely free inference.
    Returns: {'status': 'success'|'error', 'data': response_text, 'timestamp': timestamp}
    """
    logger.info(f"[MINIMAX] Processing message: {user_message[:100]}...")

    try:
        if DEBUG_MODE:
            return {
                'status': 'success',
                'data': f"[DEMO] MiniMax Echo: {user_message}",
                'timestamp': datetime.now().isoformat(),
                'model': MINIMAX_MODEL
            }

        payload = {
            "model": MINIMAX_MODEL,
            "prompt": user_message,
            "stream": False,
            "options": {
                "temperature": 0.7
            }
        }

        logger.info(f"[MINIMAX] Calling Ollama at {MINIMAX_API_URL} with model {MINIMAX_MODEL}")

        response = requests.post(
            MINIMAX_API_URL,
            json=payload,
            timeout=TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        if isinstance(data, dict) and data.get("error"):
            error_msg = data.get("error")
            logger.error(f"[MINIMAX] API Error: {error_msg}")
            raise APIError(f"MiniMax Error: {error_msg}")

        # Ollama may return either "response" or accumulate text in "data"
        result_text = ""
        if isinstance(data, dict):
            result_text = data.get("response", "") or data.get("data", "")

        if not result_text:
            logger.error(f"[MINIMAX] Unexpected response payload: {json.dumps(data)[:200]}")
            raise APIError("No response from local MiniMax (Ollama)")

        logger.info(f"[MINIMAX] Success: {result_text[:100]}...")

        return {
            'status': 'success',
            'data': result_text.strip(),
            'timestamp': datetime.now().isoformat(),
            'model': MINIMAX_MODEL
        }

    except requests.exceptions.RequestException as e:
        logger.error(f"[MINIMAX] Request error: {str(e)}")
        raise APIError(
            "Failed to contact local MiniMax (Ollama). "
            "Ensure 'ollama serve' is running and reachable at MINIMAX_API_URL."
        )
    except Exception as e:
        logger.error(f"[MINIMAX] Error: {str(e)}")
        raise APIError(f"MiniMax processing error: {str(e)}")


def call_devstral(user_message: str) -> dict:
    """
    Call Devstral API via OpenRouter.
    Returns: {'status': 'success'|'error', 'data': response_text, 'timestamp': timestamp}
    """
    logger.info(f"[DEVSTRAL] Processing message: {user_message[:100]}...")
    
    try:
        if not DEVSTRAL_API_KEY:
            if DEBUG_MODE:
                return {
                    'status': 'success',
                    'data': f"[DEMO] Devstral Echo: {user_message}",
                    'timestamp': datetime.now().isoformat(),
                    'model': 'devstral-demo'
                }
            raise APIError("Devstral API key not configured")

        headers = {
            "Authorization": f"Bearer {DEVSTRAL_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:5000",
            "X-Title": "MiniMax-Devstral-Gateway"
        }
        
        # OpenRouter API format (compatible with OpenAI format)
        payload = {
            "model": DEVSTRAL_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            "max_tokens": 2000,
            "temperature": 0.7,
            "route": "fallback"
        }

        logger.info(f"[DEVSTRAL] Calling {DEVSTRAL_MODEL} at {DEVSTRAL_API_URL}")
        
        response = requests.post(
            DEVSTRAL_API_URL,
            json=payload,
            headers=headers,
            timeout=TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        # Extract text from OpenRouter response
        if "error" in data:
            error_msg = data["error"].get("message", "Unknown error")
            logger.error(f"[DEVSTRAL] API Error: {error_msg}")
            raise APIError(f"Devstral Error: {error_msg}")
        
        result_text = ""
        if "choices" in data and len(data["choices"]) > 0:
            result_text = data["choices"][0].get("message", {}).get("content", "")
        
        if not result_text:
            raise APIError("No response from Devstral API")
        
        logger.info(f"[DEVSTRAL] Success: {result_text[:100]}...")

        return {
            'status': 'success',
            'data': result_text,
            'timestamp': datetime.now().isoformat(),
            'model': DEVSTRAL_MODEL
        }

    except requests.exceptions.RequestException as e:
        logger.error(f"[DEVSTRAL] Request error: {str(e)}")
        raise APIError(f"Devstral API request failed: {str(e)}")
    except Exception as e:
        logger.error(f"[DEVSTRAL] Error: {str(e)}")
        raise APIError(f"Devstral processing error: {str(e)}")


def chain_models(user_message: str) -> dict:
    """
    Chain MiniMax output to Devstral with detailed tracking.
    Returns: {'status': 'success'|'error', 'data': final_output, 'intermediate': hf_output, 'timestamp': timestamp}
    """
    logger.info("[CHAIN] Starting model chain...")
    
    try:
        # Step 1: Call MiniMax
        hf_result = call_minimax(user_message)
        if hf_result['status'] != 'success':
            raise APIError("MiniMax failed in chain")

        hf_output = hf_result['data']
        logger.info(f"[CHAIN] MiniMax complete, passing to Devstral...")

        # Step 2: Call Devstral with MiniMax output
        devstral_result = call_devstral(hf_output)
        if devstral_result['status'] != 'success':
            raise APIError("Devstral failed in chain")

        final_output = devstral_result['data']
        logger.info(f"[CHAIN] Complete!")

        return {
            'status': 'success',
            'data': final_output,
            'intermediate': hf_output,
            'timestamp': datetime.now().isoformat(),
            'chain': ['minimax', 'devstral']
        }

    except Exception as e:
        logger.error(f"[CHAIN] Error: {str(e)}")
        return {
            'status': 'error',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }


# Modern, responsive HTML/CSS/JS UI
HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MiniMax + Devstral AI Gateway</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
            background-attachment: fixed;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
            position: relative;
            overflow-x: hidden;
        }

        /* Animated background particles */
        body::before {
            content: '';
            position: fixed;
            width: 200%;
            height: 200%;
            top: -50%;
            left: -50%;
            z-index: 0;
            background-image: 
                radial-gradient(circle at 20% 50%, rgba(120, 119, 198, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 80% 80%, rgba(138, 43, 226, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 40% 20%, rgba(72, 61, 139, 0.1) 0%, transparent 50%);
            animation: drift 20s infinite alternate ease-in-out;
        }

        @keyframes drift {
            0% { transform: translate(0, 0) rotate(0deg); }
            100% { transform: translate(50px, 50px) rotate(5deg); }
        }

        .container {
            background: rgba(255, 255, 255, 0.98);
            backdrop-filter: blur(20px);
            border-radius: 24px;
            box-shadow: 
                0 20px 60px rgba(0, 0, 0, 0.5),
                0 0 100px rgba(120, 119, 198, 0.2),
                inset 0 1px 0 rgba(255, 255, 255, 0.8);
            max-width: 1000px;
            width: 100%;
            overflow: hidden;
            position: relative;
            z-index: 1;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }

        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px 30px;
            text-align: center;
            position: relative;
            overflow: hidden;
        }

        .header::before {
            content: '';
            position: absolute;
            top: -50%;
            left: -50%;
            width: 200%;
            height: 200%;
            background: radial-gradient(circle, rgba(255,255,255,0.1) 1px, transparent 1px);
            background-size: 50px 50px;
            animation: headerPattern 20s linear infinite;
        }

        @keyframes headerPattern {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .header-content {
            position: relative;
            z-index: 1;
        }

        .header h1 {
            font-size: 36px;
            margin-bottom: 12px;
            font-weight: 800;
            letter-spacing: -0.5px;
            text-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 15px;
        }

        .header-icon {
            font-size: 42px;
            animation: float 3s ease-in-out infinite;
        }

        @keyframes float {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-10px); }
        }

        .header p {
            opacity: 0.95;
            font-size: 15px;
            font-weight: 400;
        }

        .status-bar {
            display: flex;
            justify-content: center;
            gap: 20px;
            margin-top: 20px;
            flex-wrap: wrap;
        }

        .status-badge {
            background: rgba(255, 255, 255, 0.2);
            backdrop-filter: blur(10px);
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 6px;
        }

        .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #4ade80;
            box-shadow: 0 0 10px #4ade80;
            animation: pulse-dot 2s infinite;
        }

        @keyframes pulse-dot {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }

        .content {
            padding: 40px;
            background: linear-gradient(to bottom, #ffffff 0%, #f8f9ff 100%);
        }

        .control-panel {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 30px;
        }

        .control-group {
            display: flex;
            flex-direction: column;
        }

        .control-group label {
            font-size: 13px;
            font-weight: 700;
            color: #4a5568;
            margin-bottom: 10px;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            display: flex;
            align-items: center;
            gap: 6px;
        }

        .label-icon {
            font-size: 16px;
        }

        .control-group select {
            padding: 14px 16px;
            border: 2px solid #e2e8f0;
            border-radius: 12px;
            font-size: 14px;
            background: white;
            cursor: pointer;
            transition: all 0.3s ease;
            font-weight: 500;
            color: #2d3748;
            appearance: none;
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 24 24' fill='none' stroke='%23667eea' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpolyline points='6 9 12 15 18 9'%3E%3C/polyline%3E%3C/svg%3E");
            background-repeat: no-repeat;
            background-position: right 12px center;
            background-size: 18px;
            padding-right: 40px;
        }

        .control-group select:hover {
            border-color: #667eea;
            background-color: #f7fafc;
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.15);
        }

        .control-group select:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.15);
        }

        .message-input-group {
            grid-column: 1 / -1;
        }

        .message-input-group label {
            display: flex;
            justify-content: space-between;
            margin-bottom: 10px;
        }

        .char-count {
            font-size: 12px;
            color: #a0aec0;
            font-weight: 600;
        }

        textarea {
            width: 100%;
            padding: 16px;
            border: 2px solid #e2e8f0;
            border-radius: 12px;
            font-family: 'Segoe UI', Roboto, sans-serif;
            font-size: 15px;
            resize: vertical;
            min-height: 140px;
            transition: all 0.3s ease;
            background: white;
            color: #2d3748;
            line-height: 1.6;
        }

        textarea:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.15);
            background: #ffffff;
        }

        textarea::placeholder {
            color: #cbd5e0;
        }

        .button-group {
            display: flex;
            gap: 12px;
            grid-column: 1 / -1;
            margin-top: 15px;
        }

        button {
            flex: 1;
            padding: 16px 32px;
            border: none;
            border-radius: 12px;
            font-size: 15px;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            position: relative;
            overflow: hidden;
        }

        button::before {
            content: '';
            position: absolute;
            top: 50%;
            left: 50%;
            width: 0;
            height: 0;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.3);
            transform: translate(-50%, -50%);
            transition: width 0.6s, height 0.6s;
        }

        button:active::before {
            width: 300px;
            height: 300px;
        }

        .btn-submit {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
            position: relative;
        }

        .btn-submit:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(102, 126, 234, 0.5);
        }

        .btn-submit:active {
            transform: translateY(0);
        }

        .btn-clear {
            background: linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%);
            color: #4a5568;
            border: 2px solid #e2e8f0;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
        }

        .btn-clear:hover {
            background: linear-gradient(135deg, #edf2f7 0%, #e2e8f0 100%);
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        }

        .btn-submit:disabled {
            opacity: 0.5;
            cursor: not-allowed;
            transform: none;
        }

        .messages-container {
            margin-top: 40px;
            max-height: 550px;
            overflow-y: auto;
            border-top: 2px solid #e2e8f0;
            padding-top: 25px;
            scroll-behavior: smooth;
        }

        .messages-container::-webkit-scrollbar {
            width: 8px;
        }

        .messages-container::-webkit-scrollbar-track {
            background: #f1f5f9;
            border-radius: 10px;
        }

        .messages-container::-webkit-scrollbar-thumb {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 10px;
        }

        .messages-container::-webkit-scrollbar-thumb:hover {
            background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
        }

        .message {
            margin-bottom: 24px;
            display: flex;
            gap: 12px;
            animation: slideIn 0.4s ease-out;
        }

        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .message.user {
            justify-content: flex-end;
        }

        .message.bot {
            justify-content: flex-start;
        }

        .message-content {
            max-width: 75%;
            padding: 16px 20px;
            border-radius: 16px;
            font-size: 14px;
            line-height: 1.6;
            word-wrap: break-word;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
            position: relative;
        }

        .message.user .message-content {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-bottom-right-radius: 4px;
        }

        .message.bot .message-content {
            background: white;
            color: #2d3748;
            border-bottom-left-radius: 4px;
            border: 1px solid #e2e8f0;
        }

        .message-badge {
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            margin-bottom: 6px;
            opacity: 0.8;
            letter-spacing: 0.5px;
        }

        .message.user .message-badge {
            color: rgba(255, 255, 255, 0.9);
            text-align: right;
        }

        .message.bot .message-badge {
            color: #667eea;
        }

        .loading {
            display: flex;
            gap: 10px;
            align-items: center;
            padding: 8px 0;
        }

        .loading span {
            display: inline-block;
            width: 10px;
            height: 10px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 50%;
            animation: pulse 1.4s infinite ease-in-out;
        }

        .loading span:nth-child(2) {
            animation-delay: 0.2s;
        }

        .loading span:nth-child(3) {
            animation-delay: 0.4s;
        }

        @keyframes pulse {
            0%, 80%, 100% {
                transform: scale(0.6);
                opacity: 0.5;
            }
            40% {
                transform: scale(1);
                opacity: 1;
            }
        }

        .error {
            background: linear-gradient(135deg, #fee 0%, #fdd 100%);
            color: #c33;
            padding: 16px 20px;
            border-radius: 12px;
            margin-bottom: 20px;
            border-left: 4px solid #c33;
            font-weight: 500;
            box-shadow: 0 4px 12px rgba(204, 51, 51, 0.15);
            animation: shake 0.5s ease-in-out;
        }

        @keyframes shake {
            0%, 100% { transform: translateX(0); }
            25% { transform: translateX(-10px); }
            75% { transform: translateX(10px); }
        }

        .info {
            background: linear-gradient(135deg, #e0e7ff 0%, #e8eeff 100%);
            color: #4338ca;
            padding: 16px 20px;
            border-radius: 12px;
            margin-bottom: 20px;
            border-left: 4px solid #667eea;
            font-size: 14px;
            font-weight: 500;
            box-shadow: 0 2px 8px rgba(102, 126, 234, 0.15);
        }

        .footer {
            background: linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%);
            padding: 20px 40px;
            text-align: center;
            font-size: 13px;
            color: #718096;
            border-top: 1px solid #e2e8f0;
            font-weight: 500;
        }

        .footer a {
            color: #667eea;
            text-decoration: none;
            font-weight: 600;
            transition: color 0.3s ease;
        }

        .footer a:hover {
            color: #764ba2;
        }

        @media (max-width: 768px) {
            .control-panel {
                grid-template-columns: 1fr;
            }

            .header h1 {
                font-size: 28px;
            }

            .message-content {
                max-width: 85%;
            }

            .button-group {
                flex-direction: column;
            }

            .content {
                padding: 30px 20px;
            }
        }

        .intermediate-output {
            background: linear-gradient(135deg, #f0f4ff 0%, #e8eeff 100%);
            border-left: 4px solid #667eea;
            padding: 14px 16px;
            margin: 12px 0;
            border-radius: 10px;
            font-size: 13px;
            color: #4a5568;
            box-shadow: 0 2px 8px rgba(102, 126, 234, 0.1);
        }

        .intermediate-output .label {
            font-weight: 700;
            color: #667eea;
            margin-bottom: 8px;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .empty-state {
            text-align: center;
            padding: 60px 20px;
            color: #a0aec0;
        }

        .empty-state-icon {
            font-size: 64px;
            margin-bottom: 20px;
            opacity: 0.5;
        }

        .empty-state-text {
            font-size: 16px;
            font-weight: 500;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="header-content">
                <h1>
                    <span class="header-icon">🤖</span>
                    MiniMax + Devstral Gateway
                </h1>
                <p>Intelligent AI Model Chaining & Integration Platform</p>
                <div class="status-bar">
                    <div class="status-badge">
                        <span class="status-dot"></span>
                        MiniMax Ready
                    </div>
                    <div class="status-badge">
                        <span class="status-dot"></span>
                        Devstral Ready
                    </div>
                </div>
            </div>
        </div>

        <div class="content">
            <div class="info">
                💡 <strong>Pro Tip:</strong> Select a model mode, enter your message, and watch as our AI gateway processes your request through one or both models seamlessly!
            </div>

            {% if error %}
                <div class="error">❌ {{ error }}</div>
            {% endif %}

            <form id="chatForm">
                <div class="control-panel">
                    <div class="control-group">
                        <label for="modeSelect">
                            <span class="label-icon">⚙️</span>
                            Processing Mode
                        </label>
                        <select id="modeSelect" name="mode">
                            <option value="chain">🔗 Chain Mode (MiniMax → Devstral)</option>
                            <option value="minimax">🎯 MiniMax Only</option>
                            <option value="devstral">🌟 Devstral Only</option>
                        </select>
                    </div>

                    <div class="control-group">
                        <label for="temperature">
                            <span class="label-icon">🌡️</span>
                            Temperature
                        </label>
                        <select id="temperature" name="temperature">
                            <option value="0.3">🧊 Conservative (0.3)</option>
                            <option value="0.7" selected>⚖️ Balanced (0.7)</option>
                            <option value="1.0">🔥 Creative (1.0)</option>
                        </select>
                    </div>

                    <div class="message-input-group">
                        <label for="messageInput">
                            <span>
                                <span class="label-icon">💬</span>
                                Your Message
                            </span>
                            <span class="char-count"><span id="charCount">0</span>/2000</span>
                        </label>
                        <textarea id="messageInput" name="message" placeholder="Ask anything... The gateway will intelligently route your question through the selected models." maxlength="2000"></textarea>
                    </div>

                    <div class="button-group">
                        <button type="submit" class="btn-submit">🚀 Send Message</button>
                        <button type="button" class="btn-clear" onclick="clearChat()">🗑️ Clear Chat</button>
                    </div>
                </div>
            </form>

            <div class="messages-container" id="messagesContainer">
                <div class="empty-state">
                    <div class="empty-state-icon">💬</div>
                    <div class="empty-state-text">Start a conversation to see messages here</div>
                </div>
            </div>
        </div>

        <div class="footer">
            Made with ❤️ using Flask, MiniMax & Devstral | Response times depend on model availability
        </div>
    </div>

    <script>
        const form = document.getElementById('chatForm');
        const messageInput = document.getElementById('messageInput');
        const modeSelect = document.getElementById('modeSelect');
        const messagesContainer = document.getElementById('messagesContainer');
        const charCountDisplay = document.getElementById('charCount');

        // Remove empty state when messages exist
        function removeEmptyState() {
            const emptyState = messagesContainer.querySelector('.empty-state');
            if (emptyState) {
                emptyState.remove();
            }
        }

        messageInput.addEventListener('input', (e) => {
            charCountDisplay.textContent = e.target.value.length;
            
            // Color coding for character count
            const count = e.target.value.length;
            if (count > 1800) {
                charCountDisplay.style.color = '#ef4444';
            } else if (count > 1500) {
                charCountDisplay.style.color = '#f59e0b';
            } else {
                charCountDisplay.style.color = '#a0aec0';
            }
        });

        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            const message = messageInput.value.trim();
            const mode = modeSelect.value;

            if (!message) {
                showError('Please enter a message');
                return;
            }

            const submitBtn = form.querySelector('.btn-submit');
            submitBtn.disabled = true;
            submitBtn.innerHTML = '⏳ Processing...';

            removeEmptyState();
            addMessage('user', message, mode);
            messageInput.value = '';
            charCountDisplay.textContent = '0';
            charCountDisplay.style.color = '#a0aec0';

            const loadingId = addMessage('bot', '<div class="loading"><span></span><span></span><span></span></div>', 'processing');

            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ message, mode })
                });

                const data = await response.json();

                if (data.error) {
                    removeMessage(loadingId);
                    showError(data.error);
                } else {
                    removeMessage(loadingId);
                    addBotMessage(data);
                }
            } catch (error) {
                removeMessage(loadingId);
                showError('Network error: ' + error.message);
            } finally {
                submitBtn.disabled = false;
                submitBtn.innerHTML = '🚀 Send Message';
                messageInput.focus();
            }
        });

        function addMessage(sender, content, mode = '') {
            const messageEl = document.createElement('div');
            messageEl.className = `message ${sender}`;
            const id = 'msg-' + Date.now();
            messageEl.id = id;

            let html = '<div class="message-content">';
            if (sender === 'user') {
                const modeLabel = {
                    'minimax': '🎯 MiniMax Only',
                    'devstral': '🌟 Devstral Only',
                    'chain': '🔗 Chain Mode'
                }[mode] || mode;
                html += `<div class="message-badge">${modeLabel}</div>`;
            } else if (sender === 'bot' && mode !== 'processing') {
                html += `<div class="message-badge">🤖 ${mode}</div>`;
            }
            html += content + '</div>';
            messageEl.innerHTML = html;

            messagesContainer.appendChild(messageEl);
            messagesContainer.scrollTop = messagesContainer.scrollHeight;

            return id;
        }

        function removeMessage(id) {
            const el = document.getElementById(id);
            if (el) el.remove();
        }

        function addBotMessage(data) {
            let content = '';

            if (data.intermediate) {
                content += `<div class="intermediate-output">
                    <div class="label">📤 MiniMax Output (Intermediate Step)</div>
                    <div>${escapeHtml(data.intermediate)}</div>
                </div>`;
            }

            content += escapeHtml(data.reply || data.data || 'No response');

            addMessage('bot', content, data.model || 'response');
        }

        function showError(message) {
            removeEmptyState();
            const errorEl = document.createElement('div');
            errorEl.className = 'error';
            errorEl.textContent = '❌ ' + message;
            messagesContainer.parentElement.insertBefore(errorEl, messagesContainer);
            setTimeout(() => errorEl.remove(), 5000);
        }

        function clearChat() {
            messagesContainer.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">💬</div>
                    <div class="empty-state-text">Start a conversation to see messages here</div>
                </div>
            `;
            messageInput.value = '';
            charCountDisplay.textContent = '0';
            charCountDisplay.style.color = '#a0aec0';
            messageInput.focus();
        }

        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }

        // Auto-focus on page load
        messageInput.focus();

        // Add keyboard shortcut (Ctrl/Cmd + Enter to send)
        messageInput.addEventListener('keydown', (e) => {
            if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
                form.requestSubmit();
            }
        });
    </script>
</body>
</html>
"""


# Routes
@app.route("/", methods=["GET"])
def home():
    return render_template_string(HTML_PAGE, error=None)


@app.route("/chat", methods=["POST"])
def chat_api():
    """JSON API endpoint for frontend applications"""
    try:
        data = request.get_json() or {}
        mode = data.get("mode", "chain")
        message = data.get("message", "").strip()

        if not message:
            return jsonify({"error": "Message is required"}), 400

        logger.info(f"[API] Mode: {mode}, Message: {message[:100]}...")

        if mode == "minimax":
            result = call_minimax(message)
        elif mode == "devstral":
            result = call_devstral(message)
        else:  # chain
            result = chain_models(message)

        if result.get('status') == 'success':
            response_data = {
                "reply": result.get('data'),
                "model": result.get('model'),
                "intermediate": result.get('intermediate'),
                "timestamp": result.get('timestamp')
            }
            return jsonify(response_data)
        else:
            return jsonify({"error": result.get('error')}), 400

    except APIError as e:
        logger.error(f"[API] APIError: {str(e)}")
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"[API] Unexpected error: {str(e)}")
        return jsonify({"error": f"Server error: {str(e)}"}), 500


@app.route("/status", methods=["GET"])
def status():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "debug_mode": DEBUG_MODE,
        "apis_configured": {
            "minimax_local": bool(MINIMAX_API_URL),
            "devstral": bool(DEVSTRAL_API_KEY)
        }
    })


@app.route("/config", methods=["GET"])
def get_config():
    """Get API configuration status"""
    return jsonify({
        "minimax": {
            "configured": bool(MINIMAX_API_URL),
            "model": MINIMAX_MODEL,
            "url": MINIMAX_API_URL
        },
        "devstral": {
            "configured": bool(DEVSTRAL_API_KEY),
            "model": DEVSTRAL_MODEL,
            "url": DEVSTRAL_API_URL
        },
        "debug_mode": DEBUG_MODE
    })


# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def server_error(error):
    logger.error(f"Server error: {str(error)}")
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("Starting MiniMax (Ollama) + Devstral Gateway")
    logger.info("=" * 60)
    logger.info(f"Debug mode: {DEBUG_MODE}")
    logger.info(f"MiniMax (Ollama) endpoint: {MINIMAX_API_URL}")
    logger.info(f"Devstral configured: {bool(DEVSTRAL_API_KEY)}")
    logger.info("Open: http://localhost:5000")
    logger.info("=" * 60)

    app.run(debug=DEBUG_MODE, port=5000, host="0.0.0.0")
