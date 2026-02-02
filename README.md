# 🤖 MiniMax + DevStrall AI Gateway

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green?logo=flask)
![License](https://img.shields.io/badge/License-MIT-orange)

A lightweight, production-ready web platform that seamlessly integrates **MiniMax** (local Ollama) and **DevStrall** (OpenRouter API) with intelligent model chaining capabilities.

> **Perfect for**: Code generation, content enhancement, prototyping, and cost-optimized AI workflows

---

## 📋 Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Endpoints](#api-endpoints)
- [Deployment](#deployment)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)

---

## ✨ Features

### Core Capabilities
- 🔗 **Model Chaining**: Automatically route MiniMax output to DevStrall for advanced processing
- 🎯 **Independent Modes**: Use MiniMax or DevStrall individually or together
- 🎨 **Modern UI**: Responsive, gradient-enhanced interface with vanilla HTML/CSS/JS
- 💬 **Real-time Display**: See intermediate outputs when using chain mode
- 🔒 **Secure Management**: Environment-based credential management (git-ignored)
- 📝 **Comprehensive Logging**: Full request/response tracking and debugging
- ⚡ **Lightweight**: Minimal dependencies, fast startup, Flask-based
- 🌐 **RESTful API**: JSON endpoints for custom frontend integration
- 🐳 **Docker Ready**: Full Docker and Docker Compose support
- 🔄 **Health Checks**: Built-in status and configuration endpoints

---

## 📁 Project Structure

```
minimax-devstrall-flask/
├── app.py                    # Main Flask application (1168 lines)
├── app_backup.py             # Backup of app.py
├── requirements.txt          # Python dependencies
├── setup.py                  # Package setup configuration
├── .env.example              # Environment config template
├── .env                      # Your actual config (git-ignored)
├── .gitignore                # Git ignore rules
├── Dockerfile                # Docker container definition
├── docker-compose.yml        # Multi-container orchestration
├── README.md                 # This file
├── DEPLOYMENT.md             # Detailed deployment guide
├── OLLAMA_SETUP.md           # Ollama setup instructions
├── app.log                   # Application logs
├── test_api.py               # API endpoint tests
├── test_minimax.py           # MiniMax integration tests
├── test_devstral.py          # DevStrall integration tests
├── puter_helper.js           # Frontend helper utilities
└── venv/                     # Python virtual environment
```

---

## 🔧 Prerequisites

- **Python**: 3.8 or higher
- **pip**: Package manager (comes with Python)
- **Ollama** (optional): For local MiniMax model
  - Download: [https://ollama.ai](https://ollama.ai)
  - Run: `ollama serve`
- **API Keys**:
  - **DevStrall**: OpenRouter API key (free tier available)
  - Get it: [https://openrouter.ai](https://openrouter.ai)

---

## 📦 Installation

### Quick Start (Windows)

```powershell
# 1. Navigate to project
cd minimax-devstrall-flask

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
copy .env.example .env
# Edit .env with your API keys

# 5. Run application
python app.py
```

### Quick Start (macOS/Linux)

```bash
# 1. Navigate to project
cd minimax-devstrall-flask

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
nano .env  # Edit with your API keys

# 5. Run application
python app.py
```

**Access the web interface**: [http://localhost:5000](http://localhost:5000)

---

## ⚙️ Configuration

### Environment Variables (.env)

```dotenv
# MiniMax Configuration (Local Ollama)
MINIMAX_MODEL=minimax-m2:cloud          # Model name
MINIMAX_API_URL=http://localhost:11434/api/generate  # Ollama endpoint

# DevStrall API Configuration (OpenRouter)
DEVSTRAL_API_KEY=sk-or-v1-xxxx...      # Your OpenRouter key
DEVSTRAL_API_URL=https://openrouter.ai/api/v1/chat/completions
DEVSTRAL_MODEL=mistralai/devstral-2512 # Model version

# Application Settings
DEBUG_MODE=False                        # Enable debug logging
PORT=5000                               # Server port
HOST=0.0.0.0                            # Bind to all interfaces

# Request Configuration
REQUEST_TIMEOUT=30                      # API timeout (seconds)
MAX_MESSAGE_LENGTH=2000                 # Max input length
```

### Getting API Keys

#### 1. OpenRouter (DevStrall)
1. Visit [https://openrouter.ai](https://openrouter.ai)
2. Sign up for free account
3. Go to API Keys section
4. Create new key
5. Copy to `DEVSTRAL_API_KEY` in .env

#### 2. Local MiniMax (Ollama)
1. Install Ollama: [https://ollama.ai](https://ollama.ai)
2. Run: `ollama serve`
3. The endpoint will be at `http://localhost:11434`

---

## 🚀 Usage

### Web Interface

#### Mode Selection
| Mode | Use Case | Speed | Cost |
|------|----------|-------|------|
| 🔗 **Chain** | Generate → Enhance | Medium | Low |
| 🎯 **MiniMax Only** | Local inference | Fast | Free |
| 🌟 **DevStrall Only** | Advanced models | Medium | Variable |

#### Temperature Control
- **🧊 Conservative (0.3)**: Factual, deterministic responses
- **⚖️ Balanced (0.7)**: Default, good balance
- **🔥 Creative (1.0)**: Imaginative, varied responses

#### Example Workflows

**Scenario 1: Code Generation**
```
Input: "Create a Python function to validate email"
Mode: Chain
Temperature: 0.7
Result: MiniMax generates → DevStrall refines and optimizes
```

**Scenario 2: Content Writing**
```
Input: "Write a blog post intro about AI"
Mode: DevStrall Only
Temperature: 0.8
Result: High-quality content from advanced model
```

**Scenario 3: Local Processing**
```
Input: "Translate this to Spanish"
Mode: MiniMax Only
Temperature: 0.3
Result: Fast, free local processing
```

---

## 🔌 API Endpoints

### Chat Endpoint
```
POST /chat
Content-Type: application/json

{
  "message": "Your question here",
  "mode": "chain|minimax|devstral"
}

Response:
{
  "reply": "Final response text",
  "model": "model-name",
  "intermediate": "MiniMax output (chain mode only)",
  "timestamp": "2026-02-02T10:30:00.000000"
}
```

### Status Endpoint
```
GET /status

Response:
{
  "status": "healthy",
  "timestamp": "2026-02-02T10:30:00.000000",
  "debug_mode": false,
  "apis_configured": {
    "minimax_local": true,
    "devstral": true
  }
}
```

### Configuration Endpoint
```
GET /config

Response:
{
  "minimax": {
    "configured": true,
    "model": "minimax-m2:cloud",
    "url": "http://localhost:11434/api/generate"
  },
  "devstral": {
    "configured": true,
    "model": "mistralai/devstral-2512",
    "url": "https://openrouter.ai/api/v1/chat/completions"
  },
  "debug_mode": false
}
```

---

## 🐳 Deployment

### Docker (Recommended for Production)

```bash
# Build and run with Docker Compose
docker-compose up -d

# Access at http://localhost:5000
```

**docker-compose.yml** includes:
- Flask application container
- Volume mounting for logs
- Port exposure and health checks
- Network configuration

### Gunicorn (Production WSGI Server)

```bash
# Install (already in requirements.txt)
pip install gunicorn

# Run with 4 workers
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Advanced configuration
gunicorn \
  --workers 4 \
  --worker-class sync \
  --bind 0.0.0.0:5000 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile - \
  app:app
```

### Systemd Service (Linux)

See [DEPLOYMENT.md](DEPLOYMENT.md) for complete systemd service setup.

---

## 🧪 Testing

### Run Tests

```bash
# Test MiniMax integration
python test_minimax.py

# Test DevStrall integration
python test_devstral.py

# Test API endpoints
python test_api.py
```

### Manual Testing with cURL

```bash
# Test chain mode
curl -X POST http://localhost:5000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Hello","mode":"chain"}'

# Test status endpoint
curl http://localhost:5000/status

# Test config endpoint
curl http://localhost:5000/config
```

### Debug Mode

Enable debug logging in .env:
```
DEBUG_MODE=True
```

Logs will appear in:
- Console output
- `app.log` file

---

## 🔍 Troubleshooting

### Issue: "Failed to contact local MiniMax (Ollama)"

**Solution**:
1. Ensure Ollama is running: `ollama serve`
2. Check URL in .env: `MINIMAX_API_URL=http://localhost:11434/api/generate`
3. Test with: `curl http://localhost:11434/api/generate`

### Issue: "Devstral API key not configured"

**Solution**:
1. Get key from [https://openrouter.ai](https://openrouter.ai)
2. Add to .env: `DEVSTRAL_API_KEY=sk-or-v1-...`
3. Restart application

### Issue: Port 5000 already in use

**Solution**:
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :5000
kill -9 <PID>
```

Or change port in .env: `PORT=8000`

### Issue: Dependencies installation fails

**Solution**:
```bash
# Upgrade pip first
python -m pip install --upgrade pip

# Clear cache and reinstall
pip install --no-cache-dir -r requirements.txt
```

### Issue: Slow responses in chain mode

**Solution**:
- Check internet connection
- Monitor API quota on OpenRouter
- Consider using MiniMax only for faster local processing
- Increase `REQUEST_TIMEOUT` in .env if APIs are slow

---

## 📊 Logs

Application logs are saved to `app.log` with format:
```
2026-02-02 10:30:00,000 - INFO - [MINIMAX] Processing message: ...
2026-02-02 10:30:01,500 - INFO - [DEVSTRAL] API Error: ...
```

### Log Levels
- **INFO**: Normal operation
- **ERROR**: API failures, configuration issues
- **DEBUG**: Detailed execution trace (DEBUG_MODE=True)

---

## 📈 Architecture

```
┌─────────────────┐
│   Web Browser   │
│  (HTML/CSS/JS)  │
└────────┬────────┘
         │ HTTP
         ▼
┌─────────────────────────────────────┐
│      Flask Web Server (5000)        │
│  ├─ GET  /           (Web UI)       │
│  ├─ POST /chat       (API)          │
│  ├─ GET  /status     (Health)       │
│  └─ GET  /config     (Config)       │
└──────┬──────────────────┬───────────┘
       │                  │
       │ HTTP             │ HTTP
       ▼                  ▼
┌────────────────┐  ┌──────────────────┐
│ Ollama Local   │  │  OpenRouter API  │
│ MiniMax Model  │  │  DevStrall Model │
│  (Free)        │  │  (Paid/Free)     │
└────────────────┘  └──────────────────┘
```

---

## 🤝 Contributing

We welcome contributions! Please:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

---

## 📜 License

MIT License - See LICENSE file for details

---

## 🆘 Support

### Documentation
- [Deployment Guide](DEPLOYMENT.md)
- [Ollama Setup](OLLAMA_SETUP.md)
- [API Tests](test_api.py)

### Resources
- Flask: [https://flask.palletsprojects.com](https://flask.palletsprojects.com)
- Ollama: [https://ollama.ai](https://ollama.ai)
- OpenRouter: [https://openrouter.ai](https://openrouter.ai)

### Contact
For issues and questions, please open a GitHub issue.

---

## 📝 Changelog

### v1.0.0 (2026-02-02)
- ✅ Initial release
- ✅ Chain mode implementation
- ✅ Modern web interface
- ✅ Docker support
- ✅ Comprehensive logging
- ✅ RESTful API endpoints

---

**Made with ❤️ using Flask, MiniMax & DevStrall**
- 🔗 **Model Chaining**: Automatically route Minimax output to DevStrall for advanced processing
- 🎯 **Independent Modes**: Use Minimax or DevStrall individually or in combination
- 🎨 **Modern UI**: Responsive, gradient-enhanced interface built with vanilla HTML/CSS/JS
- 📊 **Real-time Streaming**: See intermediate outputs when using chain mode
- 🔒 **Secure API Integration**: Environment-based credential management
- 📝 **Comprehensive Logging**: Full request/response tracking and debugging
- ⚡ **Lightweight**: Flask-based, minimal dependencies for quick deployment
- 🌐 **RESTful API**: JSON endpoints for custom frontend integration

## Project Structure

```
minimax-devstrall-flask/
├── app.py                    # Main Flask application
├── requirements.txt          # Python dependencies
├── .env.example             # Environment configuration template
├── .env                     # Your actual API keys (git-ignored)
├── app.log                  # Application logs
└── README.md               # This file
```

## Installation & Setup

### Prerequisites
- Python 3.8+
- pip package manager
- API keys for Minimax and DevStrall

### Step 1: Clone & Navigate
```bash
cd minimax-devstrall-flask
```

### Step 2: Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
```bash
# Copy the example config
cp .env.example .env

# Edit .env with your actual API keys
# Windows: notepad .env
# macOS/Linux: nano .env
```

**Required .env variables:**
```
MINIMAX_API_KEY=your_key_here
MINIMAX_API_URL=https://api.minimax.ai/chat

DEVSTRALL_API_KEY=your_key_here
DEVSTRALL_API_URL=https://api.devstrall.ai/chat

DEBUG_MODE=False
```

### Step 5: Run the Application
```bash
python app.py
```

The application will start on **http://localhost:5000**

## Usage Guide

### Web Interface

1. **Select Mode**:
   - 🔗 **Chain**: Minimax → DevStrall (recommended)
   - 🎯 **Minimax Only**: Direct Minimax API
   - 🌟 **DevStrall Only**: Direct DevStrall API

2. **Adjust Temperature**: Controls response creativity
   - Conservative (0.3): More factual
   - Balanced (0.7): Default
   - Creative (1.0): More imaginative

3. **Enter Message**: Type your query (up to 2000 characters)

4. **Send & Observe**: 
   - See intermediate Minimax output (in chain mode)
   - Get final processed response
   - Timestamp and model info displayed

### API Endpoints

#### Chat Endpoint (Primary)
```bash
POST /chat
Content-Type: application/json

{
  "message": "Your question here",
  "mode": "chain|minimax|devstrall"
}
```

**Response:**
```json
{
  "reply": "Final response text",
  "model": "minimax|devstrall",
  "intermediate": "Optional Minimax output",
  "timestamp": "2025-01-20T10:30:45.123456"
}
```

#### Status Check
```bash
GET /status

Response: {"status": "healthy", "apis_configured": {...}}
```

#### Configuration Info
```bash
GET /config

Response: {"minimax": {"configured": true, ...}, ...}
```

### Example Usage with cURL

```bash
curl -X POST http://localhost:5000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Explain quantum computing",
    "mode": "chain"
  }'
```

### Example Usage with Python

```python
import requests

response = requests.post('http://localhost:5000/chat', json={
    'message': 'What is machine learning?',
    'mode': 'chain'
})

print(response.json()['reply'])
```

## Model Chaining Explained

### How Chain Mode Works

```
User Input
    ↓
[Minimax API] → Processes initial query
    ↓
Minimax Output (shown as intermediate)
    ↓
[DevStrall API] → Refines/enhances response
    ↓
Final Output (displayed to user)
    ↓
User Sees Complete Result
```

This approach allows:
- Initial query understanding (Minimax)
- Response refinement and enhancement (DevStrall)
- Combining strengths of both models

## Configuration Options

Edit `.env` file to customize:

```bash
# API Configuration
MINIMAX_API_KEY=           # Your Minimax API key
MINIMAX_API_URL=           # Minimax API endpoint
DEVSTRALL_API_KEY=         # Your DevStrall API key
DEVSTRALL_API_URL=         # DevStrall API endpoint

# Application
DEBUG_MODE=False           # Enable debug logging
PORT=5000                 # Server port
HOST=0.0.0.0             # Bind address
REQUEST_TIMEOUT=30       # API request timeout (seconds)
MAX_MESSAGE_LENGTH=2000  # Max input length
```

## Deployment Options

### Local Development
```bash
python app.py
```

### Production with Gunicorn
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Docker (Create Dockerfile)
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
ENV PYTHONUNBUFFERED=1
EXPOSE 5000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

### Azure App Service
1. Push code to GitHub
2. Connect to App Service
3. Set environment variables in Application Settings
4. Deploy

### Railway.app / Render
1. Fork this repository
2. Connect to Railway/Render
3. Set environment variables
4. Deploy with one click

## Troubleshooting

### API Keys Not Working
- Verify keys are in `.env` file (not `.env.example`)
- Check API endpoints are correct
- Test manually with `curl` or Postman
- Check `app.log` for error details

### Connection Timeouts
- Increase `REQUEST_TIMEOUT` in `.env`
- Check internet connection
- Verify API services are online
- Review firewall/proxy settings

### Debug Mode
Enable in `.env`:
```bash
DEBUG_MODE=True
```

Then check `app.log` for detailed logs:
```bash
tail -f app.log  # macOS/Linux
Get-Content app.log -Wait  # Windows PowerShell
```

## Logging

All requests and responses are logged to `app.log`:
```
2025-01-20 10:30:45 - INFO - [MINIMAX] Processing message...
2025-01-20 10:30:46 - INFO - [MINIMAX] Success: Response text...
2025-01-20 10:30:47 - INFO - [DEVSTRALL] Processing message...
```

## Performance Tips

1. **Use Chain Mode Selectively**: Most beneficial for complex queries
2. **Adjust Temperature**: Lower = faster, more consistent responses
3. **Monitor Logs**: Check `app.log` for bottlenecks
4. **Scale with Gunicorn**: `gunicorn -w 8 -b 0.0.0.0:5000 app:app`
5. **Use Caching**: Implement Redis for repeated queries (future enhancement)

## API Rate Limiting

Respects individual API limits of Minimax and DevStrall. In chain mode:
- Chain request = 2 API calls (Minimax + DevStrall)
- Each API's rate limits apply independently

## Security Best Practices

✅ **Do:**
- Keep API keys in `.env` (never commit to git)
- Use `.gitignore` to exclude `.env`
- Enable HTTPS in production
- Validate user input (2000 char limit)
- Use strong passwords for deployment platforms

❌ **Don't:**
- Expose API keys in code
- Commit `.env` to version control
- Use DEBUG_MODE in production
- Skip HTTPS in production
- Trust unvalidated user input

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## Future Enhancements

- [ ] Response caching with Redis
- [ ] User authentication & API rate limiting
- [ ] Multiple model chains (A→B→C)
- [ ] Custom prompt templates
- [ ] Response history & analytics
- [ ] Export to PDF/Markdown
- [ ] WebSocket support for streaming
- [ ] Multi-language support

## License

MIT License - feel free to use in your projects

## Support

- 📧 Email: support@example.com
- 🐛 Report bugs: GitHub Issues
- 💬 Discussions: GitHub Discussions
- 📚 Documentation: See README.md

## Changelog

### v1.0.0 (Initial Release)
- ✨ Minimax + DevStrall API integration
- 🔗 Model chaining capability
- 🎨 Modern responsive UI
- 📊 Real-time intermediate outputs
- 🔒 Secure credential management
- 📝 Comprehensive logging
- ⚡ Flask-based lightweight architecture

---

**Made with ❤️ for seamless AI model integration**

Last Updated: January 20, 2025
