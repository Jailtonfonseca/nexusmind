# NexusMind - Orange Pi 3B Setup Guide

## Hardware Requirements
- **Orange Pi 3B** with 8GB RAM
- **microSD card** (32GB+ recommended)
- **Power supply** (5V/3A USB-C)
- **Network connection** (Ethernet or WiFi)

## Quick Start

### 1. Flash the OS
Download and flash **Armbian 24.8** (or later) for Orange Pi 3B:
```bash
# Using balenaEtcher or dd
dd if=Armbian_24.8.0_Orangepi3b_bookworm_current_6.1.80_xfce_desktop.img of=/dev/sdX bs=4M status=progress
```

### 2. Initial Setup
```bash
# SSH into your Orange Pi
ssh root@orange-pi-ip
# Default password: 1234

# Create new user and configure
adduser nexus
usermod -aG sudo nexus
```

### 3. Run Installation Script
```bash
# Login as nexus user
ssh nexus@orange-pi-ip

# Clone or copy NexusMind
cd /workspace/nexusmind/backend

# Run setup
chmod +x setup_orange_pi.sh
./setup_orange_pi.sh
```

## Manual Installation (Alternative)

### Install Ollama
```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Configure environment
export OLLAMA_HOST=0.0.0.0
export OLLAMA_NUM_PARALLEL=2
export OLLAMA_KEEP_ALIVE=300

# Pull models (4GB total)
ollama pull llama3.2:latest
ollama pull nomic-embed-text:latest

# Start server
ollama serve &
```

### Install Python Dependencies
```bash
cd /workspace/nexusmind/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Configure Environment
```bash
cp .env.example .env
# Edit .env and add your API keys if using cloud providers
```

### Start Services
```bash
# Start backend
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2

# Frontend (in another terminal)
cd /workspace/nexusmind/frontend/nexusmind-frontend
pnpm install
pnpm dev
```

## LLM Provider Configuration

### Local (Ollama) - Default
Works completely offline. Best for privacy and no API costs.
```bash
# Ensure Ollama is running
ollama serve

# Verify connection
curl http://localhost:11434/api/tags
```

### OpenAI
Get key from: https://platform.openai.com/api-keys
```bash
# Add to .env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo-preview
```

### OpenRouter
Access multiple models (Claude, Gemini, Llama, etc.)
```bash
# Get key from: https://openrouter.ai/keys
OPENROUTER_API_KEY=sk-or-...
OPENROUTER_MODEL=anthropic/claude-3-opus
```

### Google Gemini
```bash
# Get key from: https://aistudio.google.com/app/apikey
GEMINI_API_KEY=AIza...
GEMINI_MODEL=gemini-1.5-pro
```

### Groq (Fast inference, free tier)
```bash
# Get key from: https://console.groq.com/keys
GROQ_API_KEY=gsk_...
GROQ_MODEL=mixtral-8x7b-32768
```

### DeepSeek
```bash
# Get key from: https://platform.deepseek.com/
DEEPSEEK_API_KEY=sk-...
DEEPSEEK_MODEL=deepseek-chat
```

## System Optimization

### Swap Configuration
```bash
# Create 2GB swap for memory-heavy operations
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### Ollama Optimization
```bash
# Add to /etc/environment or .bashrc
export OLLAMA_NUM_PARALLEL=2
export OLLAMA_KEEP_ALIVE=300
export OLLAMA_HOST=0.0.0.0
```

### Memory Limits
The backend is configured to use max 2GB RAM per worker process.

## Accessing NexusMind

After installation:
- **Frontend**: http://orange-pi-ip:3000
- **Backend API**: http://orange-pi-ip:8000
- **API Docs**: http://orange-pi-ip:8000/docs

## Troubleshooting

### Ollama not responding
```bash
# Check if running
ps aux | grep ollama

# Restart Ollama
pkill ollama
ollama serve &
```

### Out of memory
```bash
# Check memory usage
free -h

# Reduce worker count
# Edit .env: MAX_WORKERS=1
```

### Model download slow
```bash
# Use a mirror if available
OLLAMA_BASE_URL=http://mirror.ollama.ai
```

## Performance Tips

1. **Use Groq or local Ollama** for fastest response
2. **Limit context window** to reduce memory usage
3. **Disable unused providers** in .env
4. **Monitor resources**: `htop` or `btop`
5. **Consider quantization**: Use `llama3.2:latest` (2GB) over larger models

## API Keys Security

Never commit `.env` to version control!
```bash
# Add to .gitignore
.env
*.log
data/
```

## Support

For issues with Orange Pi 3B hardware, consult the official Orange Pi forums.
For NexusMind issues, check the project documentation.
