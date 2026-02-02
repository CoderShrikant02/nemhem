# Minimax + Ollama AI Gateway

A lightweight, production-ready web platform using **Ollama** for completely free local AI inference with no API keys needed.

## Quick Start (2 minutes)

### Step 1: Install Ollama
- **Windows/Mac/Linux**: Download from https://ollama.ai
- This runs a local AI server on your machine

### Step 2: Run Ollama
```bash
ollama serve
```
This starts the Ollama server on `http://localhost:11434`

### Step 3: Pull a Model
In another terminal:
```bash
ollama pull mistral
# or other models: llama2, neural-chat, zephyr, etc.
```

### Step 4: Update .env
```
MINIMAX_API_KEY=dummy
MINIMAX_API_URL=http://localhost:11434/api/generate
MINIMAX_MODEL=mistral
```

### Step 5: Run Flask App
```bash
python app.py
```

Visit: **http://localhost:5000**

---

## Why Ollama?

✅ **100% Free** - No API keys needed
✅ **Runs Locally** - Full privacy, no data sent anywhere
✅ **Fast** - Runs on your PC/Mac
✅ **Many Models** - Mistral, Llama 2, Neural Chat, Zephyr, etc.
✅ **Simple API** - Easy integration

## Popular Models

| Model | Speed | Size | Best For |
|-------|-------|------|----------|
| mistral | ⚡⚡⚡ Fast | 5GB | Quick responses |
| llama2 | ⚡⚡ Medium | 4GB | Balanced |
| neural-chat | ⚡⚡⚡ Fast | 5GB | Chat responses |
| zephyr | ⚡⚡⚡ Fast | 4GB | Instruction following |

### Install More Models
```bash
ollama pull mistral
ollama pull llama2
ollama pull neural-chat
```

---

## System Requirements

- **RAM**: 4GB minimum (8GB+ recommended)
- **Disk**: 5-10GB for model files
- **CPU**: Modern processor (any 2018+)

## Troubleshooting

### Ollama not starting?
```bash
# Make sure Ollama is running
ollama serve

# In another terminal, test it
curl http://localhost:11434/api/generate -d '{"model":"mistral","prompt":"hello"}'
```

### Model not working?
```bash
# List available models
ollama list

# Remove a model
ollama rm mistral

# Pull model again
ollama pull mistral
```

### Slow responses?
- Use a faster model (mistral is fastest)
- Reduce max_tokens in app
- Close other apps to free up RAM

---

**Everything is now completely free and runs on your machine!**
