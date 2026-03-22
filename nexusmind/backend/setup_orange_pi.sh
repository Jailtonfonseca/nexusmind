#!/bin/bash
# NexusMind Setup Script for Orange Pi 3B (8GB RAM)
# ============================================

set -e

echo "=========================================="
echo "NexusMind Setup - Orange Pi 3B"
echo "=========================================="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Functions
info() { echo -e "${GREEN}[INFO]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; }

# Check if running on ARM
check_architecture() {
    info "Checking system architecture..."
    if [[ $(uname -m) == *"arm"* ]] || [[ $(uname -m) == *"aarch"* ]]; then
        info "ARM architecture detected - Good for Orange Pi!"
    else
        warn "Not running on ARM. This setup is optimized for Orange Pi 3B."
    fi
}

# Update system
update_system() {
    info "Updating system packages..."
    sudo apt update && sudo apt upgrade -y
}

# Install Ollama
install_ollama() {
    info "Installing Ollama for local LLM inference..."

    # Check if already installed
    if command -v ollama &> /dev/null; then
        info "Ollama already installed"
        ollama --version
    else
        # Install Ollama
        curl -fsSL https://ollama.com/install.sh | sh

        # Configure Ollama for Orange Pi (limited resources)
        OLLAMA_HOST=0.0.0.0
        OLLAMA_NUM_PARALLEL=2
        OLLAMA_KEEP_ALIVE=300

        info "Ollama installed successfully"
    fi

    # Start Ollama service
    info "Starting Ollama service..."
    ollama serve &
    sleep 2

    # Pull recommended model for Orange Pi
    if [ "$1" == "--pull-model" ]; then
        info "Pulling Llama 3.2 model (optimized for Orange Pi)..."
        ollama pull llama3.2:latest

        info "Pulling embedding model..."
        ollama pull nomic-embed-text:latest
    fi
}

# Install Python and dependencies
install_python_deps() {
    info "Installing Python dependencies..."

    # Install Python if not present
    if ! command -v python3 &> /dev/null; then
        sudo apt install -y python3 python3-pip python3-venv
    fi

    # Create virtual environment
    cd /workspace/nexusmind/backend

    if [ ! -d "venv" ]; then
        python3 -m venv venv
    fi

    source venv/bin/activate

    # Install dependencies
    pip install --upgrade pip
    pip install -r requirements.txt

    info "Python dependencies installed"
}

# Configure system limits for Orange Pi
configure_system() {
    info "Configuring system limits for Orange Pi 3B..."

    # Create swap file if needed (8GB RAM is tight)
    if [ ! -f /swapfile ]; then
        info "Creating 2GB swap file..."
        sudo fallocate -l 2G /swapfile
        sudo chmod 600 /swapfile
        sudo mkswap /swapfile
        sudo swapon /swapfile
        echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
    fi

    # Optimize sysctl for limited resources
    cat << EOF | sudo tee /etc/sysctl.d/99-nexusmind.conf
# NexusMind optimizations for Orange Pi 3B
vm.swappiness=10
vm.dirty_ratio=15
vm.dirty_background_ratio=5
net.core.somaxconn=128
fs.file-max=65536
EOF

    sudo sysctl -p /etc/sysctl.d/99-nexusmind.conf

    info "System configured for Orange Pi 3B"
}

# Create startup service
create_service() {
    info "Creating systemd service..."

    cat << EOF | sudo tee /etc/systemd/system/nexusmind.service
[Unit]
Description=NexusMind AI Assistant
After=network.target ollama.service

[Service]
Type=simple
User=$USER
WorkingDirectory=/workspace/nexusmind/backend
Environment="PATH=/workspace/nexusmind/backend/venv/bin:/usr/local/bin:/usr/bin:/bin"
ExecStart=/workspace/nexusmind/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
Restart=on-failure
RestartSec=10
StandardOutput=journal
StandardError=journal

# Memory limits
MemoryMax=2G
MemorySwapMax=1G

[Install]
WantedBy=multi-user.target
EOF

    sudo systemctl daemon-reload
    sudo systemctl enable nexusmind

    info "Systemd service created"
}

# Main installation
main() {
    check_architecture

    echo ""
    echo "Select installation options:"
    echo "1) Full installation (with Ollama and model)"
    echo "2) Backend only (if using cloud LLM providers)"
    echo "3) Skip Ollama setup"
    read -p "Choice [1-3]: " choice

    case $choice in
        1)
            update_system
            install_ollama --pull-model
            install_python_deps
            configure_system
            create_service
            ;;
        2)
            update_system
            install_python_deps
            configure_system
            create_service
            ;;
        3)
            install_python_deps
            configure_system
            create_service
            ;;
        *)
            error "Invalid choice"
            exit 1
            ;;
    esac

    echo ""
    echo "=========================================="
    info "Installation complete!"
    echo "=========================================="
    echo ""
    echo "To start NexusMind:"
    echo "  sudo systemctl start nexusmind"
    echo ""
    echo "To check status:"
    echo "  sudo systemctl status nexusmind"
    echo ""
    echo "Frontend will be available at: http://localhost:3000"
    echo "Backend API at: http://localhost:8000"
    echo ""
}

main "$@"
