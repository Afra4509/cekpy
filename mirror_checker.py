import httpx
import asyncio
import time
from typing import List, Dict, Any
from config import MIRRORS

async def check_single_mirror(url: str, client: httpx.AsyncClient) -> Dict[str, Any]:
    """Tests a single mirror URL and returns its status/latency."""
    try:
        start_time = time.perf_counter()
        response = await client.get(url, timeout=5.0, follow_redirects=True)
        end_time = time.perf_counter()
        
        latency = end_time - start_time
        status = "ACTIVE" if response.status_code == 200 else "SLOW"
        if latency > 2.0:
            status = "SLOW"
            
        return {
            "url": url,
            "latency": latency,
            "status": status,
            "error": None
        }
    except Exception as e:
        return {
            "url": url,
            "latency": float('inf'),
            "status": "DOWN",
            "error": str(e)
        }

async def get_mirror_rankings() -> List[Dict[str, Any]]:
    """Checks all mirrors concurrently (limited) and returns sorted results."""
    # Use a connector to limit concurrent connections
    limits = httpx.Limits(max_keepalive_connections=5, max_connections=10)
    async with httpx.AsyncClient(limits=limits) as client:
        tasks = [check_single_mirror(url, client) for url in MIRRORS]
        results = await asyncio.gather(*tasks)
    
    # Sort by latency: ACTIVE/SLOW first, then by actual time
    return sorted(results, key=lambda x: (0 if x["status"] != "DOWN" else 1, x["latency"]))

def format_mirror_response(rankings: List[Dict[str, Any]]) -> str:
    """Formats findings for the Telegram /mirrors command."""
    response = "🌐 SNBP Mirror Status\n\n"
    
    medals = ["🥇", "🥈", "🥉"]
    for i, res in enumerate(rankings[:10]):  # Top 10
        status_icon = "✅" if res["status"] == "ACTIVE" else ("⚠️" if res["status"] == "SLOW" else "❌")
        
        if i < 3 and res["status"] != "DOWN":
            response += f"{medals[i]} {res['url'].replace('https://', '')} — {res['latency']:.2f}s\n"
        elif res["status"] == "DOWN":
            response += f"❌ {res['url'].replace('https://', '')} — DOWN\n"
        else:
            response += f"{status_icon} {res['url'].replace('https://', '')} — {res['latency']:.2f}s\n"
            
    return response
