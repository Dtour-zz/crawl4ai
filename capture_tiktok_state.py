from pathlib import Path
from playwright.sync_api import sync_playwright

OUTPUT_PATH = Path('storage_state.json')

LOGIN_URL = "https://www.tiktok.com/login"
PROFILE_URL = "https://www.tiktok.com/@meliawantsutostfu"


def main() -> None:
    print("Launching Playwright browser...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=150)
        context = browser.new_context()
        page = context.new_page()
        page.goto(LOGIN_URL, wait_until="networkidle")
        print("\nPlease complete TikTok login in the opened browser window.")
        print("After you see your account logged in, optionally visit the profile page to confirm access.")
        print("When finished, return here and press Enter to save the authenticated session.")
        input("\nPress Enter to capture storage state...")
        try:
            page.goto(PROFILE_URL, wait_until="networkidle")
        except Exception:
            pass
        context.storage_state(path=str(OUTPUT_PATH))
        print(f"\nSaved storage state to {OUTPUT_PATH.resolve()}")
        browser.close()


if __name__ == "__main__":
    main()
