import asyncio
import logging
from core.bootstrap import KeyLoader, SandboxEngine
from core.healing_engine import HealingEngine
from infra.ws_server import WSServer
from infra.ngrok_manager import NgrokManager
from agents.research_agent import ResearchAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("GuardianKernel")

class GuardianKernel:
    def __init__(self):
        self.keys = KeyLoader.load()
        self.sandbox = SandboxEngine()
        self.healing = HealingEngine()
        self.ws_server = WSServer()
        self.ngrok = NgrokManager()
        self.research_agent = ResearchAgent()

    async def start(self):
        logger.info("Starting Guardian Neural ACE v2.0...")
        
        # Start WebSocket broadcast
        asyncio.create_task(self.ws_server.start())
        
        # Register agents in Healing Engine
        self.healing.register_agent("RESEARCH_AI", lambda: logger.info("Recovering ResearchAgent..."))
        
        # Simulation task
        asyncio.create_task(self.simulation_loop())
        
        logger.info("System operational.")
        await asyncio.Future() # Keep alive

    async def simulation_loop(self):
        while True:
            metrics = self.healing.get_system_metrics()
            await self.ws_server.broadcast({"type": "metrics", "data": metrics})
            
            # Simulated Agent heartbeat
            self.healing.heartbeat("RESEARCH_AI")
            await self.ws_server.broadcast({
                "type": "agents", 
                "data": [{"id": "RESEARCH_AI", "status": "running", "role": "Research"}]
            })
            
            await asyncio.sleep(2)

if __name__ == "__main__":
    kernel = GuardianKernel()
    try:
        asyncio.run(kernel.start())
    except KeyboardInterrupt:
        logger.info("System shutdown requested.")
