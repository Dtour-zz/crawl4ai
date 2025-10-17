import asyncio
import json
from pathlib import Path
from datetime import datetime

from playwright.async_api import async_playwright

PROFILE_DIR = Path(r"C:\Users\info\.crawl4ai\profiles\tiktok-auth")
OUTPUT_PATH = Path("tiktok_follow_data.json")
SEC_UID = "MS4wLjABAAAAWVqbtGGo7nzVsTycfPQ0dBNGxgif_edsBUPdD9PZ9I-wGYqJlZXY4y0vfnnw2eLv"
FOLLOWERS_URL = "https://www.tiktok.com/@meliawantsutostfu/followers"
FOLLOWING_URL = "https://www.tiktok.com/@meliawantsutostfu/following"
TARGET_ENDPOINT = "/api/relationship/list/"


async def capture_relationship(url: str, rel_type: str) -> dict:
    captured = None

    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            str(PROFILE_DIR),
            headless=False,
            channel="chrome",
            args=[
                "--disable-gpu",
                "--disable-software-rasterizer",
                "--disable-blink-features=AutomationControlled",
                "--no-first-run",
                "--no-default-browser-check",
            ],
        )
        try:
            page = context.pages[0] if context.pages else await context.new_page()

            async def on_response(response):
                nonlocal captured
                if captured is not None:
                    return
                if TARGET_ENDPOINT in response.url:
                    try:
                        payload = await response.json()
                    except Exception:
                        payload = await response.text()
                    captured = {
                        "timestamp": datetime.utcnow().isoformat() + "Z",
                        "type": rel_type,
                        "url": response.url,
                        "payload": payload,
                    }

            page.on("response", on_response)

            await page.goto(url, wait_until="networkidle")
            await page.wait_for_timeout(8000)

            if captured is None:
                await page.wait_for_timeout(10000)

            return captured
        finally:
            await context.close()


async def main() -> None:
    followers = await capture_relationship(FOLLOWERS_URL, "followers")
    following = await capture_relationship(FOLLOWING_URL, "following")

    data = {
        "followers": followers,
        "following": following,
    }
    OUTPUT_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved relationship data to {OUTPUT_PATH.resolve()}")


if __name__ == "__main__":
    asyncio.run(main())
