# ✈️ Travel Agent

[![CI](https://github.com/OlehDatsyk/travel-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/OlehDatsyk/travel-agent/actions/workflows/ci.yml)

> **Live demo:** [travel-agent-7564.onrender.com](https://travel-agent-7564.onrender.com) · **Repository:** [OlehDatsyk/travel-agent](https://github.com/OlehDatsyk/travel-agent)
>
> Hosted on Render's free plan, so the first visit after a quiet spell can take up to a minute while the service wakes up.

An AI travel agent built with **FastAPI**, **Clean Architecture**, and the **OpenAI
Responses API**. It plans trips, compares destinations, optimizes budgets,
suggests packing lists, analyzes weather, builds itineraries, and recommends
restaurants and local attractions - using real tool-calling against live data
sources (weather, geocoding, currency exchange) plus clearly-labeled demo
providers for hotels and flights.

New to Python/VS Code/Git entirely? Read **[INSTRUCTION.md](INSTRUCTION.md)**
instead - it walks through every step from a blank computer.

---

## Features

| Agent Feature            | Description                                                             |
|---------------------------|---------------------------------------------------------------------------|
| Trip Planning              | End-to-end day-by-day trip plans from a free-text request                |
| Destination Comparison     | Compares destinations on cost, weather, distance, and vibe               |
| Budget Optimization        | Uses live currency conversion to keep budget figures accurate            |
| Packing Suggestions        | Tailored to destination, season, and forecasted weather                  |
| Weather Analysis           | Current conditions + multi-day forecast, explained in plain language     |
| Travel Itinerary           | Clear, time-ordered day-by-day itineraries                               |
| Restaurant Suggestions     | Cuisine, price band, and rating for each suggestion                      |
| Local Attractions          | Nearby landmarks and points of interest                                  |

### Agent skills

- **Planning** - breaks multi-step requests into the right sequence of tool calls.
- **Reasoning** - synthesizes raw tool output into structured, practical advice.
- **Tool Calling** - never guesses facts a tool can verify.
- **Memory** - remembers destination, dates, budget, and preferences across turns
  of the same conversation (via OpenAI Responses API server-side state).

### Tools

| Tool                  | Backing data source                                             |
|------------------------|-------------------------------------------------------------------|
| Weather Tool            | [Open-Meteo](https://open-meteo.com/) (free, keyless)             |
| Maps Tool                | Open-Meteo geocoding + [Wikipedia GeoSearch](https://www.mediawiki.org/wiki/Extension:GeoData) (free, keyless) |
| Currency Tool            | [Frankfurter](https://frankfurter.dev/) / ECB reference rates (free, keyless) |
| Hotel Recommendation     | Deterministic demo data (swap in a real provider - see below)     |
| Flight Information       | Deterministic demo data (swap in a real provider - see below)     |

Hotel and flight data use a clearly-labeled illustrative/demo engine because
real providers (Amadeus, Duffel, Booking.com) require paid partner
credentials that aren't appropriate for a zero-signup, keyless-by-default
project. Both are implemented behind the same `Tool` interface, so swapping
in a real API only requires editing the `execute()` method of
`app/infrastructure/tools/hotel_tool.py` or `flight_tool.py` - no other code
needs to change.

---

## Architecture

Clean Architecture, dependency direction always points inward:

```
app/
├── domain/ # Entities, exceptions, and Tool port interface (zero framework deps)
├── application/ # Use-case orchestration: AgentService, MemoryService, ToolRegistry, prompts
├── infrastructure/ # Concrete adapters: OpenAI client, HTTP client, tool implementations
├── api/ # FastAPI layer: routes, Pydantic schemas, dependency providers
├── static/ # Zero-build vanilla HTML/CSS/JS web UI
├── config.py # Environment-driven settings (pydantic-settings)
├── logging_config.py # Centralized logging setup
└── main.py # FastAPI application factory + lifespan wiring
```

- **`domain`** depends on nothing else in the project.
- **`application`** depends only on `domain`.
- **`infrastructure`** implements `domain` ports (e.g. `Tool`).
- **`api`** wires everything together via FastAPI dependency injection and
  never imports `openai` or `httpx` directly.

The agent loop (in `app/application/agent_service.py`) calls the OpenAI
Responses API, executes any requested tool calls against the
`ToolRegistry`, feeds results back with `previous_response_id` for
memory, and repeats until a final answer is produced (bounded by
`AGENT_MAX_TOOL_ITERATIONS`).

---

## Quick start

```bash
git clone <this-repo-url> travel-agent
cd travel-agent
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then edit .env and set OPENAI_API_KEY
uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000** for the chat UI, or **http://127.0.0.1:8000/api/docs**
for interactive API docs (Swagger UI).

Prefer double-clicking a file instead of the terminal? Use
`Start App.bat` (Windows) or `Start App (Mac).command` (macOS) - see
[INSTRUCTION.md](INSTRUCTION.md) for the full beginner walkthrough.

---

## API reference (short version)

Full interactive docs are always available at `/api/docs` while the app is running.

| Method | Path                        | Description                          |
|--------|------------------------------|---------------------------------------|
| GET    | `/health`                     | Health check + config status           |
| POST   | `/api/v1/agent/chat`          | Send a message, get an agent reply     |
| GET    | `/api/v1/sessions`            | List active conversation sessions      |
| GET    | `/api/v1/sessions/{id}`       | Get a session's full transcript        |
| DELETE | `/api/v1/sessions/{id}`       | Delete a session                       |

Example:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/agent/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Plan a 5-day trip to Lisbon in October, budget $1500, flying from New York."}'
```

---

## Configuration

All configuration is via environment variables (see `.env.example` for the
full, documented list). Only `OPENAI_API_KEY` is required; everything else
has a sensible default.

---

## Testing

```bash
pip install -r requirements-dev.txt
pytest
```

Tests mock all external HTTP calls (OpenAI, weather, currency, geocoding),
so the suite runs fully offline and deterministically. GitHub Actions runs
`ruff check app tests` and `pytest` on every push and pull request to `main`.

## Linting

```bash
ruff check app tests
```

---

## Repository size

This repository is optimized to stay well under 25 MB: no committed virtual
environment, no binary assets (icons are inline SVG/emoji), no datasets, and
concise documentation. See `.gitignore` for excluded paths.

## License

MIT - see [LICENSE](LICENSE).
