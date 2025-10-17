import asyncio
import json
from pathlib import Path
from datetime import datetime

from playwright.async_api import async_playwright

PROFILE_DIR = Path(r"C:\Users\info\.crawl4ai\profiles\tiktok-auth")
OUTPUT_PATH = Path("tiktok_feed.json")
TARGET_URL = "https://www.tiktok.com/@meliawantsutostfu"
TARGET_ENDPOINT_KEY = "/api/post/item_list/"


async def capture_feed() -> None:
    if not PROFILE_DIR.exists():
        raise SystemExit(f"Profile directory not found: {PROFILE_DIR}")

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

            captured_payload = None

            async def handle_response(response):
                nonlocal captured_payload
                if captured_payload is not None:
                    return

                url = response.url
                if TARGET_ENDPOINT_KEY in url:
                    try:
                        payload = await response.json()
                    except Exception:
                        payload_text = await response.text()
                        try:
                            payload = json.loads(payload_text)
                        except Exception:
                            payload = {"raw": payload_text}
                    captured_payload = {
                        "timestamp": datetime.utcnow().isoformat() + "Z",
                        "url": url,
                        "payload": payload,
                    }

            page.on("response", handle_response)

            await page.goto(TARGET_URL, wait_until="networkidle")
            await page.wait_for_timeout(4000)
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(4000)

            if captured_payload is None:
                await page.wait_for_timeout(10000)

            if captured_payload is None:
                raise RuntimeError("No feed payload captured; try interacting manually in the opened browser.")

            OUTPUT_PATH.write_text(json.dumps(captured_payload, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"Saved feed payload to {OUTPUT_PATH.resolve()}")
        finally:
            await context.close()


if __name__ == "__main__":
    asyncio.run(capture_feed())
