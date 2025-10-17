import asyncio
import json
from datetime import datetime
from pathlib import Path

from playwright.async_api import async_playwright

PROFILE_DIR = Path(r"C:\Users\info\.crawl4ai\profiles\tiktok-auth")
OUTPUT_PATH = Path("tiktok_follow_data.json")
TARGET_ENDPOINT = "/api/relationship/list/"
FOLLOWERS_URL = "https://www.tiktok.com/@meliawantsutostfu/followers"
FOLLOWING_URL = "https://www.tiktok.com/@meliawantsutostfu/following"


async def wait_for_user(prompt: str) -> None:
    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, lambda: input(prompt))


def make_capture_future(page, relation_type: str, query_flag: str):
    loop = asyncio.get_running_loop()
    future: asyncio.Future = loop.create_future()

    async def on_response(response):
        if future.done():
            return
        url = response.url
        if TARGET_ENDPOINT in url and query_flag in url:
            try:
                payload = await response.json()
            except Exception:
                payload = await response.text()
            future.set_result(
                {
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                    "type": relation_type,
                    "url": url,
                    "payload": payload,
                }
            )
            print(f"Captured {relation_type} payload from {url}")

    page.on("response", on_response)
    return future


async def capture_relation(context, url: str, relation_type: str, query_flag: str) -> dict | None:
    page = await context.new_page()
    payload = None
    try:
        capture_future = make_capture_future(page, relation_type, query_flag)

        print(f"Opening {relation_type} page: {url}")
        await page.goto(url, wait_until="domcontentloaded")
        await page.wait_for_load_state("networkidle")

        for _ in range(10):
            if capture_future.done():
                break
            try:
                await page.evaluate("window.scrollBy(0, document.body.scrollHeight)")
            except Exception as exc:
                print(f"Scroll evaluate issue ({relation_type}): {exc}")
            await page.wait_for_timeout(2000)

        if not capture_future.done():
            print(f"No {relation_type} payload yet. Please scroll manually in the opened browser window.")
            print("After you scroll a bit, return here and press Enter.")
            await wait_for_user("Press Enter after manual scrolling...")

        if capture_future.done():
            payload = capture_future.result()
        else:
            print(f"Warning: {relation_type} payload still not captured.")

        return payload
    finally:
        await page.close()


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
        try:
            followers_payload = await capture_relation(context, FOLLOWERS_URL, "followers", "type=2")
            following_payload = await capture_relation(context, FOLLOWING_URL, "following", "type=1")

            data = {
                "followers": followers_payload,
                "following": following_payload,
            }
            OUTPUT_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"Saved relationship data to {OUTPUT_PATH.resolve()}")
        finally:
            await context.close()


if __name__ == "__main__":
    asyncio.run(main())
