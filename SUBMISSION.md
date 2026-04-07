# Email Triage System - Hugging Face Spaces Deployment Guide

## Pre-Deployment Checklist

- [ ] All local tests pass: `python test_local.py`
- [ ] Baseline script runs: `python inference.py`
- [ ] Docker builds successfully: `docker build .`
- [ ] `.env` file is properly configured
- [ ] README.md is complete
- [ ] All required files present:
  - `openenv.yaml`
  - `environment.py`
  - `inference.py`
  - `Dockerfile`
  - `requirements.txt`

## Step-by-Step Deployment

### 1. Create Hugging Face Space

Visit https://huggingface.co/spaces/new and create a new space:

- **Space name**: `email-triage-openenv` (can be custom)
- **Owner**: Your organization
- **License**: MIT (or your choice)
- **Space SDK**: Docker
- **Visibility**: Public (for competition)

### 2. Prepare Repository

```bash
# Initialize git repository
git init
git add .
git commit -m "Email Triage OpenEnv - Initial commit"
```

### 3. Add HF Remote & Push

```bash
# Add Hugging Face remote
git remote add space https://huggingface.co/spaces/YOUR_USERNAME/email-triage-openenv

# Push to Space
git push -u space main
```

(Replace `YOUR_USERNAME` with your HF username)

### 4. Configure Secrets

In the Space settings page (`https://huggingface.co/spaces/YOUR_USERNAME/email-triage-openenv/settings`):

Add the following secrets:

| Variable | Value |
|----------|-------|
| `API_BASE_URL` | `https://api.openai.com/v1` |
| `MODEL_NAME` | `gpt-4` |
| `API_KEY` | Your OpenAI API key |
| `HF_TOKEN` | Your HF token (optional) |

**How to add secrets:**
1. Go to Space Settings
2. Scroll to "Repository secrets"
3. Click "Add secret"
4. Enter variable name and value
5. The Space will automatically rebuild

### 5. Verify Deployment

```bash
# Check if Space is running
curl https://huggingface.co/spaces/YOUR_USERNAME/email-triage-openenv/api/

# Should return 200 OK if Space is up
```

### 6. Monitor Logs

In Space settings, view "Logs" to see:
- Container build progress
- Startup logs
- Inference script output
- Any errors

## Common Issues & Solutions

### "Docker build failed"

**Problem**: Dockerfile has syntax errors or missing dependencies

**Solution**:
```bash
# Test locally first
docker build .
# Fix any errors shown
git commit -am "Fix Dockerfile"
git push space main
```

### "Secrets not found"

**Problem**: Environment variables not being read

**Solution**:
```bash
# Verify secrets are set in Space Settings
# Check inference.py correctly reads from os.getenv()
# Rebuild Space: Settings → Restart Space
```

### "API Key authentication failed"

**Problem**: Invalid or out-of-date API key

**Solution**:
```bash
# Update API_KEY secret in Space Settings
# Make sure key is correct format: sk-...
# For HF endpoints, verify API_KEY and HF_TOKEN both set
```

### "Out of memory / timeout errors"

**Problem**: Environment too large for default Space resources

**Solution**:
- This environment is optimized for 2vCPU, 8GB RAM (standard Space)
- If issues persist, upgrade Space type in Settings
- Or optimize environment by reducing email dataset

## Testing on HF Space

Once deployed, verify:

```bash
# Run inference on Space
curl -X POST https://huggingface.co/spaces/YOUR_USERNAME/email-triage-openenv/call/step \
  -H "Content-Type: application/json" \
  -d '{"category": "work", "priority": "high", "sentiment": "neutral"}'
```

Expected response: JSON with reward, done, observation

## Continuous Deployment

To update your Space:

```bash
# Make changes locally
# Test: python test_local.py
git add .
git commit -m "Update environment logic"
git push space main
# Space automatically rebuilds and deploys
```

## Rollback

If something breaks:

```bash
# Revert to previous commit
git revert HEAD
git push space main
# Space reverts to previous state
```

## Space Settings Recommendations

In Space Settings, set:

- **Persistent storage**: Disabled (not needed)
- **Ephemeral storage**: Enabled (default)
- **Resource**: CPU (default 2vCPU, 8GB) - matches competition requirements
- **Allow duplicates**: Enabled (let others fork)
- **Sync with Git**: Enabled (for continuous updates)

## Monitoring & Debugging

### View Space Logs
```bash
# SSH into Space (if enabled)
# Or use HF CLI
huggingface-cli space-pin email-triage-openenv
```

### Check Resource Usage
Settings → Health check shows:
- CPU usage
- Memory usage
- Uptime
- Last activity

### Common Log Patterns

✓ **Success**:
```
[START] task=intelligent_routing, model=gpt-4...
[STEP] step=1, reward=0.85, done=false
[END] success=true, score=0.78...
```

✗ **API Error**:
```
[DEBUG] Model request failed: 401 Unauthorized
Falling back to default action...
```

✗ **Out of Memory**:
```
MemoryError: Unable to allocate 4.2 GiB...
Consider upgrading Space resources
```

## Production Considerations

1. **API Costs**: OpenAI calls will consume API credits. Set up usage monitoring.

2. **Rate Limits**: Implement backoff for API calls if needed.

3. **Error Handling**: The inference script gracefully handles API failures with defaults.

4. **Logging**: All events logged to stdout in [START], [STEP], [END] format.

5. **Privacy**: No email data stored; all emails are synthetic and non-recoverable.

## Support & Questions

- **Hugging Face Docs**: https://huggingface.co/docs/hub/spaces
- **OpenEnv Docs**: https://github.com/openenv-framework/spec
- **Issues**: Create issue in your Space repository

---

## Submission Instructions (For Competition)

Once your Space is deployed:

1. **Test it works**:
   - Run baseline: `python inference.py` (copy logs)
   - Verify output format matches [START], [STEP], [END]

2. **Submit to competition**:
   - Link: `https://huggingface.co/spaces/YOUR_USERNAME/email-triage-openenv`
   - Baseline scores: (paste from inference.py output)
   - Brief description

3. **Double-check**:
   - Space is public
   - Dockerfile builds
   - Baseline script runs
   - 3+ tasks with graders present
   - README is complete

---

**You're ready to deploy! 🚀**

```bash
git push space main
```

Check your Space logs to confirm the deployment was successful.
