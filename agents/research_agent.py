import json
import logging
import aiohttp
from datetime import datetime
from pathlib import Path
from bs4 import BeautifulSoup

# Dynamic Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "research"
DATA_DIR.mkdir(parents=True, exist_ok=True)

logger = logging.getLogger("ResearchAgent")

class ResearchAgent:
    def __init__(self, agent_id="RESEARCH_AI"):
        self.agent_id = agent_id
        self.cache = {}

    async def fetch(self, url):
        if url in self.cache:
            return self.cache[url]
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=10) as response:
                    if response.status == 200:
                        html = await response.text()
                        content = self._clean_html(html)
                        if isinstance(content, str):
                            self.cache[url] = content
                        return content
        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
        return ""

    def _clean_html(self, html):
        soup = BeautifulSoup(html, 'html.parser')
        # Remove script and style elements
        for script_or_style in soup(["script", "style"]):
            script_or_style.decompose()
        # Get text
        text = soup.get_text()
        # Break into lines and remove leading and trailing whitespace
        lines = (line.strip() for line in text.splitlines())
        # Break multi-headlines into a line each
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        # Drop blank lines
        text = '\n'.join(chunk for chunk in chunks if chunk)
        return text[:5000] # Cap text length

    async def research(self, topic, depth="standard"):
        logger.info(f"Starting research on: {topic} (depth: {depth})")
        # In a real scenario, this would call DuckDuckGo or similar
        # For now, we simulate the search result for the demo
        results = {
            "query": topic,
            "results": [
                {"title": f"Intro to {topic}", "url": "https://example.com/intro", "snippet": f"Basic concepts of {topic}..."},
                {"title": f"Advanced {topic}", "url": "https://example.com/advanced", "snippet": f"Deep dive into {topic}."}
            ]
        }
        
        # Simulate fetching content
        for res in results["results"]:
            res["full_content"] = await self.fetch(res["url"]) if depth != "quick" else "Content fetch skipped."

        report = {
            "topic": topic,
            "depth": depth,
            "agent_id": self.agent_id,
            "main_results": results,
            "summary": f"Research on {topic} concluded with {len(results['results'])} main points.",
            "researched_at": datetime.now().isoformat()
        }
        
        self._save_report(topic, report)
        return report

    def _save_report(self, topic, report):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_topic = "".join([c if c.isalnum() else "_" for c in topic])
        path = DATA_DIR / f"{safe_topic}_{timestamp}.json"
        with open(path, "w") as f:
            json.dump(report, f, indent=4)
        logger.info(f"Report saved to {path}")

if __name__ == "__main__":
    import asyncio
    logging.basicConfig(level=logging.INFO)
    agent = ResearchAgent()
    asyncio.run(agent.research("autonomous swarms", depth="standard"))
