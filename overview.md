# Yuki AI — Full Project Overview

## Summary

Yuki AI (package name: `windows-use`) is an AI-powered Windows automation agent that interacts with the OS at the GUI layer. It can open apps, click buttons, type text, execute shell commands, and capture UI state — all driven by natural language through Google Gemini.

**Stack**: Python 3.13 backend + Next.js 15 frontend  
**Platform**: Windows 7–11  
**LLM**: Google Gemini (gemini-2.0-flash)  
**Version**: 0.6.0  

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    User Interfaces                        │
├──────────┬──────────────┬────────────┬──────────────────┤
│ CLI      │ Web UI       │ GUI App    │ Voice CLI        │
│ main.py  │ api_server + │ gui_app.py │ main_stt.py      │
│          │ frontend/    │            │                  │
└────┬─────┴──────┬───────┴─────┬──────┴────────┬─────────┘
     │            │             │               │
     └────────────┴─────────────┴───────────────┘
                          │
              ┌───────────▼───────────────┐
              │   windows_use/agent/      │
              │   (Agent Service + Tools) │
              └───────────┬───────────────┘
                          │
          ┌───────────────┼───────────────┐
          │               │               │
┌─────────▼──────┐ ┌─────▼──────┐ ┌──────▼──────┐
│ LLM Provider   │ │ Desktop    │ │ Tree        │
│ (Gemini API)   │ │ (Win UI)   │ │ (Elements)  │
└────────────────┘ └────────────┘ └─────────────┘
```

---

## Entry Points

| File | Purpose | How to Run |
|------|---------|-----------|
| `main.py` | CLI with text/voice input, conversation, mid-task interruption | `python main.py` or `python main.py --voice` |
| `api_server.py` | FastAPI REST server for the web frontend (port 8000) | `python api_server.py` |
| `gui_app.py` | Native Tkinter desktop GUI | `python gui_app.py` |
| `main_stt.py` | Voice-first CLI with Deepgram STT | `python main_stt.py` |

---

## Core Package: `windows_use/`

### `windows_use/agent/` — AI Agent Core

| File | Description |
|------|-------------|
| `__init__.py` | Exports `Agent` class |
| `service.py` | **Main Agent class** — orchestrates LLM calls, tool execution, conversation, pause/resume, cooperative stop |
| `llm_provider.py` | Creates Gemini LLM instances, loads API keys from env/config |
| `state.py` | `AgentState` TypedDict (steps, messages, input/output, errors) |
| `memory.py` | `MemoryManager` — stores successful task solutions for reuse |
| `performance.py` | `PerformanceMonitor` — tracks timing of operations |
| `logger.py` | `AgentLogger` — session logging, STT input logging |
| `streaming_service.py` | `StreamingAgent` — emits real-time status updates |
| `streaming_wrapper.py` | `StreamingAgentWrapper` — wraps agent for SSE streaming to frontend |
| `stt_service.py` | `STTService` — Deepgram speech-to-text with trigger word detection |
| `tts_service.py` | `TTSService` — ElevenLabs text-to-speech |
| `utils.py` | `extract_agent_data()` — parses LLM XML responses |
| `views.py` | `AgentData` — parsed action/thought data model |

#### `windows_use/agent/prompt/` — LLM Prompt Templates

| File | Description |
|------|-------------|
| `system.md` | System prompt defining agent behavior and capabilities |
| `action.md` | Prompt for selecting the next action/tool |
| `observation.md` | Prompt for interpreting tool results |
| `answer.md` | Prompt for formatting final answers |
| `service.py` | `Prompt` class with static methods to load/format prompts |

#### `windows_use/agent/tools/` — Available Tools

| File | Description |
|------|-------------|
| `__init__.py` | Registers all tools: click, type, launch, shell, clipboard, done, shortcut, scroll, drag, move, key, wait, scrape, switch, resize, human, system |
| `service.py` | Tool implementations + optimization functions (click delay, typing speed, launch delay) |
| `views.py` | Pydantic models: `Click`, `Type`, `Scroll`, `Execute`, `Done`, `Clipboard`, etc. |

#### `windows_use/agent/registry/` — Tool Registry

| File | Description |
|------|-------------|
| `service.py` | `Registry` class — manages available tools, generates tool prompts for LLM |
| `views.py` | `Tool` and `ToolResult` data models |

---

### `windows_use/desktop/` — Desktop State Management

| File | Description |
|------|-------------|
| `__init__.py` | Module exports |
| `service.py` | `Desktop` class — captures desktop state (apps, windows, screenshots), caching for performance |
| `views.py` | `App`, `Size`, `DesktopState` data models |
| `config.py` | Configuration constants |

---

### `windows_use/tree/` — UI Element Tree Detection

| File | Description |
|------|-------------|
| `__init__.py` | Module exports |
| `service.py` | `Tree` class — extracts UI element tree via Windows UIAutomation |
| `precise_detection.py` | `PreciseElementDetector` — app-specific element detection (e.g., Calculator) |
| `views.py` | `TreeState`, `BoundingBox`, `TreeElementNode`, `TextElementNode`, `ScrollElementNode` |
| `utils.py` | `random_point_within_bounding_box()` — click coordinate calculation |
| `config.py` | Configuration constants |

---

### `windows_use/tracking/` — Activity Tracking (Placeholder)

Currently empty (only `__pycache__`). Intended for future activity tracking features.

---

## Frontend: `frontend/`

### Pages (`frontend/src/app/`)

| File | Description |
|------|-------------|
| `layout.tsx` | Root layout — Montserrat font, dark theme, ApiKeyProvider, grid background |
| `page.tsx` | Landing page — hero section, branding, quick-start input |
| `chat/page.tsx` | **Main chat interface** — streaming responses, workflow visualization, voice mode, session management |
| `settings/page.tsx` | Settings — API key config (Gemini, ElevenLabs, Deepgram), audio devices, system status |
| `agent-settings/page.tsx` | Agent behavior settings — detection methods, cache timeout, max steps |
| `globals.css` | Global Tailwind styles |

### Components (`frontend/src/components/`)

| Directory | Description |
|-----------|-------------|
| `layout/Sidebar.tsx` | Navigation sidebar used across pages |
| `theme-provider.tsx` | next-themes dark/light mode provider |
| `ui/` (61 files) | Full Radix UI component library: accordion, alert-dialog, avatar, badge, button, calendar, card, carousel, chart, checkbox, collapsible, command, context-menu, dialog, drawer, dropdown-menu, form, hover-card, input, label, menubar, navigation-menu, popover, progress, radio-group, scroll-area, select, separator, skeleton, slider, switch, table, tabs, textarea, toast, toggle, tooltip, plus custom components (grid-background, shimmer-button, spinner, text-generate-effect, etc.) |

### Contexts (`frontend/src/contexts/`)

| File | Description |
|------|-------------|
| `ApiKeyContext.tsx` | Global state for API keys (Gemini, ElevenLabs, Deepgram). Persists to localStorage. |

### Hooks (`frontend/src/hooks/`)

| File | Description |
|------|-------------|
| `use-mobile.tsx` | Mobile device detection |
| `use-toast.tsx` | Toast notification system |
| `useAudioDevices.tsx` | Enumerate microphones/speakers for voice mode |

### Other Frontend Files

| File | Description |
|------|-------------|
| `package.json` | Dependencies: Next.js 15, React 18, Radix UI, Tailwind, Framer Motion, Recharts, Zod |
| `tsconfig.json` | TypeScript config with path aliases (`@/*` → `src/*`) |
| `tailwind.config.ts` | Custom theme, animations, color extensions |
| `next.config.js` | Static export, image optimization disabled |
| `postcss.config.js` | PostCSS with Tailwind and Autoprefixer |
| `components.json` | Shadcn UI configuration |

---

## Configuration Files

| File | Description |
|------|-------------|
| `.env` | Runtime environment: `LLM_PROVIDER`, `GOOGLE_API_KEY`, `ELEVENLABS_API_KEY`, `DEEPGRAM_API_KEY` |
| `.env-example` | Template for `.env` |
| `config/api_keys.json` | API keys + agent settings (provider, model, max_steps, vision, TTS, etc.) |
| `pyproject.toml` | Python project metadata, dependencies, build config (hatchling) |
| `requirements.txt` | Pinned Python dependencies (200+ packages) |

---

## Data & Storage

| Directory | Contents |
|-----------|----------|
| `data/activities/` | Daily activity logs (`YYYY-MM-DD.json`) |
| `data/metadata/` | App categorization (`app_categories.json`) |
| `data/screenshots/` | Timestamped screenshots organized by date |
| `data/summaries/` | Daily activity summaries |
| `config/` | API keys and runtime configuration |
| `logs/` | `api_server.log`, `yuki_app.log`, `test_logging.log` |
| `cache/` | Temporary runtime cache |

---

## API Server Endpoints (`api_server.py`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/api/test` | Connectivity test |
| GET | `/api/status` | System status (agent ready, programs, memory, perf) |
| POST | `/api/query` | Process query (blocking) |
| POST | `/api/query/stream` | Process query with SSE streaming |
| POST | `/api/query/stop` | Stop in-flight query |
| GET | `/api/programs` | List running Windows programs |
| POST | `/api/conversation/clear` | Clear conversation history |
| GET/POST/DELETE | `/api/conversation/{session_id}` | Session conversation CRUD |
| GET | `/api/memories` | Get stored task memories |
| POST | `/api/memories/clear` | Clear all memories |
| POST | `/api/settings` | Update agent settings |
| GET | `/api/performance` | Performance statistics |
| GET | `/api/config/keys` | Get API keys |
| POST | `/api/config/keys` | Save API keys + reinitialize agent |
| POST | `/api/voice/start` | Start voice mode (Deepgram STT) |
| POST | `/api/voice/stop` | Stop voice mode |
| POST | `/api/tts/start` | Start text-to-speech |
| POST | `/api/tts/stop` | Stop text-to-speech |

---

## Tests (`tests/`)

| File | Description |
|------|-------------|
| `tests/automated/run_tests.py` | Test runner — initializes agent and runs test cases |
| `tests/automated/test_cases.py` | Test case definitions for agent automation |
| `tests/automated/benchmark.py` | Performance benchmarking |
| `tests/automated/test_logger.py` | Test logging utilities |
| `tests/automated/quick_test.bat` | Quick test batch script |
| `tests/unit/agent/` | Unit tests for agent module |
| `tests/unit/desktop/` | Unit tests for desktop module |
| `tests/unit/tree/` | Unit tests for tree module |

---

## Agent Tools (Registered in `windows_use/agent/tools/`)

| Tool | What It Does |
|------|-------------|
| `click` | Click UI elements by coordinates or element reference |
| `type` | Type text into focused element |
| `launch` | Open applications |
| `shell` | Execute PowerShell commands |
| `clipboard` | Read/write system clipboard |
| `shortcut` | Send keyboard shortcuts (Ctrl+C, Alt+Tab, etc.) |
| `scroll` | Scroll in any direction |
| `drag` | Drag from one point to another |
| `move` | Move mouse cursor |
| `key` | Press individual keys |
| `wait` | Wait for specified duration |
| `scrape` | Extract text content from UI |
| `switch` | Switch between windows |
| `resize` | Resize/move windows |
| `human` | Ask user a question mid-task |
| `system` | System-level operations |
| `done` | Mark task as complete |

---

## Key Data Flow

```
1. User sends message (text/voice)
2. Entry point creates Agent with Gemini LLM
3. Agent captures Desktop State (running apps, UI tree)
4. Agent sends state + query to Gemini
5. Gemini returns action (e.g., click, type, launch)
6. Agent executes action via PyAutoGUI/UIAutomation
7. Agent captures new state, loops until done
8. Final response returned to user
```

---

## How to Run

```bash
# Backend (API server)
venv\Scripts\activate
python api_server.py          # http://127.0.0.1:8000

# Frontend (separate terminal)
cd frontend
npm run dev                   # http://localhost:3000

# Or CLI mode
python main.py                # Text mode
python main.py --voice        # Voice mode

# Or GUI mode
python gui_app.py
```

---

## Dependencies Summary

**Python (key packages)**:
- `langchain`, `langchain-google-genai`, `langgraph` — LLM orchestration
- `uiautomation` — Windows UI element detection
- `pyautogui`, `keyboard` — Mouse/keyboard control
- `fastapi`, `uvicorn` — REST API server
- `deepgram-sdk` — Speech-to-text
- `elevenlabs` — Text-to-speech
- `pillow` — Screenshot handling
- `rich` — Terminal formatting
- `pydantic` — Data validation

**Frontend (key packages)**:
- `next` — React framework
- `@radix-ui/*` — UI primitives (60+ components)
- `tailwindcss` — Styling
- `framer-motion` — Animations
- `react-hook-form` + `zod` — Form handling
- `recharts` — Charts
- `lucide-react`, `hugeicons-react` — Icons
