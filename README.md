# 🚀 Modal LLM Service

Professional-grade Large Language Model deployment using Modal's serverless platform. Deploy Qwen2.5-0.5B-Instruct for fast, cost-effective AI inference with enterprise-ready features.

## ✨ Features

- **🌐 RESTful API**: Standard HTTP endpoints for easy integration
- **⚡ Serverless**: Auto-scaling with Modal's platform
- **💰 Cost-Effective**: Optimized for free tier deployment
- **🔒 Type Safe**: Full Pydantic validation
- **📊 Monitoring**: Health checks and system metrics
- **🧪 Production Ready**: Comprehensive error handling and logging
- **🔧 Cursor IDE Integration**: AI-powered coding assistance

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Modal LLM Service                    │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  🌐 FastAPI Web Layer                                  │
│  ├── /health     (System monitoring)                   │
│  ├── /chat       (LLM inference)                       │
│  └── /load_model (Manual model loading)                │
│                                                         │
│  🧠 LLM Management Layer                               │
│  ├── Model Discovery & Selection                       │
│  ├── Lazy Loading & Caching                           │
│  └── Response Generation                               │
│                                                         │
│  💾 Storage Layer                                      │
│  └── Modal Persistent Volume (Model files)             │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Modal account (free tier available)

### Installation

1. **Clone and Setup**
   ```bash
   git clone <repository-url>
   cd modal-llm-service
   scripts\setup.bat    # Windows
   ```

2. **Download Models**
   ```bash
   scripts\download.bat    # Windows
   ```

3. **Deploy Service**
   ```bash
   scripts\deploy.bat    # Windows
   ```

4. **Test Deployment**
   ```bash
   scripts\test.bat    # Windows
   ```

### Manual Installation

```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate    # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Setup Modal
python -m modal setup

# 4. Download models
modal run deploy.py::download_models

# 5. Deploy service
modal deploy deploy.py

# 6. Test deployment
python examples\client.py
```

## 📋 API Documentation

### Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_info": {
    "name": "qwen2.5-0.5b-instruct-q4_k_m.gguf",
    "size": "350MB"
  },
  "system_info": {
    "models_available": 9,
    "storage_used": "2.1GB"
  },
  "timestamp": "2025-01-15T10:30:00Z"
}
```

### Chat Completion
```http
POST /chat
Content-Type: application/json

{
  "messages": [
    {"role": "user", "content": "Explain artificial intelligence"}
  ],
  "temperature": 0.7,
  "max_tokens": 256
}
```

**Response:**
```json
{
  "response": "Artificial intelligence (AI) refers to...",
  "metadata": {
    "model": "qwen2.5-0.5b-instruct",
    "tokens_generated": 150,
    "temperature": 0.7
  }
}
```

### Load Model
```http
POST /load_model
```

Forces model loading for warm-up or recovery scenarios.

## 🔧 Configuration

All settings are centralized in `src/config.py`:

```python
# Model Selection
MODEL_CONFIG = {
    "repository": "Qwen/Qwen2.5-0.5B-Instruct-GGUF",
    "preferred_variants": [
        "qwen2.5-0.5b-instruct-q4_k_m.gguf",  # Best balance
        "qwen2.5-0.5b-instruct-q4_0.gguf",    # Alternative
    ]
}

# LLM Settings
LLM_CONFIG = {
    "context_length": 2048,
    "temperature": 0.7,
    "max_tokens": 256
}

# Modal Platform
MODAL_CONFIG = {
    "app_name": "llm-service",
    "cpu_count": 8,
    "min_containers": 1
}
```

### Environment Variables

Override configuration with environment variables:

```bash
export LLM_TEMPERATURE=0.9
export LLM_MAX_TOKENS=512
export MODAL_MIN_CONTAINERS=2
```

## 💻 Usage Examples

### Basic Client

```python
from examples.client import LLMClient

# Initialize client
client = LLMClient("https://your-service.modal.run")

# Check health
health = client.health_check()
print(health)

# Send chat message
response = client.chat("Explain quantum computing")
print(response["response"])

