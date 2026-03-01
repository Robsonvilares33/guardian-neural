import os
import time
import json
import logging
import asyncio
from pyngrok import ngrok, conf
from pathlib import Path

# Dynamic Paths
BASE_DIR = Path(__file__).resolve().parent.parent
LOGS_DIR = BASE_DIR / "logs"

logger = logging.getLogger("NgrokManager")

class NgrokManager:
    def __init__(self, port=8000):
        self.port = port
        self.auth_token = os.getenv("NGROK_AUTH_TOKEN")
        self.state_path = LOGS_DIR / "ngrok_state.json"
        
        if self.auth_token:
            ngrok.set_auth_token(self.auth_token)
            logger.info("Ngrok Auth Token set.")
        else:
            logger.warning("No NGROK_AUTH_TOKEN found in environment.")

    async def run(self, on_url_change=None):
        retries = 0
        max_retries = 10
        base_delay = 2

        while retries < max_retries:
            try:
                logger.info(f"Starting Ngrok tunnel on port {self.port}...")
                public_url = ngrok.connect(self.port).public_url
                logger.info(f"Ngrok Live: {public_url}")
                
                self._save_state(public_url)
                if on_url_change:
                    await on_url_change(public_url)
                
                # Health check loop
                while True:
                    tunnels = ngrok.get_tunnels()
                    if not tunnels:
                        raise Exception("No active tunnels found during health check.")
                    await asyncio.sleep(30)
                    
            except Exception as e:
                retries += 1
                delay = min(base_delay ** retries, 120)
                logger.error(f"Ngrok Error: {e}. Retrying in {delay}s... ({retries}/{max_retries})")
                ngrok.kill()
                await asyncio.sleep(delay)
        
        logger.critical("Ngrok reached maximum retries. Shutting down manager.")

    def _save_state(self, url):
        state = {
            "url": url,
            "last_update": time.ctime(),
            "port": self.port
        }
        with open(self.state_path, "w") as f:
            json.dump(state, f, indent=4)

if __name__ == "__main__":
    # Test (requires NGROK_AUTH_TOKEN)
    logging.basicConfig(level=logging.INFO)
    manager = NgrokManager(port=8000)
    asyncio.run(manager.run())
