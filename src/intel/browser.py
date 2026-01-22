from playwright.async_api import async_playwright
import asyncio

class BrowserEngine:
    def __init__(self):
        self.playwright = None
        self.browser = None

    async def start(self):
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-setuid-sandbox"]
        )

    async def stop(self):
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()

    async def fetch_page(self, url: str, timeout: int = 15000):
        context = await self.browser.new_context(
            user_agent="ToolVault-AI/1.0"
        )
        page = await context.new_page()
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=timeout)
            
            # Basic login wall detection
            # If we see password input visible, it might be a login wall
            login_inputs = await page.query_selector("input[type='password']")
            if login_inputs:
                return {"status": "login_wall", "url": url}

            content = await page.content()
            title = await page.title()
            return {"title": title, "html": content, "status": "success"}
        except Exception as e:
            # Differentiate timeouts vs other errors if possible
            if "Timeout" in str(e):
                return {"status": "timeout", "error": str(e)}
            return {"status": "error", "error": str(e)}
        finally:
            await page.close()
            await context.close()
