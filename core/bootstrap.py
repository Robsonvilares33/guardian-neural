import os
import json
import logging
import hashlib
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Resolution of Dynamic Paths
BASE_DIR = Path(__file__).resolve().parent.parent
LOGS_DIR = BASE_DIR / "logs"
DATA_DIR = BASE_DIR / "data"
AGENTS_DIR = BASE_DIR / "agents"
SANDBOX_DIR = BASE_DIR / ".sandbox"

# Auto-create directories
for d in [LOGS_DIR, DATA_DIR, SANDBOX_DIR, AGENTS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Logging Setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler(LOGS_DIR / "guardian.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("Bootstrap")

class KeyLoader:
    @staticmethod
    def load():
        load_dotenv(BASE_DIR / ".env")
        keys = {
            "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY"),
            "TELEGRAM_BOT_TOKEN": os.getenv("TELEGRAM_BOT_TOKEN"),
            "GITHUB_TOKEN": os.getenv("GITHUB_TOKEN"),
            "NGROK_AUTH_TOKEN": os.getenv("NGROK_AUTH_TOKEN")
        }
        
        missing = [k for k, v in keys.items() if not v and k != "NGROK_AUTH_TOKEN"]
        if missing:
            logger.warning(f"Missing mandatory environment variables: {', '.join(missing)}")
        else:
            logger.info("All mandatory keys loaded successfully.")
        return keys

class SandboxEngine:
    def __init__(self):
        self.audit_log_path = SANDBOX_DIR / "sandbox_audit.jsonl"
        self.blocked_commands = ["rm -rf", "format", "del /f", "shutdown", "reboot", ":(){ :|:& };:"]
        logger.info("SandboxEngine initialized.")

    def validate_intent(self, intent):
        action = intent.get("action", "")
        payload = str(intent.get("payload", ""))
        risk_level = intent.get("risk_level", "low")
        
        # Check for blocked commands in payload
        for cmd in self.blocked_commands:
            if cmd in payload or cmd in action:
                logger.error(f"BLOCKED: Intent contains forbidden command '{cmd}'")
                self._audit(intent, "BLOCKED")
                return False

        if risk_level == "high":
            logger.warning(f"HIGH RISK: Intent from {intent.get('agent_id')} requires human approval.")
            self._audit(intent, "PENDING_APPROVAL")
            return False

        self._audit(intent, "APPROVED")
        return True

    def _audit(self, intent, status):
        audit_entry = {
            "timestamp": datetime.now().isoformat(),
            "intent": intent,
            "status": status,
            "hash": hashlib.sha256(json.dumps(intent, sort_keys=True).encode()).hexdigest()
        }
        with open(self.audit_log_path, "a") as f:
            f.write(json.dumps(audit_entry) + "\n")

if __name__ == "__main__":
    logger.info(f"System Root: {BASE_DIR}")
    keys = KeyLoader.load()
    sandbox = SandboxEngine()
    
    # Simple self-test
    test_intent = {
        "action": "log_status",
        "payload": {"msg": "Bootstrap complete"},
        "risk_level": "low",
        "agent_id": "KERNEL_AI",
        "timestamp": datetime.now().isoformat()
    }
    if sandbox.validate_intent(test_intent):
        logger.info("Sandbox self-test passed.")
