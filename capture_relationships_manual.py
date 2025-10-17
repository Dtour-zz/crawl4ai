import asyncio
import json
from pathlib import Path
from datetime import datetime

from playwright.async_api import async_playwright

PROFILE_DIR = Path(r"C:\Users\info\.crawl4ai\profiles\tiktok-auth")
OUTPUT_PATH = Path("tiktok_follow_data.json")
TARGET_ENDPOINT = "/api/relationship/list/"

async def main() -> None:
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
        captured = {"followers": None, "following": None}

        try:
            page = context.pages[0] if context.pages else await context.new_page()

            async def on_response(response):
                url = response.url
                if TARGET_ENDPOINT not in url:
                    return
                try:
                    payload = await response.json()
                except Exception:
                    payload = await response.text()
                entry = {
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                    "url": url,
                    "payload": payload,
                }
                if "type=1" in url and captured["following"] is None:
                    captured["following"] = entry
                    print("Captured following list")
                elif "type=2" in url and captured["followers"] is None:
                    captured["followers"] = entry
                    print("Captured followers list")
                else:
                    # store first unknown type if slot empty
                    for key in ("followers", "following"):
                        if captured[key] is None:
                            captured[key] = entry
                            print(f"Captured {key} list (fallback)")
                            break

            page.on("response", on_response)

            print("Browser launched. Navigate to followers/following pages and scroll.")
            print("Press Enter here when done.")
            await page.goto("https://www.tiktok.com/@meliawantsutostfu", wait_until="networkidle")
            input()

            OUTPUT_PATH.write_text(json.dumps(captured, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"Saved relationship data to {OUTPUT_PATH.resolve()}")
        finally:
            await context.close()

if __name__ == "__main__":
    asyncio.run(main())
