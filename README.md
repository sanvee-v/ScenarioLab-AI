# ScenarioLab AI – Generative AI-Powered Real-World Simulation Platform

> **College Capstone Project**: A full-stack web platform enabling users to master critical real-life conversations (job interviews, angry customer de-escalations, contract negotiations, team leadership dilemmas, and public speaking Q&A) through interactive roleplay with AI characters, capped by deep AI performance evaluation.

---

## 🌟 Key Features

1. **Attractive Modern AI SaaS Dashboard**:
   - Welcome banner & real-time simulation counters (Total runs, Average Score, Top Category).
   - Category launcher cards with customized real-world simulation presets.
   - Quick-access recent simulation history with scores.
   - Live backend & Gemini AI connection indicator.

2. **5 Core Simulation Categories**:
   - **Job Interview**: AI acts as a hiring manager or technical interviewer.
   - **Customer Handling**: AI acts as a dissatisfied, furious customer de-escalating outages or errors.
   - **Negotiation**: AI acts as a tough procurement director negotiating enterprise terms.
   - **Leadership**: AI acts as an overwhelmed or resistant team member with burnout/friction.
   - **Public Speaking**: AI acts as an inquisitive audience member or skeptical venture capitalist.

3. **Dynamic Scenario Customization & Generation**:
   - Difficulty tiers: *Beginner*, *Intermediate*, *Advanced*.
   - AI Character Demeanors: *Friendly*, *Professional*, *Strict*, *Challenging*.
   - Optional custom scenario prompt input.
   - Powered by **Google Gemini API** (`google-genai` SDK) to construct unique scenarios with character backstory, role, situation description, user objective, and in-character opening lines.

4. **Interactive In-Character Roleplay Chat**:
   - Full conversational memory sent to Gemini on each turn.
   - AI never breaks character or gives meta-feedback during the simulation.
   - Real-time animated typing indicator.
   - Collapsible user objective drawer reminder.
   - Keyboard support (`Enter` sends, `Shift+Enter` for multiline).

5. **Deep AI Performance Evaluation**:
   - Generates scores out of 100: **Overall Score**, **Communication**, **Clarity & Conciseness**, **Problem-Solving**, and **Professionalism & Composure**.
   - 3 Key Strengths extracted from actual conversation evidence.
   - 3 Areas for Improvement.
   - 3 Actionable Practical Next Tips.
   - Final evaluator feedback paragraph & suggested next scenario.
   - Collapsible full conversation transcript review.

6. **Browser localStorage History**:
   - Complete simulation sessions, scores, and evaluation reports saved locally.
   - Ability to review past evaluations anytime.
   - Delete single runs or clear full history with confirmation.

7. **Smart Fallback / Demo Mode**:
   - If no Gemini API key is configured yet, ScenarioLab AI seamlessly runs in a rich, realistic **Demo Simulation Mode** out-of-the-box so professors and classmates can evaluate the complete workflow immediately without setup hurdles.

---

## 🛠️ Technology Stack

- **Frontend**: Vanilla HTML5, Modern CSS3 (Flexbox/Grid, custom variables, smooth transitions), Vanilla JavaScript (ES6+ SPA architecture, fetch API, localStorage).
- **Backend**: Python 3.10+, FastAPI, Uvicorn, Pydantic, python-dotenv.
- **Generative AI**: Official Google GenAI SDK (`google-genai`).

---

## 📁 Project Structure

```
ScenarioLab-AI/
├── backend/
│   ├── main.py             # FastAPI REST API routes & static file hosting
│   └── gemini_service.py   # Gemini API integration (prompts, scenarios, chat, evaluation)
├── frontend/
│   ├── index.html          # Clean Single Page Application (SPA) layout
│   ├── style.css           # Modern dark SaaS theme (#0B1020, #172033, #8B5CF6, #06B6D4)
│   └── script.js           # Frontend state, API client, chat engine, localStorage
├── .env                    # Local environment variables (API keys)
├── .env.example            # Environment template
├── requirements.txt        # Python package dependencies
└── README.md               # Documentation & setup instructions
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.10 or newer installed ([python.org](https://www.python.org/downloads/)).
- Google Gemini API key (Free at [Google AI Studio](https://aistudio.google.com/)).

### 2. Installation

1. Navigate to the project root directory:
   ```bash
   cd ScenarioLab-AI
   ```

2. Create and activate a Python virtual environment (optional but recommended):
   ```bash
   # Windows (PowerShell)
   python -m venv venv
   .\venv\Scripts\Activate.ps1

   # macOS / Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```

### 3. Configure Gemini API Key

Open the `.env` file in the project root and add your Gemini API key:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
PORT=8000
HOST=127.0.0.1
```
*(Note: If left empty, ScenarioLab AI will automatically operate in Demo Simulation Mode).*

### 4. Run the Application

Start the backend server:
```bash
python backend/main.py
```
Or with uvicorn directly:
```bash
uvicorn backend.main:app --reload --port 8000
```

### 5. Access the Platform

Open your web browser and visit:
👉 **[http://localhost:8000](http://localhost:8000)**

*(The FastAPI server serves both the REST API and the frontend application seamlessly on port 8000).*

---

## 🔌 API Endpoints Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Service health status, API key detection, and model status |
| `POST` | `/api/generate-scenario` | Generates a scenario brief using Gemini or heuristic generator |
| `POST` | `/api/chat` | Conducts interactive roleplay in character using chat transcript |
| `POST` | `/api/evaluate` | Evaluates performance across 5 metrics with strengths, tips, and summary |

---

## 🎓 College Project Evaluation Checklist

- [x] Complete, functioning full-stack application (not a mock or wireframe).
- [x] Clear separation of concerns (Frontend HTML/CSS/JS, Backend FastAPI, AI Service).
- [x] Official `google-genai` Python SDK integration with fallback demo mode.
- [x] Secure handling: API key kept strictly in backend `.env`, never exposed to frontend.
- [x] Browser `localStorage` persistence for simulation history.
- [x] Responsive, modern dark UI adhering to specified color palette (`#0B1020`, `#172033`, `#8B5CF6`, `#06B6D4`, `#F8FAFC`).
