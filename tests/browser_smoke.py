"""Chromium smoke test for the real, self-contained design token demo."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)
    def log_message(self, *args):
        pass

def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
    errors = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.goto(f"http://127.0.0.1:{server.server_port}/demo/index.html", wait_until="load")
            assert page.locator("h1").count() == 1
            assert page.locator("main").count() == 1
            assert page.get_by_role("button", name="SaaS dashboard").get_attribute("aria-pressed") == "true"
            page.get_by_role("button", name="RTL research").click()
            assert page.get_by_role("button", name="RTL research").get_attribute("aria-pressed") == "true"
            assert "RTL" in page.locator("#profile-summary").inner_text()
            direction = page.get_by_role("button", name="Text direction: LTR")
            direction.click()
            assert page.locator("body").get_attribute("dir") == "rtl"
            assert page.get_by_role("button", name="Text direction: RTL").get_attribute("aria-pressed") == "true"
            assert "direction: rtl;" in page.locator("#token-code").inner_text()
            page.get_by_role("link", name="Inspect active tokens").first.click()
            assert page.evaluate("location.hash") == "#token-output"
            output = ROOT / "artifacts" / "screenshots"; output.mkdir(parents=True, exist_ok=True)
            for width, height, label in [(1440, 900, "desktop"), (768, 1024, "tablet"), (390, 844, "mobile")]:
                page.set_viewport_size({"width": width, "height": height})
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"), f"horizontal overflow at {width}px"
                page.screenshot(path=str(output / f"design-intelligence-{label}.png"), full_page=True)
            page.emulate_media(reduced_motion="reduce")
            assert page.locator("h1").is_visible()
            assert not errors, errors
            browser.close()
    finally:
        server.shutdown(); server.server_close(); thread.join(timeout=2)
    print("PASS: DesignIntelligence demo at desktop/tablet/mobile and reduced-motion preference")

if __name__ == "__main__":
    main()
