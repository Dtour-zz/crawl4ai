from pathlib import Path
from playwright.sync_api import sync_playwright

PROFILE_DIR = Path(r"C:\Users\info\.crawl4ai\profiles\tiktok-auth")
START_URL = "https://www.tiktok.com/@meliawantsutostfu"

def main() -> None:
    print("Launching Chromium with existing profile...")
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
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
        input()
        context.close()

if __name__ == "__main__":
    main()
