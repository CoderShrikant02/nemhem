from flask import Flask, request, jsonify, render_template_string
import requests
import os
import logging
import json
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
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configuration
MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
MINIMAX_API_URL = os.getenv("MINIMAX_API_URL", "https://api.minimax.chat/v1/text/chatcompletion")
OPENAI_API_URL = os.getenv("OPENAI_API_URL", "https://api.openai.com/v1/chat/completions")
MINIMAX_MODEL = os.getenv("MINIMAX_MODEL", "abab6-chat")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
DEBUG_MODE = os.getenv("DEBUG_MODE", "False").lower() == "true"

# Request timeout
TIMEOUT = 30

class APIError(Exception):
    """Custom exception for API errors"""
    pass

def call_minimax(user_message: str) -> dict:
    """
    Call Minimax API with proper error handling and logging.
    Returns: {'status': 'success'|'error', 'data': response_text, 'timestamp': timestamp}
    """
    logger.info(f"[MINIMAX] Processing message: {user_message[:100]}...")
    
    try:
        if not MINIMAX_API_KEY:
            if DEBUG_MODE:
                return {
                    'status': 'success',
                    'data': f"[DEMO] Minimax Echo: {user_message}",
                    'timestamp': datetime.now().isoformat(),
                    'model': 'minimax-demo'
                }
            raise APIError("Minimax API key not configured")

        headers = {
            "Authorization": f"Bearer {MINIMAX_API_KEY}",
            "Content-Type": "application/json"
        }
        
        # Minimax API format
        payload = {
            "model": MINIMAX_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            "max_tokens": 2000,
            "temperature": 0.7
        }

        logger.info(f"[MINIMAX] Calling {MINIMAX_MODEL} at {MINIMAX_API_URL}")
        
        response = requests.post(
            MINIMAX_API_URL,
            json=payload,
            headers=headers,
            timeout=TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        # Extract text from Minimax response
        result_text = ""
        if "reply" in data:
            result_text = data.get("reply")
        elif "choices" in data and len(data["choices"]) > 0:
            result_text = data["choices"][0].get("message", {}).get("content", "")
        elif "text" in data:
            result_text = data.get("text")
        
        if not result_text:
            result_text = str(data)
        
        logger.info(f"[MINIMAX] Success: {result_text[:100]}...")

        return {
            'status': 'success',
            'data': result_text,
            'timestamp': datetime.now().isoformat(),
            'model': MINIMAX_MODEL
        }

    except requests.exceptions.RequestException as e:
        logger.error(f"[MINIMAX] Request error: {str(e)}")
        raise APIError(f"Minimax API request failed: {str(e)}")
    except Exception as e:
        logger.error(f"[MINIMAX] Error: {str(e)}")
        raise APIError(f"Minimax processing error: {str(e)}")


def call_openai(user_message: str) -> dict:
    """
    Call OpenAI API with proper error handling and logging.
    Returns: {'status': 'success'|'error', 'data': response_text, 'timestamp': timestamp}
    """
    logger.info(f"[OPENAI] Processing message: {user_message[:100]}...")
    
    try:
        if not OPENAI_API_KEY:
            if DEBUG_MODE:
                return {
                    'status': 'success',
                    'data': f"[DEMO] OpenAI Echo: {user_message}",
                    'timestamp': datetime.now().isoformat(),
                    'model': 'openai-demo'
                }
            raise APIError("OpenAI API key not configured")

        headers = {
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": OPENAI_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            "max_tokens": 2000,
            "temperature": 0.7
        }

        logger.info(f"[OPENAI] Calling {OPENAI_MODEL}")
        
        response = requests.post(
            OPENAI_API_URL,
            json=payload,
            headers=headers,
            timeout=TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        result_text = data["choices"][0]["message"]["content"]
        logger.info(f"[OPENAI] Success: {result_text[:100]}...")

        return {
            'status': 'success',
            'data': result_text,
            'timestamp': datetime.now().isoformat(),
            'model': OPENAI_MODEL
        }

    except requests.exceptions.RequestException as e:
        logger.error(f"[OPENAI] Request error: {str(e)}")
        raise APIError(f"OpenAI API request failed: {str(e)}")
    except Exception as e:
        logger.error(f"[OPENAI] Error: {str(e)}")
        raise APIError(f"OpenAI processing error: {str(e)}")


def chain_models(user_message: str, intermediate_callback=None) -> dict:
    """
    Chain Minimax output to OpenAI with detailed tracking.
    Returns: {'status': 'success'|'error', 'data': final_output, 'intermediate': minimax_output, 'timestamp': timestamp}
    """
    logger.info("[CHAIN] Starting model chain...")
    
    try:
        # Step 1: Call Minimax
        minimax_result = call_minimax(user_message)
        if minimax_result['status'] != 'success':
            raise APIError("Minimax failed in chain")

        minimax_output = minimax_result['data']
        logger.info(f"[CHAIN] Minimax complete, passing to OpenAI...")

        if intermediate_callback:
            intermediate_callback({
                'model': 'minimax',
                'output': minimax_output,
                'timestamp': datetime.now().isoformat()
            })

        # Step 2: Call OpenAI with Minimax output
        openai_result = call_openai(minimax_output)
        if openai_result['status'] != 'success':
            raise APIError("OpenAI failed in chain")

        final_output = openai_result['data']
        logger.info(f"[CHAIN] Complete!")

        return {
            'status': 'success',
            'data': final_output,
            'intermediate': minimax_output,
            'timestamp': datetime.now().isoformat(),
            'chain': ['minimax', 'openai']
        }

    except Exception as e:
        logger.error(f"[CHAIN] Error: {str(e)}")
        return {
            'status': 'error',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }


# -----------------------------
# Modern, responsive HTML/CSS/JS UI
HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Minimax + DevStrall AI Gateway</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }

        .container {
            background: white;
            border-radius: 12px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            max-width: 900px;
            width: 100%;
            overflow: hidden;
        }

        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }

        .header h1 {
            font-size: 28px;
            margin-bottom: 8px;
            font-weight: 700;
        }

        .header p {
            opacity: 0.9;
            font-size: 14px;
        }

        .content {
            padding: 30px;
        }

        .control-panel {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
            margin-bottom: 25px;
        }

        .control-group {
            display: flex;
            flex-direction: column;
        }

        .control-group label {
            font-size: 13px;
            font-weight: 600;
            color: #333;
            margin-bottom: 8px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .control-group select {
            padding: 10px 12px;
            border: 2px solid #e0e0e0;
            border-radius: 6px;
            font-size: 14px;
            background-color: #f8f8f8;
            cursor: pointer;
            transition: all 0.3s ease;
        }

        .control-group select:hover {
            border-color: #667eea;
            background-color: white;
        }

        .control-group select:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }

        .message-input-group {
            grid-column: 1 / -1;
        }

        .message-input-group label {
            display: flex;
            justify-content: space-between;
            margin-bottom: 8px;
        }

        .char-count {
            font-size: 12px;
            color: #999;
        }

        textarea {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 6px;
            font-family: 'Segoe UI', Roboto, sans-serif;
            font-size: 14px;
            resize: vertical;
            min-height: 120px;
            transition: all 0.3s ease;
        }

        textarea:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }

        .button-group {
            display: flex;
            gap: 10px;
            grid-column: 1 / -1;
            margin-top: 10px;
        }

        button {
            flex: 1;
            padding: 12px 24px;
            border: none;
            border-radius: 6px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .btn-submit {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }

        .btn-submit:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 25px rgba(102, 126, 234, 0.3);
        }

        .btn-submit:active {
            transform: translateY(0);
        }

        .btn-clear {
            background: #f0f0f0;
            color: #333;
        }

        .btn-clear:hover {
            background: #e0e0e0;
        }

        .btn-submit:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }

        .messages-container {
            margin-top: 30px;
            max-height: 500px;
            overflow-y: auto;
            border-top: 2px solid #f0f0f0;
            padding-top: 20px;
        }

        .message {
            margin-bottom: 20px;
            display: flex;
            gap: 12px;
        }

        .message.user {
            justify-content: flex-end;
        }

        .message.bot {
            justify-content: flex-start;
        }

        .message-content {
            max-width: 70%;
            padding: 12px 16px;
            border-radius: 8px;
            font-size: 14px;
            line-height: 1.5;
            word-wrap: break-word;
        }

        .message.user .message-content {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-bottom-right-radius: 2px;
        }

        .message.bot .message-content {
            background: #f0f0f0;
            color: #333;
            border-bottom-left-radius: 2px;
        }

        .message-badge {
            font-size: 11px;
            font-weight: 600;
            text-transform: uppercase;
            margin-bottom: 4px;
            opacity: 0.7;
        }

        .message.user .message-badge {
            color: rgba(255, 255, 255, 0.8);
            text-align: right;
        }

        .message.bot .message-badge {
            color: #667eea;
        }

        .loading {
            display: flex;
            gap: 8px;
            align-items: center;
        }

        .loading span {
            display: inline-block;
            width: 8px;
            height: 8px;
            background: #667eea;
            border-radius: 50%;
            animation: pulse 1.5s infinite;
        }

        .loading span:nth-child(2) {
            animation-delay: 0.2s;
        }

        .loading span:nth-child(3) {
            animation-delay: 0.4s;
        }

        @keyframes pulse {
            0%, 100% {
                opacity: 0.3;
            }
            50% {
                opacity: 1;
            }
        }

        .error {
            background: #fee;
            color: #c33;
            padding: 12px 16px;
            border-radius: 6px;
            margin-bottom: 15px;
            border-left: 4px solid #c33;
        }

        .info {
            background: #eef;
            color: #337;
            padding: 12px 16px;
            border-radius: 6px;
            margin-bottom: 15px;
            border-left: 4px solid #667eea;
            font-size: 13px;
        }

        .footer {
            background: #f8f8f8;
            padding: 15px 30px;
            text-align: center;
            font-size: 12px;
            color: #999;
            border-top: 1px solid #e0e0e0;
        }

        @media (max-width: 640px) {
            .control-panel {
                grid-template-columns: 1fr;
            }

            .header h1 {
                font-size: 22px;
            }

            .message-content {
                max-width: 90%;
            }

            .button-group {
                flex-direction: column;
            }
        }

        .intermediate-output {
            background: #f5f5f5;
            border-left: 4px solid #667eea;
            padding: 12px;
            margin: 10px 0;
            border-radius: 4px;
            font-size: 13px;
            color: #666;
        }

        .intermediate-output .label {
            font-weight: 600;
            color: #667eea;
            margin-bottom: 6px;
            font-size: 12px;
            text-transform: uppercase;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 Minimax + OpenAI Gateway</h1>
            <p>Intelligent AI Model Chaining & Integration</p>
        </div>

        <div class="content">
            <div class="info">
                💡 Select a model mode, enter your message, and watch as our AI gateway processes your request through one or both models seamlessly.
            </div>

            {% if error %}
                <div class="error">❌ {{ error }}</div>
            {% endif %}

            <form id="chatForm">
                <div class="control-panel">
                    <div class="control-group">
                        <label for="modeSelect">Mode</label>
                        <select id="modeSelect" name="mode">
                            <option value="chain">🔗 Chain (Minimax → OpenAI)</option>
                            <option value="minimax">🎯 Minimax Only</option>
                            <option value="openai">🌟 OpenAI Only</option>
                        </select>
                    </div>

                    <div class="control-group">
                        <label for="temperature">Temperature</label>
                        <select id="temperature" name="temperature">
                            <option value="0.3">Conservative (0.3)</option>
                            <option value="0.7" selected>Balanced (0.7)</option>
                            <option value="1.0">Creative (1.0)</option>
                        </select>
                    </div>

                    <div class="message-input-group">
                        <label for="messageInput">
                            Your Message
                            <span class="char-count"><span id="charCount">0</span>/2000</span>
                        </label>
                        <textarea id="messageInput" name="message" placeholder="Ask anything... The gateway will intelligently route your question through the selected models." maxlength="2000"></textarea>
                    </div>

                    <div class="button-group">
                        <button type="submit" class="btn-submit">Send Message</button>
                        <button type="button" class="btn-clear" onclick="clearChat()">Clear</button>
                    </div>
                </div>
            </form>

            <div class="messages-container" id="messagesContainer"></div>
        </div>

        <div class="footer">
            Made with ❤️ | Response times depend on model availability
        </div>
    </div>

    <script>
        const form = document.getElementById('chatForm');
        const messageInput = document.getElementById('messageInput');
        const modeSelect = document.getElementById('modeSelect');
        const messagesContainer = document.getElementById('messagesContainer');
        const charCountDisplay = document.getElementById('charCount');

        // Update character count
        messageInput.addEventListener('input', (e) => {
            charCountDisplay.textContent = e.target.value.length;
        });

        // Handle form submission
        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            const message = messageInput.value.trim();
            const mode = modeSelect.value;

            if (!message) {
                showError('Please enter a message');
                return;
            }

            // Disable submit button
            const submitBtn = form.querySelector('.btn-submit');
            submitBtn.disabled = true;

            // Show user message
            addMessage('user', message, mode);

            // Clear input
            messageInput.value = '';
            charCountDisplay.textContent = '0';

            // Show loading state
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
                    'minimax': 'Minimax Only',
                    'openai': 'OpenAI Only',
                    'chain': 'Chain Mode'
                }[mode] || mode;
                html += `<div class="message-badge">${modeLabel}</div>`;
            } else if (sender === 'bot' && mode !== 'processing') {
                html += `<div class="message-badge">${mode}</div>`;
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

            // Add intermediate output if chain mode
            if (data.intermediate) {
                content += `<div class="intermediate-output">
                    <div class="label">📤 Minimax Output (Intermediate)</div>
                    ${escapeHtml(data.intermediate)}
                </div>`;
            }

            // Add final response
            content += escapeHtml(data.reply || data.data || 'No response');

            addMessage('bot', content, data.model || 'response');
        }

        function showError(message) {
            const errorEl = document.createElement('div');
            errorEl.className = 'error';
            errorEl.textContent = '❌ ' + message;
            messagesContainer.parentElement.insertBefore(errorEl, messagesContainer);
            setTimeout(() => errorEl.remove(), 5000);
        }

        function clearChat() {
            messagesContainer.innerHTML = '';
            messageInput.value = '';
            charCountDisplay.textContent = '0';
        }

        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }

        // Focus input on load
        messageInput.focus();
    </script>