# Multi-turn conversation
conversation = [
    {"role": "user", "content": "What is Python?"},
    {"role": "assistant", "content": "Python is a programming language..."},
    {"role": "user", "content": "What are its main features?"}
]
response = client.chat_conversation(conversation)
```

### 🎯 Cursor IDE Integration (Native Model Support)

**Add your custom LLM as a native model in Cursor IDE:**

#### Quick Setup:
1. **Deploy service**: `scripts\deploy.bat`
2. **Open Cursor Settings**: `Ctrl+,` → Extensions → Cursor → General  
3. **Set Base URL**: `https://your-username--llm-service-web-app.modal.run/v1`
4. **Set API Key**: Any dummy value (e.g., `dummy-key`)
5. **Select Model**: `qwen2.5-0.5b-instruct`

#### Test Integration:
```bash
# Verify OpenAI compatibility
python examples/test_openai_compatibility.py
```

**🎉 Your custom LLM will now appear as a native model option in Cursor alongside GPT-4!**

📚 **Detailed Guide**: [`docs/CURSOR_INTEGRATION_GUIDE.md`](docs/CURSOR_INTEGRATION_GUIDE.md)

#### Legacy API Integration:
```python
from examples.cursor_integration import CursorLLMHelper

helper = CursorLLMHelper("https://your-service.modal.run")
# Use for custom integrations and scripting
```

## 📊 Monitoring

### Health Monitoring
- **Status**: healthy, degraded, unhealthy
- **Model State**: Loading status and metadata
- **System Metrics**: Storage usage and availability

### Logging
- Structured logging with timestamps
- Error tracking and debugging information
- Performance metrics

### Modal Dashboard
Access your deployment metrics at: https://modal.com/dashboard

## 🛠️ Development

### Project Structure
```
modal-llm-service/
├── src/                    # Main application code
│   ├── __init__.py
│   ├── config.py          # Configuration management
│   ├── models.py          # Pydantic schemas
│   ├── llm_manager.py     # Model lifecycle
│   └── api.py             # FastAPI application
├── examples/              # Usage examples
│   ├── client.py          # API client
│   └── cursor_integration.py
├── scripts/               # Deployment scripts
│   ├── setup.bat          # Environment setup
│   ├── download.bat       # Model download
│   ├── deploy.bat         # Service deployment
│   └── test.bat           # Testing
├── docs/                  # Documentation
├── deploy.py              # Modal deployment
├── requirements.txt       # Dependencies
└── README.md             # This file
```

### Adding Features

1. **New Endpoints**: Add routes in `src/api.py`
2. **Model Changes**: Update `src/llm_manager.py`
3. **Configuration**: Modify `src/config.py`
4. **Validation**: Add schemas in `src/models.py`

### Testing

```bash
# Test health endpoint
curl https://your-service.modal.run/health

# Test chat endpoint
curl -X POST https://your-service.modal.run/chat \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Hello"}]}'

# Run example client
python examples/client.py
```

## 🐛 Troubleshooting

### Common Issues

**Model Not Loading**
```bash
# Check health status
curl https://your-service.modal.run/health

# Force model reload
curl -X POST https://your-service.modal.run/load_model
```

**Deployment Failures**
- Verify Modal authentication: `modal setup`
- Check quotas and limits in Modal dashboard
- Review deployment logs in Modal console

**Performance Issues**
- Use smaller model variants (q2_k, q3_k_m)
- Adjust `min_containers` for faster cold starts
- Monitor Modal resource usage

### Support

- **Modal Documentation**: https://modal.com/docs
- **Model Repository**: https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF
- **Issues**: Create issues in the project repository

## 📈 Scaling

### Production Considerations

- **Security**: Implement authentication and rate limiting
- **Monitoring**: Add application metrics and alerting
- **Caching**: Implement response caching for common queries
- **Multi-region**: Deploy across multiple Modal regions

### Performance Optimization

- **Model Selection**: Choose optimal quantization level
- **Container Settings**: Tune CPU allocation and scaling
- **Prompt Engineering**: Optimize prompts for better responses

## 📄 License

[Your License Here]

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests and documentation
5. Submit a pull request

---

**Built with ❤️ using Modal's serverless platform**