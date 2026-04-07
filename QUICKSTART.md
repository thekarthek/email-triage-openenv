# Email Triage System - Quick Start Guide

## 5-Minute Setup

### 1. Clone/Download
```bash
cd "Email Triage System"
```

### 2. Create Environment File
```bash
cp .env.example .env
# Edit .env with your OpenAI API key and model name
```

Example `.env`:
```
API_BASE_URL=https://api.openai.com/v1
MODEL_NAME=gpt-4
API_KEY=sk-your-key-here
HF_TOKEN=hf_your-token-here
```

### 3. Install Dependencies
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Run Local Tests
```bash
python test_local.py
# Expected: All 3 tasks pass ✓
```

### 5. Run Baseline Inference
```bash
python inference.py
# Expected output:
# [START] event...
# [STEP] step 1...
# [STEP] step 2...
# ...
# [END] success=true, score=0.76...
```

---

## Docker Setup

### Build Image
```bash
docker build -t email-triage:latest .
```

### Run Container
```bash
docker run --env-file .env email-triage:latest
```

### Docker Compose
```bash
docker-compose up
```

---

## Validation Checklist

Before submitting:

- [ ] `python test_local.py` passes all tests
- [ ] `python inference.py` completes without errors
- [ ] `docker build .` succeeds
- [ ] `.env` file configured with valid API key
- [ ] README.md is comprehensive and clear
- [ ] All 3 tasks have working graders
- [ ] Baseline scores are reproducible

---

## Project Structure

```
Email Triage System/
├── openenv.yaml           ← OpenEnv specification
├── environment.py         ← Core environment logic
├── inference.py           ← Baseline agent script
├── test_local.py          ← Local validation tests
├── requirements.txt       ← Python dependencies
├── Dockerfile            ← Container specification
├── docker-compose.yml    ← Docker Compose config
├── validate.sh           ← Pre-submission validation
├── .env.example          ← Environment variables template
├── README.md             ← Full documentation
└── QUICKSTART.md         ← This file
```

---

## Running Individual Tasks

### Task 1: Basic Triage
```python
from environment import EmailTriageEnv
env = EmailTriageEnv("basic_triage")
obs = env.reset()
# Agent categorizes emails...
```

### Task 2: Priority & Sentiment
```python
from environment import EmailTriageEnv
env = EmailTriageEnv("priority_sentiment")
obs = env.reset()
# Agent categorizes, prioritizes, detects sentiment...
```

### Task 3: Intelligent Routing
```python
from environment import EmailTriageEnv
env = EmailTriageEnv("intelligent_routing")
obs = env.reset()
# Agent does all 5 tasks...
```

---

## Expected Results

- **basic_triage**: 0.85-0.95 with good agent
- **priority_sentiment**: 0.70-0.85 with good agent
- **intelligent_routing**: 0.50-0.70 with good agent
- **Average**: 0.70-0.80 across all tasks

---

## Troubleshooting

### ImportError: No module named 'openai'
```bash
pip install -r requirements.txt
```

### API_KEY not found
```bash
# Create .env file and set API_KEY
export API_KEY=sk-your-key-here
python inference.py
```

### Docker build fails
```bash
# Ensure Docker is installed and running
docker --version
docker build -t email-triage .
```

### Low baseline scores
- Check MODEL_NAME is valid (gpt-4, gpt-3.5-turbo, etc)
- Verify API key is correct
- Check inference.py logs for parsing errors

---

## Next Steps

1. **Test locally**: `python test_local.py`
2. **Run baseline**: `python inference.py`
3. **Deploy to HF Spaces**: Push repo to huggingface.co/spaces
4. **Submit**: Link HF Space to competition platform

---

## Support

Refer to README.md for:
- Full specification details
- Task definitions and scoring
- Reward function explanation
- OpenEnv validation guide
- HF Spaces deployment instructions

---

Happy traging! 🎉
