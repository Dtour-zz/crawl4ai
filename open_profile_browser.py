from pathlib import Path
import sys
import threading

try:
    from playwright.sync_api import BrowserContext, sync_playwright
except ModuleNotFoundError as exc:
    raise SystemExit(
        "Playwright is not installed. Run `python -m pip install playwright` "
        "and `python -m playwright install chromium` before executing this script."
    ) from exc

PROFILE_DIR = Path(r"C:\Users\info\.crawl4ai\profiles\tiktok-auth")
START_URL = "https://www.tiktok.com/@meliawantsutostfu"


def main() -> None:
    print("Launching Chromium with existing profile...")
    with sync_playwright() as playwright_manager:
        context = playwright_manager.chromium.launch_persistent_context(
            str(PROFILE_DIR),
            headless=False,
            channel="chrome",
            args=[
                "--disable-gpu",
                "--disable-software-rasterizer",
                "--disable-web-security",
                "--disable-blink-features=AutomationControlled",
                "--disable-extensions",
                "--no-first-run",
                "--no-default-browser-check",
            ],
        )
        page = context.pages[0] if context.pages else context.new_page()
        page.goto(START_URL, wait_until="networkidle")
        print("Browser ready. Interact manually, then press Enter here to close.")
        wait_for_user_signal(context)
        if not context.is_closed():
            context.close()


def wait_for_user_signal(context: "BrowserContext") -> None:
    """Pause execution until the user is done interacting with the browser."""
    if sys.stdin.isatty():
        try:
            input()
            return
        except EOFError:
            pass

    print("Non-interactive environment detected. Close the browser window to exit.")

    close_event = threading.Event()

    def _on_close(_: BrowserContext) -> None:
        close_event.set()

    context.on("close", _on_close)
    try:
        close_event.wait()
    except KeyboardInterrupt:
        print("Keyboard interrupt received. Closing browser context.")
    finally:
        context.off("close", _on_close)


if __name__ == "__main__":
    main()
