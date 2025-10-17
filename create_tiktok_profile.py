import asyncio
import sys

from crawl4ai.browser_profiler import BrowserProfiler
from crawl4ai.async_logger import AsyncLogger

PROFILE_NAME = "tiktok-auth"

async def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    ascii_icons = {key: "*" for key in AsyncLogger.DEFAULT_ICONS}
    ascii_icons.update({
        "INFO": "i",
        "PROFILE": "*",
        "WARNING": "!",
        "ERROR": "x",
        "SUCCESS": "+",
    })

    logger = AsyncLogger(icons=ascii_icons, verbose=True)
    profiler = BrowserProfiler(logger=logger)

    print(f"\nCreating/overwriting profile '{PROFILE_NAME}'.")
    print("When the browser opens, sign in to TikTok and let the feed load.")
    print("Press 'q' in the terminal once the videos appear; the profile will save automatically.\n")

    profile_path = await profiler.create_profile(PROFILE_NAME)
    print(f"\nProfile saved at: {profile_path}")

if __name__ == "__main__":
    asyncio.run(main())
