"""通过本机 Microsoft Edge 访问网页。"""

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright


def visit_page(url: str, timeout_ms: int = 15_000) -> None:
    """在独立的浏览器上下文中加载页面，访问结束后关闭 Edge。"""
    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch(channel="msedge", headless=False)
        except PlaywrightError as exc:
            raise RuntimeError(
                "无法启动 Microsoft Edge。请确认 Windows 已安装 Edge 稳定版，"
                f"并且能正常打开。详细信息：\n{exc}"
            ) from exc

        try:
            context = browser.new_context()
            try:
                page = context.new_page()
                page.goto(url, timeout=timeout_ms)
            except PlaywrightTimeoutError as exc:
                raise TimeoutError(f"页面加载超时（{timeout_ms} 毫秒）：{url}") from exc
            except PlaywrightError as exc:
                raise RuntimeError(f"无法访问页面：{url}\n{exc}") from exc
            finally:
                context.close()
        finally:
            browser.close()
