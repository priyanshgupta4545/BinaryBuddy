# BinaryBuddy — The AI Learning Companion

**BinaryBuddy** is an AI-powered interactive learning companion that **teaches rather than simply tells**. Built for learners practicing Binary Search, it evaluates written step-by-step traces against an official Concept Card using Google's Gemini API, detects misconceptions, and guides learners through a strict 3-turn Socratic flow.

---

## Project Description (150 words max)

BinaryBuddy is an interactive AI learning companion built to teach Binary Search through guided reasoning instead of instant answers. Learners trace Binary Search on a visible sorted array `[3, 8, 12, 17, 23, 31, 38, 42, 56]` for target `31`, explaining initial boundaries, each midpoint inspection, boundary updates, final index, and total comparisons. A Python Flask backend securely calls the Gemini API to evaluate the learner's explanation against a grounded Concept Card, identify misconceptions, and enforce a strict 3-turn tutoring flow with at most one neutral clarification and two progressive hints. Prompt-injection and off-topic inputs are safely redirected without leaking solutions. At the end of each run, BinaryBuddy awards a clear, evidence-based understanding label (`Demonstrated Understanding`, `Developing`, or `Getting Started`) and recommends one concrete next step.

---

## Architecture Overview (Beginner-Friendly)

- **`app.py` (Python + Flask)**: The web server. It serves the webpage and handles `/api/chat`, `/api/show-solution`, `/api/reset`, and `/api/state`. It keeps each learner's progress in an anonymous session (no personal data collected).
- **`tutor_engine.py` (Python + Gemini API)**: The brain of BinaryBuddy. It stores the Concept Card, checks for empty/prompt-injection/show-solution inputs, calls Gemini securely from the server using `requests`, enforces the 3-turn/2-hint/1-clarification state machine, and provides a clearly labeled fallback if the AI provider is unavailable.
- **`templates/index.html` (HTML5)**: The structure of the learning dashboard (practice array, turn stepper, hints panel, understanding summary, Concept Card, and chat box).
- **`static/css/style.css` (CSS3)**: Soft blue and purple styling, rounded cards, accessible contrast, and responsive layout.
- **`static/js/app.js` (JavaScript)**: Sends your explanations to Flask, updates the turn progress indicator, renders chat bubbles, and handles **Show Solution** and **Start New Run**.

For details on the AI prompt design, see [docs/AI_PROMPT_ARCHITECTURE.md](docs/AI_PROMPT_ARCHITECTURE.md).

---

## Local Setup Instructions

### 1. Clone or open the project folder
```bash
cd BinaryBuddy
```

### 2. Create a virtual environment and install dependencies
```bash
python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure environment variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Open `.env` and add your free Gemini API key from Google AI Studio:
```env
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
FLASK_SECRET_KEY=any_random_secret_string
```

### 4. Run the application
```bash
python app.py
```
Open your browser and go to: `http://127.0.0.1:5000`

### 5. Run automated tests
```bash
python -m unittest discover -s tests -v
```

---

## Free-Tier Deployment Guide (Render)

1. Push this repository to a **public GitHub repository** (verify `.env` is ignored via `.gitignore`).
2. Create a free account at [render.com](https://render.com) and click **New + -> Web Service**.
3. Connect your GitHub repository and configure:
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
4. Under **Environment Variables**, add:
   - `GEMINI_API_KEY` = your Gemini API key
   - `GEMINI_MODEL` = `gemini-2.5-flash`
   - `FLASK_SECRET_KEY` = a random secret string
5. Click **Create Web Service**. Render will build and give you a live HTTPS URL for free!

---

## 3-Minute Hackathon Presentation Pitch

> **[0:00 – 0:30 | The Problem]**  
> Most AI tools today are answer machines. When a student asks a chatbot about Binary Search, it immediately dumps the full solution—creating an illusion of learning without real understanding.
>
> **[0:30 – 1:15 | The Solution: BinaryBuddy]**  
> Meet **BinaryBuddy**, an AI learning companion that teaches rather than simply tells. On our clean dashboard, the learner sees a sorted array `[3, 8, 12, 17, 23, 31, 38, 42, 56]` and target `31`, and must explain the algorithm step-by-step in their own words.
>
> **[1:15 – 2:15 | How It Works Under the Hood]**  
> BinaryBuddy combines **Gemini AI** with a **strict 3-turn Python state machine**:
> - Gemini evaluates the learner's reasoning against a grounded Concept Card to spot exact misconceptions and missing steps.
> - Our backend strictly enforces at most 3 turns, 1 neutral clarification question, and 2 progressive hints—never leaking the answer early.
> - It resists prompt injection, keeps API keys safely on the server, and includes a clearly labeled fallback if the AI provider is ever unavailable.
> - At the end of a run, learners receive an evidence-based understanding label—`Demonstrated Understanding`, `Developing`, or `Getting Started`—plus one tailored next step.
>
> **[2:15 – 3:00 | Live Demo & Impact]**  
> *(Show a quick 2-turn demo: submit a partial answer -> get Hint 1 -> submit the complete trace -> earn "Developing" + next step.)*  
> BinaryBuddy turns passive AI chatting into active, measurable algorithmic thinking—built with a lightweight, free-tier Python and Gemini stack anyone can deploy in minutes.
