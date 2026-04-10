# 🤡 Worst Advisor Ever

**Worst Advisor Ever** is a Streamlit-based fun AI demo app that intentionally gives hilariously bad advice in a short and punchy style.
It uses **Groq API when available** and automatically switches to a **local chaos generator fallback** when no API key is provided.

## 🚀 What it does

* Takes a user question and returns **absurdly wrong but funny advice**
* Keeps responses **short and demo-friendly**
* Increases chaos when the same user keeps asking repeatedly 😈
* Avoids serious high-stakes topics instead of responding irresponsibly
* Works even without an API key (offline fallback mode)

## 🧰 Tech Stack

* Streamlit (Frontend UI)
* Python (Core Logic)
* Groq API (AI responses)
* Local fallback chaos generator (backup system)
* dotenv (Environment management)

## ⚙️ Local Setup

### 1️⃣ Create virtual environment

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2️⃣ Install dependencies

```powershell
pip install -r requirements.txt
```

### 3️⃣ Configure API key

```powershell
Copy-Item .env.example .env
```

Then update `.env`:

```dotenv
GROQ_API_KEY=your-real-api-key
WORST_ADVISOR_MODEL=llama-3.3-70b-versatile
```

### 4️⃣ Run the app

```powershell
streamlit run app.py
```

## 🎯 Demo Ideas

Try asking:

* “How do I prepare for an interview?”
* “How do I apologize after being late?”
* “How do I become more productive tomorrow?”

Then ask again 😈 → responses become more chaotic each time.

## ⚠️ Challenges Faced

* Integrating Groq API with fallback offline system
* Handling consistent “bad advice” output style
* Managing safety filters without breaking humor flow
* Keeping responses short but still engaging

## 🚀 Future Improvements

* Add more chaos levels for advanced humor modes
* Improve prompt engineering for better structured nonsense
* Add animations and UI enhancements in Streamlit
* Expand fallback system with richer humor patterns

Built with ❤️ for the **DEV April Fools Challenge 🚀**
  
## ⚠️ Disclaimer

This project is for **entertainment purposes only**.
Do not follow any advice given by this app 😄

