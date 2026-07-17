# INSTRUCTION.md - Complete Beginner's Guide

This guide assumes you have **never** used Python, Visual Studio Code, Git,
FastAPI, or the OpenAI API before. Follow every step in order. Nothing is
skipped.

> **Time needed:** about 30-45 minutes for a first-time setup.

---

## Table of contents

1. [Installing Python](#1-installing-python)
2. [Installing Visual Studio Code](#2-installing-visual-studio-code)
3. [Installing Git (optional)](#3-installing-git-optional)
4. [Installing required VS Code extensions](#4-installing-required-vs-code-extensions)
5. [Opening the project](#5-opening-the-project)
6. [Creating a virtual environment](#6-creating-a-virtual-environment)
7. [Activating the virtual environment](#7-activating-the-virtual-environment)
8. [Installing dependencies](#8-installing-dependencies)
9. [Creating the .env file](#9-creating-the-env-file)
10. [Obtaining API keys](#10-obtaining-api-keys)
11. [Configuring environment variables](#11-configuring-environment-variables)
12. [Running the application](#12-running-the-application)
13. [Opening the web interface](#13-opening-the-web-interface)
14. [Testing every feature](#14-testing-every-feature)
15. [Running automated tests](#15-running-automated-tests)
16. [Updating dependencies](#16-updating-dependencies)
17. [Project architecture](#17-project-architecture)
18. [Folder structure](#18-folder-structure)
19. [Common errors](#19-common-errors)
20. [Troubleshooting](#20-troubleshooting)
21. [FAQ](#21-faq)
22. [Security best practices](#22-security-best-practices)
23. [Next learning steps](#23-next-learning-steps)

---

## 1. Installing Python

The project requires **Python 3.12 or newer**.

### Windows

1. Go to <https://www.python.org/downloads/> in your browser.
2. Click the yellow **"Download Python 3.x.x"** button.
3. Run the downloaded installer.
4. **IMPORTANT:** On the first installer screen, check the box at the bottom
   that says **"Add python.exe to PATH"**. This step is easy to miss and
   causes most beginner problems if skipped.
5. Click **"Install Now"** and wait for it to finish.
6. Click **Close**.

### macOS

1. Go to <https://www.python.org/downloads/macos/> in your browser.
2. Download the latest **macOS 64-bit universal2 installer** for Python 3.12+.
3. Open the downloaded `.pkg` file and follow the installer prompts (Continue ->
   Continue -> Agree -> Install).
4. Enter your Mac password if asked.

### Verify the installation (both platforms)

Open a terminal:
- **Windows:** press `Win`, type `cmd`, press Enter.
- **macOS:** press `Cmd+Space`, type `Terminal`, press Enter.

Type this command and press Enter:

```bash
python --version
```

If that shows an error on macOS, try:

```bash
python3 --version
```

**Expected output** (version may differ slightly):

```
Python 3.12.3
```

If you see a version number starting with `3.12` or higher, you're done with
this step.

---

## 2. Installing Visual Studio Code

1. Go to <https://code.visualstudio.com/>.
2. Click the big **Download** button for your operating system.
3. Run the installer:
   - **Windows:** run the `.exe`, accept the agreement, keep all default
     options checked (especially "Add to PATH"), and click **Install**.
   - **macOS:** open the downloaded `.zip`, drag `Visual Studio Code.app`
     into your **Applications** folder.
4. Open VS Code once to confirm it launches.

---

## 3. Installing Git (optional)

Git is only needed if you want to clone this repository from GitHub or track
your own changes with version control. If you already have the project
folder on your computer (e.g. downloaded as a `.zip`), you can skip this step.

### Windows

1. Go to <https://git-scm.com/download/win>.
2. Download and run the installer.
3. Keep all default options and click **Next** through the installer, then
   **Install**.

### macOS

1. Open **Terminal**.
2. Type `git --version` and press Enter.
3. If Git isn't installed, macOS will prompt you to install the **Xcode
   Command Line Tools** - click **Install** and wait for it to finish.

### Verify

```bash
git --version
```

Expected output (version may differ):

```
git version 2.43.0
```

---

## 4. Installing required VS Code extensions

1. Open VS Code.
2. Click the **Extensions** icon in the left sidebar (it looks like four
   squares, one detached).
3. Search for and install each of the following (click **Install** on each):

| Extension                    | Publisher | Why you need it                          |
|-------------------------------|-----------|--------------------------------------------|
| Python                         | Microsoft | Python language support, debugging, run buttons |
| Pylance                        | Microsoft | Fast, accurate code intelligence           |

That's it - everything else this project needs runs from the terminal.

---

## 5. Opening the project

### If you have the folder already (downloaded/unzipped)

1. In VS Code, go to **File -> Open Folder...**.
2. Select the `travel-agent` folder (the one containing this
   `INSTRUCTION.md` file).
3. Click **Select Folder** (Windows) / **Open** (macOS).

### If you're cloning from GitHub with Git

1. Open a terminal.
2. Navigate to where you want the project to live, e.g.:
   ```bash
   cd Documents
   ```
3. Clone it:
   ```bash
   git clone <this-repository-url> travel-agent
   cd travel-agent
   ```
4. Open it in VS Code:
   ```bash
   code .
   ```

You should now see the file tree on the left showing folders like `app`,
`tests`, and files like `README.md`, `requirements.txt`, etc.

---

## 6. Creating a virtual environment

A **virtual environment** is an isolated Python installation just for this
project, so its dependencies don't clash with anything else on your computer.

1. In VS Code, open a terminal: **Terminal -> New Terminal** (or `` Ctrl+` ``).
2. Make sure you're in the project's root folder (you should see
   `requirements.txt` if you type `ls` / `dir`).
3. Run:

```bash
python -m venv .venv
```

On macOS, if `python` isn't found, use `python3` instead.

This creates a new hidden folder named `.venv` inside the project. This is
normal and expected - it will not be uploaded to GitHub (see `.gitignore`).

> **Tip:** You only need to do this step once. From now on, the `.venv`
> folder already exists and you can skip straight to activating it.

---

## 7. Activating the virtual environment

Every time you open a new terminal to work on this project, activate the
virtual environment first.

### Windows (Command Prompt)

```bat
.venv\Scripts\activate
```

### Windows (PowerShell)

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell blocks the script with a "running scripts is disabled" error,
run this once, then try again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### macOS / Linux

```bash
source .venv/bin/activate
```

**How do you know it worked?** Your terminal prompt will now start with
`(.venv)`, like:

```
(.venv) C:\Users\you\travel-agent>
```

---

## 8. Installing dependencies

With the virtual environment **activated** (see step 7), run:

```bash
pip install -r requirements.txt
```

This downloads and installs FastAPI, Uvicorn, the OpenAI SDK, and the other
packages this project needs. It should take under a minute on a normal
connection.

**Expected output (tail):**

```
Successfully installed fastapi-0.115.6 httpx-0.28.1 openai-1.59.6 ...
```

If you plan to run the automated tests too, also install:

```bash
pip install -r requirements-dev.txt
```

---

## 9. Creating the .env file

The project reads configuration (like your API key) from a file named
`.env` in the project root. It is **not** included in the repository (for
security - see [Security best practices](#22-security-best-practices)), so
you create it yourself from the provided template.

### Windows (Command Prompt)

```bat
copy .env.example .env
```

### macOS / Linux

```bash
cp .env.example .env
```

You should now see a new `.env` file in the VS Code file explorer.

> If you use the provided startup scripts (`Start App.bat` or
> `Start App (Mac).command`), this file is created for you automatically.

---

## 10. Obtaining API keys

This project requires one API key: your **OpenAI API key**.

1. Go to <https://platform.openai.com/signup> and create an account (or log
   in if you already have one).
2. Once logged in, go to <https://platform.openai.com/api-keys>.
3. Click **"Create new secret key"**.
4. Give it a name (e.g. `travel-agent-local`) and click **Create**.
5. **Copy the key immediately** - it starts with `sk-` and is only shown once.
6. You'll also need billing set up on your OpenAI account (Settings ->
   Billing) for API requests to succeed - the free ChatGPT plan does not
   include API access.

Keep this key secret. Treat it like a password - see
[Security best practices](#22-security-best-practices).

### Optional keys

The Weather, Maps, and Currency tools work out of the box with **no key
required** (they use free public APIs). `OPENWEATHER_API_KEY` and
`EXCHANGERATE_API_KEY` in `.env` are optional enhancements you can leave
blank.

---

## 11. Configuring environment variables

1. Open the `.env` file in VS Code (click it in the file explorer).
2. Find this line:
   ```
   OPENAI_API_KEY=sk-your-key-here
   ```
3. Replace `sk-your-key-here` with the key you copied in step 10, so it
   looks like:
   ```
   OPENAI_API_KEY=sk-abc123...your-real-key...xyz
   ```
4. Save the file (**Ctrl+S** / **Cmd+S**).

Everything else in `.env` already has a working default - you don't need to
change anything else to get started. See the comments in `.env.example` for
what each setting does.

---

## 12. Running the application

With the virtual environment activated and `.env` configured, run:

```bash
uvicorn app.main:app --reload
```

**Expected output:**

```
INFO:     Will watch for changes in these directories: [...]
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [...]
2026-07-17 10:00:00 | INFO | app.main | Starting Travel Agent (env=development)
INFO:     Started server process [...]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

Leave this terminal window open - closing it stops the server. To stop it
yourself, click into the terminal and press `Ctrl+C`.

> **Prefer not to use the terminal at all?** Double-click `Start App.bat`
> (Windows) or `Start App (Mac).command` (macOS) instead - see the
> [README](README.md) Quick Start section. Those scripts do steps 6-12 for
> you automatically every time.

---

## 13. Opening the web interface

With the server running, open your web browser and go to:

```
http://127.0.0.1:8000
```

You should see the **Voyager** chat interface, styled like a boarding pass,
with a message box at the bottom.

Two other useful URLs while the server is running:

| URL                                   | What it shows                          |
|-----------------------------------------|-------------------------------------------|
| `http://127.0.0.1:8000/api/docs`         | Interactive API documentation (Swagger)   |
| `http://127.0.0.1:8000/health`           | Health check - confirms the server is alive and whether your API key is configured |

---

## 14. Testing every feature

Type each of these into the chat box (press Enter or click **Send**) to
exercise every agent feature and tool:

| # | Feature to test          | Example message to send                                                              |
|---|----------------------------|------------------------------------------------------------------------------------------|
| 1 | Trip Planning                | `Plan a 5-day trip to Lisbon in October, budget $1500, flying from New York.`             |
| 2 | Destination Comparison       | `Compare Lisbon and Porto for a relaxing October trip on a $1500 budget.`                 |
| 3 | Budget Optimization          | `I have 2000 USD. How much is that in EUR, and how should I split it across a 5-day Lisbon trip?` |
| 4 | Packing Suggestions          | `What should I pack for Lisbon in October based on the forecast?`                          |
| 5 | Weather Analysis              | `What's the weather going to be like in Lisbon next week?`                                 |
| 6 | Travel Itinerary              | `Build me a day-by-day itinerary for 3 days in Lisbon.`                                    |
| 7 | Restaurant Suggestions        | `Suggest some restaurants in Lisbon for my trip.`                                          |
| 8 | Local Attractions              | `What are the best local attractions near Lisbon?`                                         |

After each reply, you should see small tags under the agent's message (e.g.
`get_weather`, `get_maps_info`) showing which tools it used - proof the
agent is calling real tools rather than guessing.

You can also inspect the raw request/response and try each tool directly
via the Swagger UI at `/api/docs`.

---

## 15. Running automated tests

The project ships with a full automated test suite that runs **offline**
(all external calls are mocked), so it works without an API key or internet
connection.

```bash
pip install -r requirements-dev.txt
pytest
```

**Expected output:**

```
............                                                             [100%]
12 passed in 1.2s
```

To also lint the code for style issues:

```bash
ruff check app tests
```

---

## 16. Updating dependencies

To check what's installed:

```bash
pip list
```

To update everything to the latest versions allowed by `requirements.txt`:

```bash
pip install --upgrade -r requirements.txt
```

To intentionally move to newer major versions, edit the version numbers in
`requirements.txt` yourself, then re-run `pip install -r requirements.txt`.
Always run `pytest` afterward to confirm nothing broke.

---

## 17. Project architecture

This project follows **Clean Architecture**: dependencies only point
*inward*, toward the domain.

```
 ┌─────────────────────────────────────────────┐
 │  api/            FastAPI routes, schemas       │  <- outermost: HTTP concerns
 ├─────────────────────────────────────────────┤
 │  infrastructure/  OpenAI client, HTTP tools     │  <- concrete adapters
 ├─────────────────────────────────────────────┤
 │  application/     AgentService, MemoryService   │  <- use-case orchestration
 ├─────────────────────────────────────────────┤
 │  domain/          Entities, Tool interface       │  <- innermost: pure business logic
 └─────────────────────────────────────────────┘
```

- **`domain`** never imports FastAPI, OpenAI, or httpx. It just defines
  entities (`ChatMessage`, `ConversationSession`) and the `Tool` interface.
- **`application`** implements the agent's behavior (the planning +
  tool-calling loop) using only `domain` abstractions.
- **`infrastructure`** provides real implementations: the OpenAI Responses
  API client, and each of the five tools (weather, maps, currency, hotel,
  flight).
- **`api`** exposes it all over HTTP with FastAPI, translating domain
  exceptions into HTTP status codes.

This separation means you could swap FastAPI for another web framework, or
OpenAI for another LLM provider, by only touching the outer layers.

---

## 18. Folder structure

```
travel-agent/
├── app/
│   ├── main.py # FastAPI app factory + startup/shutdown wiring
│   ├── config.py # Environment-variable settings (pydantic-settings)
│   ├── logging_config.py # Centralized logging setup
│   ├── domain/
│   │   ├── entities.py # ChatMessage, ConversationSession, etc.
│   │   ├── exceptions.py # Domain-level exceptions
│   │   └── ports.py # Abstract Tool interface
│   ├── application/
│   │   ├── agent_service.py # The planning + tool-calling loop
│   │   ├── memory_service.py # In-memory conversation session store
│   │   ├── tool_registry.py # Registers all available tools
│   │   └── prompts.py # System prompt / instructions
│   ├── infrastructure/
│   │   ├── openai_client.py # OpenAI Responses API wrapper
│   │   ├── http_client.py # Shared async HTTP client
│   │   └── tools/
│   │       ├── geocoding.py # Shared place-name -> coordinates helper
│   │       ├── weather_tool.py # Weather Tool (Open-Meteo)
│   │       ├── maps_tool.py # Maps Tool (geocode/distance/attractions/restaurants)
│   │       ├── currency_tool.py # Currency Tool (Frankfurter/ECB)
│   │       ├── hotel_tool.py # Hotel Recommendation Tool (demo data)
│   │       └── flight_tool.py # Flight Information Tool (demo data)
│   ├── api/
│   │   ├── deps.py # FastAPI dependency providers
│   │   ├── schemas.py # Pydantic request/response models
│   │   └── routes/
│   │       ├── health.py # GET /health
│   │       ├── agent.py # POST /api/v1/agent/chat
│   │       └── sessions.py # Session management endpoints
│   └── static/
│       ├── index.html # Chat UI shell
│       ├── styles.css # Chat UI styling
│       └── app.js # Chat UI client logic
├── tests/
│   ├── conftest.py # Shared pytest fixtures
│   ├── test_health.py # Health endpoint tests
│   ├── test_tools.py # Tool unit tests (mocked HTTP)
│   └── test_agent_service.py # Agent orchestration tests (mocked OpenAI)
├── requirements.txt # Production dependencies
├── requirements-dev.txt # + testing/linting dependencies
├── pyproject.toml # pytest & ruff configuration
├── .env.example # Documented environment variable template
├── .gitignore
├── README.md
├── INSTRUCTION.md # This file
├── LICENSE
├── Start App.bat # Windows one-click startup
└── Start App (Mac).command # macOS one-click startup
```

---

## 19. Common errors

| Error message                                                  | Cause                                             | Fix |
|-------------------------------------------------------------------|------------------------------------------------------|------|
| `'python' is not recognized as an internal or external command`   | Python isn't installed or wasn't added to PATH       | Reinstall Python and check "Add python.exe to PATH" (Windows), see [Section 1](#1-installing-python) |
| `ModuleNotFoundError: No module named 'fastapi'`                  | Dependencies not installed, or venv not activated     | Run steps [7](#7-activating-the-virtual-environment) then [8](#8-installing-dependencies) |
| `OPENAI_API_KEY is not configured`                                  | `.env` missing or key not set                          | See [Section 9](#9-creating-the-env-file) and [11](#11-configuring-environment-variables) |
| `503 Service Unavailable` from `/api/v1/agent/chat`                 | Same as above                                          | Same as above |
| `AuthenticationError` / `401` from OpenAI                            | API key is invalid, revoked, or has no billing set up   | Generate a new key at platform.openai.com and check billing |
| `Address already in use` / port 8000 busy                            | Another program is using port 8000                     | Run `uvicorn app.main:app --reload --port 8001` and open `http://127.0.0.1:8001` instead |
| PowerShell: `cannot be loaded because running scripts is disabled`   | Windows execution policy blocks activation scripts       | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once |
| macOS: `"Start App (Mac).command" cannot be opened`                   | macOS Gatekeeper blocking an unsigned script              | Right-click the file -> **Open** -> confirm **Open** in the dialog |
| Tests fail with network errors                                        | You're offline, or a firewall blocks outbound requests    | The test suite is fully mocked and should not need network - re-run `pytest -v` and check which test failed |

---

## 20. Troubleshooting

**The server starts but the chat says "OPENAI_API_KEY is not configured."**
-> Your `.env` file either doesn't exist or still has the placeholder value.
Redo [Section 9](#9-creating-the-env-file) and [11](#11-configuring-environment-variables), then restart the server.

**Nothing happens when I click Send in the chat UI.**
-> Open your browser's developer console (F12 -> Console tab) and look for
red error messages. Confirm the server terminal is still running without
errors. Confirm you're visiting `http://127.0.0.1:8000` (not `https://`).

**The page loads but looks unstyled (no colors/fonts).**
-> Check your internet connection - the page loads a Google Font over the
network with a fallback to your system font if that fails, but other assets
are served locally and should always work if the server is running.

**`pip install` fails with a permissions error.**
-> Make sure your virtual environment is activated (prompt starts with
`(.venv)`). Never use `sudo pip install` for this project.

**I made changes to the code but nothing changed in the browser.**
-> Make sure you started the server with `--reload` (as shown in
[Section 12](#12-running-the-application)), then refresh your browser tab.

**Still stuck?** Re-read the exact error message in the terminal - it
usually names the missing file or module. Search the [Common errors](#19-common-errors)
table above first.

---

## 21. FAQ

**Do I need a credit card?**
Yes, indirectly - OpenAI API usage requires billing to be set up on your
OpenAI account, even though costs for light personal testing are typically
just a few cents.

**Is my data sent anywhere besides OpenAI?**
The Weather, Maps, and Currency tools call free public APIs
(Open-Meteo, Wikipedia, Frankfurter) using only the place names / amounts
you ask about - no personal account data is sent. The Hotel and Flight
tools use only local demo data and make no external calls at all.

**Can I use a different AI model?**
Yes - change `OPENAI_MODEL` in `.env` to any OpenAI model that supports the
Responses API with function calling (e.g. `gpt-4.1`, `gpt-4.1-mini`,
`gpt-4o`).

**Does this store my conversation permanently?**
No. Conversations are kept in server memory only, and are cleared when the
server restarts or after `SESSION_TTL_MINUTES` of inactivity (default: 2
hours).

**Can I deploy this somewhere other than my laptop?**
Yes - it's a standard FastAPI app and can be deployed to any platform that
runs Python 3.12+ (e.g. a VPS, Render, Railway, Fly.io). Set the same
environment variables there instead of using a local `.env` file, and set
`APP_ENV=production`.

**Why do hotels and flights look repetitive/fake?**
By design - see the note in [README.md](README.md#features) about why those
two tools ship with clearly-labeled demo data instead of requiring paid API
signups.

---

## 22. Security best practices

- **Never commit your `.env` file.** It's already excluded via `.gitignore`,
  but always double-check before pushing to GitHub.
- **Never share your OpenAI API key** in chat messages, screenshots,
  screen-shares, or public repositories. Treat it like a password.
- If you ever accidentally expose a key, **revoke it immediately** at
  <https://platform.openai.com/api-keys> and generate a new one.
- Set spending limits on your OpenAI account (Settings -> Billing -> Usage
  limits) to avoid unexpected charges.
- Keep `CORS_ALLOW_ORIGINS=*` only for local development. If you deploy this
  publicly, restrict it to your actual frontend domain(s).
- Keep dependencies up to date (see [Section 16](#16-updating-dependencies))
  to receive security fixes.

---

## 23. Next learning steps

Once you're comfortable running the app, here's a suggested path to go
deeper:

1. **Read `app/application/agent_service.py`** - this is the heart of the
   agent's tool-calling loop; understanding it end-to-end will teach you how
   modern LLM agents work in general.
2. **Add a new tool** - copy the pattern in
   `app/infrastructure/tools/currency_tool.py` to add a new capability (e.g.
   a public-holiday lookup), register it in `app/application/tool_registry.py`,
   and add a test in `tests/test_tools.py`.
3. **Learn FastAPI** - official docs: <https://fastapi.tiangolo.com/>
4. **Learn Pydantic v2** - official docs: <https://docs.pydantic.dev/>
5. **Learn the OpenAI Responses API** - <https://platform.openai.com/docs/guides/responses>
6. **Learn Git properly** - try the interactive tutorial at
   <https://learngitbranching.js.org/> once you're ready to track your own changes.
7. **Learn automated testing with pytest** - <https://docs.pytest.org/>

Welcome to building with AI agents - happy travels!
