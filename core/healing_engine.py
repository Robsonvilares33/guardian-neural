import asyncio
import json
import logging
import psutil
from datetime import datetime
from pathlib import Path

# Fix: Ensure BASE_DIR is accessible or redefined if needed
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"

logger = logging.getLogger("HealingEngine")

class HealingEngine:
    def __init__(self):
        self.agents_health_path = DATA_DIR / "agents_health.json"
        self.health_state = {}
        self.recovery_callbacks = {}
        self.retry_limit = 5
        self._load_health_state()
        logger.info("HealingEngine initialized.")

    def _load_health_state(self):
        if self.agents_health_path.exists():
            try:
                with open(self.agents_health_path, "r") as f:
                    self.health_state = json.load(f)
            except Exception as e:
                logger.error(f"Failed to load health state: {e}")
        
    def _save_health_state(self):
        try:
            with open(self.agents_health_path, "w") as f:
                json.dump(self.health_state, f, indent=4)
        except Exception as e:
            logger.error(f"Failed to save health state: {e}")

    def register_agent(self, agent_id, recovery_fn):
        self.recovery_callbacks[agent_id] = recovery_fn
        if agent_id not in self.health_state:
            self.health_state[agent_id] = {
                "status": "initializing",
                "last_heartbeat": None,
                "retries": 0,
                "errors": []
            }
        logger.info(f"Agent '{agent_id}' registered for monitoring.")

    def heartbeat(self, agent_id):
        if agent_id in self.health_state:
            self.health_state[agent_id]["last_heartbeat"] = datetime.now().isoformat()
            self.health_state[agent_id]["status"] = "running"
            self.health_state[agent_id]["retries"] = 0
            self._save_health_state()

    def report_error(self, agent_id, error_msg):
        if agent_id in self.health_state:
            state = self.health_state[agent_id]
            state["status"] = "error"
            if not isinstance(state.get("errors"), list):
                state["errors"] = []
            state["errors"].append({
                "time": datetime.now().isoformat(),
                "msg": error_msg
            })
            self._save_health_state()
            logger.error(f"Agent '{agent_id}' reported error: {error_msg}")

    async def check_all(self):
        now = datetime.now()
        results = {}
        for agent_id, state in self.health_state.items():
            is_alive = True
            last_hb_str = state.get("last_heartbeat")
            delta = 0
            if last_hb_str:
                try:
                    last_hb = datetime.fromisoformat(last_hb_str)
                    delta = (now - last_hb).total_seconds()
                    if delta > 60:
                        is_alive = False
                except (ValueError, TypeError):
                    is_alive = False
            else:
                is_alive = False

            if not is_alive and state.get("status") != "error" and state.get("status") != "failed_escalated":
                logger.warning(f"Agent '{agent_id}' heartbeat timeout (delta: {delta}s)")
                await self._attempt_recovery(agent_id)
            
            results[agent_id] = (state.get("status") == "running")
        return results

    async def _attempt_recovery(self, agent_id):
        state = self.health_state[agent_id]
        retries = state.get("retries", 0)
        if not isinstance(retries, int):
            retries = 0
            
        if retries < self.retry_limit:
            state["retries"] = retries + 1
            logger.info(f"Attempting recovery for '{agent_id}' (Try {state['retries']}/{self.retry_limit})")
            if agent_id in self.recovery_callbacks:
                try:
                    await self.recovery_callbacks[agent_id]()
                except Exception as e:
                    logger.error(f"Recovery callback failed for '{agent_id}': {e}")
        else:
            state["status"] = "failed_escalated"
            logger.critical(f"Agent '{agent_id}' exceeded retry limit. Escalating to human.")
        self._save_health_state()

    def get_system_metrics(self):
        vm = psutil.virtual_memory()
        return {
            "cpu_percent": psutil.cpu_percent(interval=1),
            "ram_percent": vm.percent,
            "ram_available_mb": vm.available // (1024 * 1024),
            "disk_percent": psutil.disk_usage('/').percent,
            "disk_free_gb": psutil.disk_usage('/').free // (1024**3),
            "timestamp": datetime.now().isoformat()
        }

    async def run_loop(self):
        while True:
            await self.check_all()
            await asyncio.sleep(30)

if __name__ == "__main__":
    # Test metrics
    engine = HealingEngine()
    print(json.dumps(engine.get_system_metrics(), indent=2))
