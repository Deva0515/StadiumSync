# StadiumGPT AI ⚽

**Your Smart AI Companion for FIFA World Cup 2026**

A Generative AI-enabled smart stadium assistant that enhances stadium operations and improves the fan experience for the FIFA World Cup 2026 - built for fans, organizers, volunteers and venue staff.

---

## Project Overview

StadiumGPT AI is a single-page web application that combines a conversational AI assistant (powered by Google Gemini) with live operational dashboards to help everyone inside a World Cup stadium: fans finding their seat, volunteers managing crowds, and staff monitoring venue health in real time.

> **Current mode:** this submission runs without a `GEMINI_API_KEY` configured, so the assistant answers using its built-in rule-based responder and offline translation tables (see [`translations.py`](translations.py)) instead of calling the live Gemini API. Every chat feature described below - gate lookup, translations, crowd queries, etc. - works fully in this mode. The Gemini integration itself is implemented and wired up in [`app.py`](app.py) (`call_gemini()`); dropping a valid key into the `GEMINI_API_KEY` environment variable switches the assistant to live, model-generated responses with no code changes. See [Installation](#installation) for how to add one.

## Problem Statement

Mega-events like the FIFA World Cup bring hundreds of thousands of fans from around the world into unfamiliar stadiums. Common pain points include:

- Fans get lost finding gates, restrooms, food courts or their seats.
- Long queues form at some gates while others stay empty, with no visibility for fans.
- Language barriers make it hard for international fans to get help.
- Accessibility needs (wheelchair routes, voice assistance) are often an afterthought.
- Venue staff lack a single real-time view of crowd, parking, medical and security status.
- Sustainability goals (recycling, energy use) are hard to track and communicate live.

## Solution

StadiumGPT AI addresses these problems with one unified, AI-powered platform:

- A **Gemini-powered chat assistant** answers natural-language questions about the stadium instantly, in multiple languages.
- A **live navigation map** and facility directory generate AI directions to any gate or amenity.
- A **crowd management dashboard** shows real-time gate crowd levels and wait times so fans (and staff) can choose the fastest way in.
- **Accessibility tools** (wheelchair routing, text-to-speech, large text mode) make the app usable for every fan.
- A **transportation panel** surfaces parking, metro and bus status with a recommended route.
- A **sustainability dashboard** tracks recycling bins, energy tips and waste diversion.
- An **admin dashboard** gives operations staff a single real-time snapshot of the whole venue.

## Features

### 1. AI Chat Assistant
- Integrates with the Google Gemini API, grounded in live stadium data, for model-generated answers once a key is configured.
- Answers questions like "Where is Gate B?", "Find nearest restroom", "Which gate has less crowd?", "Guide me to my seat", "Emergency exit?" and translation requests.
- Ships with a rule-based fallback responder and offline translation tables (`translations.py`) that run automatically when no API key is set - this is the mode active in this submission, and it covers every sample prompt below in all 5 supported languages.
- Voice-to-text input (browser Speech Recognition) and a typing animation for replies.

### 2. Stadium Navigation
- Visual stadium map with pins for gates, parking, food court, medical center, restrooms and emergency exits.
- Filterable facility directory.
- AI-generated turn-by-turn style directions to any selected location.

### 3. Crowd Management
- Reads live data from `stadium_data.json`.
- Color-coded crowd cards (green / yellow / red) per gate.
- Estimated wait times with animated progress bars.

### 4. Multilingual Assistant
- Supports English, Spanish, French, Arabic and Hindi.
- Chat language selector routes translation requests through Gemini.

### 5. Accessibility
- Wheelchair-accessible route generator.
- Voice assistance via browser text-to-speech (speak any message aloud).
- Large text mode toggle for improved readability.
- Emergency contact numbers always visible.

### 6. Sustainability
- Nearby recycling bin fill levels.
- Rotating energy-saving tips.
- Live waste monitoring donut chart (recycled vs landfill).

### 7. Transportation
- Live parking availability.
- Metro and bus status with next-arrival times.
- AI-style best-route recommendation.

### 8. Admin Dashboard
- Current crowd occupancy, parking, medical alerts, security alerts, transportation status, weather and overall system health - all in one glanceable card grid.

## Technology Stack

**Frontend**
- HTML5
- CSS3 (glassmorphism, gradients, animations, responsive design)
- Vanilla JavaScript (Fetch API, async/await, no frameworks)

**Backend**
- Python 3
- Flask

**AI**
- Google Gemini API (`google-generativeai` SDK), with a graceful rule-based fallback when no key is set.

## Folder Structure

```
StadiumSync/
│
├── app.py                 # Flask app: routes, Gemini integration, fallback logic
├── translations.py         # Offline multilingual phrase tables for the chat fallback
├── requirements.txt        # Python dependencies
├── Procfile                 # Production start command (gunicorn) for deployment
├── README.md
├── stadium_data.json       # Sample stadium dataset (gates, facilities, crowd, transport...)
│
├── templates/
│   └── index.html          # Single-page app markup (all sections)
│
├── static/
│   ├── style.css            # FIFA-inspired gradient / glassmorphism styling
│   ├── script.js            # All frontend interactivity
│   └── images/              # Image assets
│
├── tests/
│   └── test_app.py          # pytest suite: routes, fallback responder, security, caching
│
└── screenshots/             # App screenshots for documentation
```

## Backend API

| Method | Endpoint      | Description                                             |
|--------|---------------|-----------------------------------------------------------|
| GET    | `/`           | Serves the single-page frontend                          |
| GET    | `/crowd`      | Returns live gate crowd levels + summary                 |
| POST   | `/chat`       | Accepts `{ "message": "..." }`, returns AI reply          |
| GET    | `/dashboard`  | Returns admin, transportation and sustainability data     |
| GET    | `/navigation` | Returns gates + facilities used by the navigation map     |

### Sample crowd data

| Location | Status         |
|----------|----------------|
| Gate A   | High crowd     |
| Gate B   | Medium crowd   |
| Gate C   | Low crowd      |
| Parking  | 65% Full       |
| Medical  | Available      |
| Metro    | Running        |
| Bus      | Running        |

## Installation

1. Clone or download this repository, then move into the project folder:
   ```bash
   cd StadiumSync
   ```

2. (Recommended) Create and activate a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS / Linux
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set your Gemini API key as an environment variable (optional but recommended - the app works with a smart fallback even without it):
   ```powershell
   # Windows PowerShell
   $env:GEMINI_API_KEY="your-key-here"
   ```
   ```bash
   # macOS / Linux
   export GEMINI_API_KEY="your-key-here"
   ```

## How to Run

```bash
python app.py
```

Then open **http://localhost:5000** in your browser.

### Troubleshooting: chat/dashboards don't load on macOS

If the page itself loads but the chat replies with "Connection issue" and the
dashboards stay empty, macOS's **AirPlay Receiver** is likely squatting on
port 5000 and intercepting the requests. Fix either by:

- Running on a different port: `PORT=5001 python app.py`, then open
  `http://localhost:5001`, or
- Disabling it: System Settings -> General -> AirDrop & Handoff -> turn off
  **AirPlay Receiver**.

## Testing

The backend has a pytest suite covering every route, the offline multilingual
fallback responder (all 5 languages), in-memory data caching, rate limiting
and security headers:

```bash
pytest tests/ -v
```

## Security & Production Notes

- Debug mode is **off by default** (`app.run(debug=False, ...)`); it only
  turns on locally if you explicitly set `FLASK_DEBUG=true`, since Flask's
  debug mode exposes a code-executing debugger and must never run in
  production.
- `/chat` is rate-limited (20 requests/minute per client) to prevent abuse.
- Responses include baseline security headers (`X-Content-Type-Options`,
  `X-Frame-Options`, `Content-Security-Policy`, `Referrer-Policy`).
- Production deployments should run via `gunicorn app:app` (see `Procfile`),
  not the Flask dev server started by `python app.py`.

## Sample Chatbot Prompts

Try asking StadiumGPT AI:

- "Where is Gate B?"
- "Find nearest restroom."
- "Translate Welcome into Spanish."
- "Which gate has less crowd?"
- "Guide me to my seat."
- "Emergency exit?"
- "How full is the parking lot?"
- "Is the metro running?"

## Future Scope

- Integrate live ticketing data for personalized seat-to-gate directions.
- Real-time crowd sensing via camera/IoT feeds instead of sample data.
- Push notifications for gate congestion and gate changes.
- Native mobile app with offline stadium maps.
- Integration with city transit APIs for live metro/bus tracking.
- Expand language support and add automatic language detection.

## Screenshots

Add screenshots of the running application to the `screenshots/` folder:

- `screenshots/home.png` - Hero / landing section
- `screenshots/chatbot.png` - AI chat assistant in action
- `screenshots/crowd.png` - Crowd management dashboard
- `screenshots/admin.png` - Admin dashboard

## License

This project is released under the MIT License. Built for hackathon and educational demonstration purposes.
