"""通过本机 Microsoft Edge 加载页面并提取综合回答。"""

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

from extractor import AnswerSelectors, QueryResult, extract_answer
from search import generate_baidu_search_url


def visit_page(
    url: str,
    timeout_ms: int = 15_000,
    *,
    query_id: str,
    keyword: str,
    selectors: AnswerSelectors,
    answer_timeout_ms: int = 20_000,
) -> QueryResult:
    """访问指定页面，并返回查询信息、正文和出处。"""
    if timeout_ms <= 0 or answer_timeout_ms <= 0:
        raise ValueError("页面访问和回答等待时限必须大于 0 毫秒。")

    query = {
        "query_id": query_id,
        "keyword": keyword,
        "search_url": generate_baidu_search_url(keyword),
    }
    stage = "启动 Microsoft Edge 失败，请确认已安装且可正常打开 Edge 稳定版"
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel="msedge", headless=False)
            try:
                stage = "页面访问失败"
                context = browser.new_context()
                try:
                    page = context.new_page()
                    response = page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
                    if response is not None and response.status >= 400:
                        return {
                            **query,
                            "answer": "",
                            "sources": [],
                            "status": "page_error",
                            "error": f"页面返回 HTTP {response.status}。",
                        }
                    stage = "页面内容读取失败"
                    return {**query, **extract_answer(page, selectors, answer_timeout_ms)}
                finally:
                    context.close()
            finally:
                browser.close()
    except PlaywrightError as exc:
        return {
            **query,
            "answer": "",
            "sources": [],
            "status": "page_error",
            "error": f"{stage}。{exc}",
        }
