# Guardian Neural — ACE v2.0

> **Protocolo Florence · Autonomous Cognitive Engine**  
> Motor de IA híbrida autônoma com auto-evolução, auto-cura e tomada de decisão estruturada.

## 🚀 Quick Start

```bash
# 1. Clone
git clone https://github.com/seu-usuario/guardian-neural.git
cd guardian-neural

# 2. Configure environment
cp .env.example .env
# Edit .env with your keys

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run
python main.py
```

## 🐳 Docker (Recommended)

```bash
docker-compose up --build -d
```

Dashboard available at `http://localhost` · WebSocket at `ws://localhost:8765`

## 🧠 Architecture

| Module | File | Purpose |
|---|---|---|
| Bootstrap | `core/bootstrap.py` | Path resolution, SandboxEngine, KeyLoader |
| Healing | `core/healing_engine.py` | Agent monitoring and auto-recovery |
| Research Agent | `agents/research_agent.py` | Autonomous web research via BrowserTool |
| WebSocket | `infra/ws_server.py` | Real-time telemetry to dashboard |
| Ngrok | `infra/ngrok_manager.py` | Resilient external exposure |
| Dashboard | `dashboard/index.html` | Mission Control UI |

## ⚙️ Environment Variables

Create a `.env` file (see `.env.example`):

| Variable | Required | Description |
|---|---|---|
| `GEMINI_API_KEY` | ✅ | Primary intelligence engine |
| `TELEGRAM_BOT_TOKEN` | ✅ | Human-machine command interface |
| `GITHUB_TOKEN` | ✅ | Repository integration |
| `NGROK_AUTH_TOKEN` | ⭕ | External tunnel exposure |

## 🛡️ Security
All agent intents pass through the `SandboxEngine` with SHA-256 auditing before execution.  
High-risk actions require explicit human approval via Telegram.

---
*Guardian Neural · Protocolo Florence · ACE v2.0*