</body>
</html>
"""


# -----------------------------
# Routes
@app.route("/", methods=["GET"])
def home():
    return render_template_string(HTML_PAGE, error=None)


@app.route("/ask", methods=["POST"])
def ask():
    mode = request.form.get("mode", "chain")
    user_message = request.form.get("message", "").strip()

    if not user_message:
        return render_template_string(HTML_PAGE, error="Please enter a message.")

    try:
        if mode == "minimax":
            result = call_minimax(user_message)
        elif mode == "devstrall":
            result = call_devstrall(user_message)
        else:
            result = chain_models(user_message)

        if result.get('status') == 'success':
            reply = result.get('data')
        else:
            reply = f"Error: {result.get('error')}"

        return render_template_string(HTML_PAGE, error=None)

    except Exception as e:
        logger.error(f"[ROUTE /ask] Error: {str(e)}")
        return render_template_string(HTML_PAGE, error=f"Error: {str(e)}")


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
        elif mode == "openai":
            result = call_openai(message)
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
            "minimax": bool(MINIMAX_API_KEY),
            "openai": bool(OPENAI_API_KEY)
        }
    })


@app.route("/config", methods=["GET"])
def get_config():
    """Get API configuration status"""
    return jsonify({
        "minimax": {
            "configured": bool(MINIMAX_API_KEY),
            "url": MINIMAX_API_URL,
            "model": MINIMAX_MODEL
        },
        "openai": {
            "configured": bool(OPENAI_API_KEY),
            "url": OPENAI_API_URL,
            "model": OPENAI_MODEL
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
    logger.info("🚀 Starting Minimax + OpenAI AI Gateway")
    logger.info("=" * 60)
    logger.info(f"Debug mode: {DEBUG_MODE}")
    logger.info(f"Minimax configured: {bool(MINIMAX_API_KEY)}")
    logger.info(f"OpenAI configured: {bool(OPENAI_API_KEY)}")
    logger.info("📍 Open: http://localhost:5000")
    logger.info("=" * 60)

    app.run(debug=DEBUG_MODE, port=5000, host="0.0.0.0")
