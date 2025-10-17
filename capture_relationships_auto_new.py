import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import Iterable

from playwright.async_api import async_playwright

PROFILE_DIR = Path(r"C:\Users\info\.crawl4ai\profiles\tiktok-auth")
OUTPUT_PATH = Path("tiktok_follow_data_meliaspamsz.json")
LOG_PATH = Path("tiktok_relationship_debug.log")
USERNAME = "meliawantsutostfu"
PROFILE_BASE_URL = f"https://www.tiktok.com/@{USERNAME}"

MANUAL_CAPTURE_TIMEOUT = 30  # seconds to wait after you press Enter
COMMON_MATCHERS = (
    "/api/relationship/list/",
    "/api/webcast/feed/",
    "/api/user/list",
    "mcs.tiktokw.us/v1/list",
    "webcast.us.tiktok.com/webcast/feed",
)
MATCHERS = {
    "followers": COMMON_MATCHERS + (
        "/api/user/follower/list",
        "/api/user/followers/list",
        "/api/user/following/received/list",
    ),
    "following": COMMON_MATCHERS + (
        "/api/user/following/request/list",
        "/api/user/following/list",
    ),
}

INSTRUCTIONS = {
    "followers": "Open the Followers modal on the profile and scroll a little.",
    "following": "Open the Following modal on the profile and scroll a little.",
}


def log(message: str) -> None:
    timestamp = datetime.utcnow().isoformat() + "Z"
    line = f"[{timestamp}] {message}"
    print(line)
    with LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def make_capture_future(page, relation_type: str, matchers: Iterable[str]):
    loop = asyncio.get_running_loop()
    future: asyncio.Future = loop.create_future()
    matchers = tuple(matchers)

    async def on_response(response):
        url = response.url
        if any(marker in url for marker in ("tiktok.com/api", "mcs.tiktokw.us", "webcast.us.tiktok.com")):
            log(f"API response {response.status} {url}")
        if future.done():
            return
        if any(marker in url for marker in matchers):
            try:
                payload = await response.json()
            except Exception:
                payload = await response.text()
            result = {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "type": relation_type,
                "url": url,
                "payload": payload,
            }
            log(f"Captured {relation_type} payload from {url}")
            future.set_result(result)

    page.on("response", on_response)
    return future


async def wait_for_user(prompt: str) -> None:
    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, lambda: input(prompt))


async def open_profile(page) -> None:
    log(f"Opening profile page: {PROFILE_BASE_URL}")
    await page.goto(PROFILE_BASE_URL, wait_until="domcontentloaded")
    await page.wait_for_load_state("networkidle")
    await page.wait_for_timeout(1500)


async def capture_relation(context, relation_type: str) -> dict | None:
    page = await context.new_page()
    payload = None
    try:
        capture_future = make_capture_future(
            page,
            relation_type,
            MATCHERS.get(relation_type, COMMON_MATCHERS),
        )

        await open_profile(page)
        log(INSTRUCTIONS.get(relation_type, "Interact with the page manually."))
        log("After the modal loads and you scroll a bit, return here and press Enter.")
        await wait_for_user("Press Enter once you have finished manual scrolling... ")

        if capture_future.done():
            payload = capture_future.result()
        else:
            try:
                payload = await asyncio.wait_for(
                    capture_future, timeout=MANUAL_CAPTURE_TIMEOUT
                )
            except asyncio.TimeoutError:
                log(
                    f"Warning: {relation_type} payload not captured within "
                    f"{MANUAL_CAPTURE_TIMEOUT} seconds after manual scrolling."
                )

        return payload
    finally:
        await page.close()


async def main() -> None:
    LOG_PATH.write_text("", encoding="utf-8")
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
            followers_payload = await capture_relation(context, "followers")
            following_payload = await capture_relation(context, "following")

            data = {
                "username": USERNAME,
                "followers": followers_payload,
                "following": following_payload,
            }
            OUTPUT_PATH.write_text(
                json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            log(f"Saved relationship data to {OUTPUT_PATH.resolve()}")
        finally:
            await context.close()


if __name__ == "__main__":
    asyncio.run(main())
