# Worst Advisor Ever

Worst Advisor Ever is a Streamlit demo app that intentionally generates hilariously bad advice in a short, punchy style. It uses Groq when an API key is present and falls back to a local chaos generator when it is not.

## What it does

- takes a user question and returns absurdly wrong advice
- keeps answers short for better live demos
- ramps up the chaos when the same user keeps asking
- refuses serious high-stakes topics instead of joking dangerously
- works even without Groq thanks to a built-in local fallback

## Stack

- `app.py` - polished Streamlit UI
- `advisor.py` - Groq integration, fallback logic, and safety filter
- `requirements.txt` - Python dependencies
- `.env.example` - local configuration template

## Local setup

Use Python 3.11 or newer.

### 1. Create and activate a virtual environment

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure Groq

```powershell
Copy-Item .env.example .env
```

Then edit `.env`:

```dotenv
GROQ_API_KEY=your-real-api-key
WORST_ADVISOR_MODEL=llama-3.3-70b-versatile
```

If you skip the API key, the app still runs in local fallback mode.

### 4. Run the app

```powershell
streamlit run app.py
```

## Demo idea

Ask harmless questions like:

- `How do I prepare for an interview?`
- `How should I apologize after being late?`
- `How do I become more productive tomorrow?`

Then repeat a few times to show the response style getting more chaotic.

## Notes

- This version does not use Hindsight.
- The repo has been cleaned so the active app path is only Groq plus local fallback.
