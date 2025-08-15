# 🚀 Deployment Guide

Complete guide for deploying the Modal LLM Service to production.

## 📋 Pre-deployment Checklist

### Requirements
- [ ] Python 3.11+ installed
- [ ] Modal account created (free tier available)
- [ ] Git repository access
- [ ] Internet connection for model download

### Environment Setup
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] Modal CLI authenticated
- [ ] Configuration reviewed

## 🛠️ Step-by-Step Deployment

### Option 1: Automated Scripts (Recommended)


**Windows:**
```batch
# 1. Complete setup
scripts\setup.bat

# 2. Download models
scripts\download.bat

# 3. Deploy service
scripts\deploy.bat

# 4. Test deployment
scripts\test.bat
```

**Manual Commands:**
```bash
# 1. Setup environment
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m modal setup

# 2. Download models
modal run deploy.py::download_models

# 3. Deploy service  
modal deploy deploy.py

# 4. Test deployment
python examples\client.py
```

### Option 2: Step-by-Step Manual

1. **Environment Preparation**
   ```bash
   git clone <repository>
   cd modal-llm-service
   python -m venv venv
   venv\Scripts\activate  # Windows
   source venv/bin/activate  # Linux/Mac
   ```

2. **Install Dependencies**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. **Modal Authentication**
   ```bash
   python -m modal setup
   ```
   - Browser window will open
   - Sign in with your Modal account
   - Confirm authentication

4. **Configuration Review**
   - Edit `src/config.py` if needed
   - Set environment variables for overrides
   - Review resource allocation settings

5. **Model Download**
   ```bash
   modal run deploy.py::download_models
   ```
   - Downloads ~2GB of model files
   - Stores in Modal persistent volume
   - Only needs to be done once

6. **Service Deployment**
   ```bash
   modal deploy deploy.py
   ```
   - Builds container image
   - Deploys FastAPI application
   - Returns live service URL

7. **Verification**
   ```bash
   # Update service URL in examples/client.py
   python examples/client.py
   ```

## 🔧 Configuration Options

### Basic Configuration
```python
# src/config.py

# Model selection
MODEL_CONFIG = {
    "repository": "Qwen/Qwen2.5-0.5B-Instruct-GGUF",
    "preferred_variants": [
        "qwen2.5-0.5b-instruct-q4_k_m.gguf",  # Recommended
        "qwen2.5-0.5b-instruct-q4_0.gguf",
    ]
}

# Resource allocation
MODAL_CONFIG = {
    "cpu_count": 8,
    "min_containers": 1,    # Keep warm
    "max_containers": 10,   # Scale limit
}
```

### Environment Variables
```bash
# Override configuration
export LLM_TEMPERATURE=0.8
export LLM_MAX_TOKENS=512
export MODAL_MIN_CONTAINERS=2
```

### Performance Tuning

**For High Traffic:**
```python
MODAL_CONFIG = {
    "cpu_count": 16,
    "min_containers": 3,
    "max_containers": 20,
}
```

**For Cost Optimization:**
```python
MODAL_CONFIG = {
    "cpu_count": 4,
    "min_containers": 0,    # Cold start ok
    "max_containers": 5,
}

# Use lighter model
MODEL_CONFIG = {
    "preferred_variants": [
        "qwen2.5-0.5b-instruct-q2_k.gguf",  # Fastest
    ]
}
```

## 📊 Post-Deployment

### Verification Steps

1. **Health Check**
   ```bash
   curl https://your-service.modal.run/health
   ```

2. **API Test**
   ```bash
   curl -X POST https://your-service.modal.run/chat \
     -H "Content-Type: application/json" \
     -d '{"messages":[{"role":"user","content":"Hello"}]}'
   ```

3. **Load Test**
   ```bash
   python examples/client.py
   ```

### Monitoring Setup

1. **Modal Dashboard**
   - Visit https://modal.com/dashboard
   - Monitor resource usage
   - View logs and metrics

2. **Health Monitoring**
   - Set up periodic health checks
   - Monitor response times
   - Track error rates

3. **Alerting**
   - Configure Modal alerts
   - Set up external monitoring
   - Create notification channels

### Performance Optimization

1. **Model Selection**
   - q4_k_m: Best quality/speed balance
   - q4_0: Alternative 4-bit
   - q3_k_m: Lighter weight
   - q2_k: Fastest inference

2. **Container Settings**
   - Adjust CPU count based on load
   - Set min_containers for warm starts
   - Monitor memory usage

3. **Prompt Engineering**
   - Optimize prompt templates
   - Implement prompt caching
   - Use appropriate temperature settings

## 🐛 Troubleshooting

### Common Issues

**Deployment Fails**
```bash
# Check Modal authentication
modal apps list

# Verify account limits
# Review error logs in Modal dashboard
```

**Model Not Loading**
```bash
# Check volume contents
modal run deploy.py::health_check

# Force model reload
curl -X POST https://your-service.modal.run/load_model
```

**Performance Issues**
- Switch to lighter model variants
- Increase min_containers
- Optimize prompt length
- Check Modal resource limits

**Connection Errors**
- Verify service URL
- Check firewall settings
- Review Modal status page

### Debug Commands

```bash
# Check app status
modal app list

# View app logs
modal app logs <app-id>

# Check volume contents
modal volume list
modal volume ls llm-models

# Test locally
python -c "from src.config import get_config; print(get_config())"
```

## 🚀 Production Deployment

### Security Considerations

1. **API Authentication**
   ```python
   # Add to src/api.py
   from fastapi.security import HTTPBearer
   
   security = HTTPBearer()
   
   @app.post("/chat")
   async def chat(request: ChatRequest, token: str = Depends(security)):
       # Validate token
       pass
   ```

2. **Rate Limiting**
   ```python
   from slowapi import Limiter
   
   limiter = Limiter(key_func=get_remote_address)
   
   @app.post("/chat")
   @limiter.limit("10/minute")
   async def chat(request: Request, chat_request: ChatRequest):
       pass
   ```

3. **CORS Configuration**
   ```python
   # Restrict origins in production
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["https://your-domain.com"],
       allow_credentials=True,
       allow_methods=["POST", "GET"],
       allow_headers=["*"],
   )
   ```

### Scaling Strategy

1. **Multi-Region Deployment**
   - Deploy to multiple Modal regions
   - Implement load balancing
   - Use region-specific endpoints

2. **Caching Layer**
   - Implement Redis caching
   - Cache frequent responses
   - Use CDN for static content

3. **Monitoring & Alerting**
   - Set up application metrics
   - Configure alert thresholds
   - Implement health checks

### Maintenance

1. **Model Updates**
   ```bash
   # Update to newer model
   modal run deploy.py::download_models
   modal deploy deploy.py
   ```

2. **Configuration Changes**
   ```bash
   # Update configuration
   # Redeploy service
   modal deploy deploy.py
   ```

3. **Backup & Recovery**
   - Modal volumes are automatically backed up
   - Export model configurations
   - Document deployment procedures

## 📞 Support

- **Modal Documentation**: https://modal.com/docs
- **Community Support**: Modal Discord/Slack
- **Technical Issues**: Create repository issues
- **Performance Questions**: Check Modal dashboard metrics
