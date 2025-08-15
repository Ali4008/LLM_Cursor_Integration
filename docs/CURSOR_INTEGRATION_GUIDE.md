# 🎯 Cursor IDE Integration Guide

## Adding Your Custom LLM as a Native Model in Cursor

This guide shows you how to integrate your deployed Modal LLM service directly into Cursor IDE as a custom model provider, making it available as a native option alongside GPT-4 and other models.

---

## 🚀 Quick Setup

### Step 1: Deploy Your OpenAI-Compatible Service

First, ensure your service is deployed with OpenAI-compatible endpoints:

```bash
# Deploy the service (includes OpenAI compatibility)
scripts\deploy.bat
```

Your service will be available at: `https://your-username--llm-service-web-app.modal.run`

### Step 2: Configure Cursor IDE

1. **Open Cursor Settings**
   - Open Cursor IDE
   - Press `Ctrl+,` (Windows) or `Cmd+,` (Mac)
   - Navigate to **Extensions** → **Cursor** → **General**

2. **Set Custom API Configuration**
   - Find the **"Override OpenAI Base URL"** field
   - Enter your Modal service URL: `https://your-username--llm-service-web-app.modal.run/v1`
   - In **"OpenAI API Key"** field, enter any dummy value (e.g., `dummy-key`)

3. **Select Your Model**
   - In the **"Model"** dropdown, you should now see `qwen2.5-0.5b-instruct`
   - Select this as your active model

4. **Verify Connection**
   - Click the **"Verify"** button to test the connection
   - You should see a success message

---

## 🎯 Using Your Model in Cursor

### Chat with Your Model
1. Open Cursor's chat panel (`Ctrl+L` or `Cmd+L`)
2. Your custom model should now be available in the model selector
3. Start chatting with your deployed LLM!

### Code Assistance
Your model will now provide:
- Code completions
- Code explanations
- Bug fixes
- Code reviews
- Documentation generation

---

## 🔧 Advanced Configuration

### Custom Model Parameters

You can customize model behavior by modifying the deployment:

```python
# In deploy.py, modify these values in the OpenAI chat endpoint:
output = llm_instance(
    prompt=conversation,
    max_tokens=request.max_tokens,      # Adjust response length
    temperature=request.temperature,    # Adjust creativity (0.0-1.0)
    stop=["User:", "System:", "\n\n"]  # Customize stop sequences
)
```

### Multiple Model Variants

To add multiple model variants, modify the `/v1/models` endpoint:

```python
@app.get("/v1/models", response_model=OpenAIModelsResponse)
async def list_models():
    return OpenAIModelsResponse(
        data=[
            OpenAIModel(
                id="qwen2.5-0.5b-instruct-fast",
                created=int(time.time()),
                owned_by="modal-llm-service"
            ),
            OpenAIModel(
                id="qwen2.5-0.5b-instruct-creative",
                created=int(time.time()),
                owned_by="modal-llm-service"
            )
        ]
    )
```

---

## 🧪 Testing Your Integration

### Test OpenAI Compatibility

Use this Python script to verify your endpoints work:

```python
import requests

BASE_URL = "https://your-username--llm-service-web-app.modal.run"

# Test models endpoint
models_response = requests.get(f"{BASE_URL}/v1/models")
print("Available models:", models_response.json())

# Test chat completions
chat_response = requests.post(f"{BASE_URL}/v1/chat/completions", json={
    "model": "qwen2.5-0.5b-instruct",
    "messages": [
        {"role": "user", "content": "Write a Python function to reverse a string"}
    ],
    "temperature": 0.7,
    "max_tokens": 200
})
print("Chat response:", chat_response.json())
```

### Test in Cursor
1. Open a new file in Cursor
2. Type a comment like `# Write a function to calculate fibonacci numbers`
3. Press `Tab` to trigger code completion
4. Your custom model should generate the code!

---

## 🎛️ Model Selection in Cursor

After configuration, you'll see your custom model in Cursor's model selector alongside:
- GPT-4
- GPT-3.5-Turbo
- Claude
- **qwen2.5-0.5b-instruct** ← Your custom model!

---

## 💡 Use Cases

### Code Generation
```
Prompt: "Create a REST API endpoint for user authentication"
Your Model: Generates FastAPI/Flask code with authentication logic
```

### Code Review
```
Prompt: "Review this function for potential issues"
Your Model: Provides suggestions for optimization and bug fixes
```

### Documentation
```
Prompt: "Add docstrings to this class"
Your Model: Generates comprehensive documentation
```

### Debugging
```
Prompt: "Why is this code throwing a KeyError?"
Your Model: Analyzes and explains the issue with solutions
```

---

## 🔍 Troubleshooting

### Model Not Appearing in Cursor

**Problem**: Custom model not visible in Cursor's model dropdown

**Solutions**:
1. Verify the base URL ends with `/v1` (not `/v1/`)
2. Check that your service is running: `curl https://your-url/v1/models`
3. Restart Cursor IDE after configuration
4. Ensure API key field has any value (even dummy text)

### Connection Errors

**Problem**: "Failed to connect to custom provider"

**Solutions**:
1. Verify your Modal service is deployed and running
2. Test the `/v1/models` endpoint manually
3. Check Modal logs for any errors
4. Ensure your service URL is correct

### Slow Responses

**Problem**: Model responses are taking too long

**Solutions**:
1. Reduce `max_tokens` in your model configuration
2. Increase Modal's `min_containers` for faster cold starts
3. Use a smaller model variant (q2_k instead of q4_k_m)

---

## 🚀 Production Considerations

### Performance Optimization
- Set `min_containers=2` for faster response times
- Use model caching to avoid reloading
- Implement request queuing for high traffic

### Security
- Add API key authentication to your endpoints
- Implement rate limiting
- Use HTTPS (Modal provides this automatically)

### Monitoring
- Monitor Modal dashboard for usage metrics
- Set up alerts for high error rates
- Track response times and optimize accordingly

---

## 📊 Cost Management

### Modal Costs
- **Compute**: Only pay when model is active (~$0.10-0.50/hour)
- **Storage**: ~$0.10/GB/month for model files
- **Free Tier**: First $30/month is free

### Optimization Tips
- Use `min_containers=0` for development (slower startup)
- Use `min_containers=1+` for production (faster responses)
- Monitor usage in Modal dashboard

---

## 🎉 Success!

Once configured, you'll have:
- ✅ Your custom LLM available as a native Cursor model
- ✅ Full integration with Cursor's chat and completion features
- ✅ Cost-effective, scalable AI assistance
- ✅ Complete control over your AI model and data

Your team can now use your custom LLM directly within Cursor for:
- Code completion and suggestions
- Chat-based coding assistance
- Code review and optimization
- Documentation generation
- Bug fixing and debugging

**🏆 You've successfully created a custom AI coding assistant integrated directly into Cursor IDE!**



