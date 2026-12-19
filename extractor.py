"""根据页面定位规则等待并提取综合回答。"""

from dataclasses import asdict, dataclass
from typing import Literal, TypedDict

from playwright.sync_api import Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError


@dataclass(frozen=True)
class AnswerSelectors:
    """CSS 选择器，应依据同一页面的实际结构配置。"""

    body: str
    complete: str
    loading: str
    no_answer: str
    source_links: str


class Source(TypedDict):
    name: str
    url: str


Status = Literal["success", "no_answer", "answer_timeout", "no_sources", "page_error"]


class Extraction(TypedDict):
    answer: str
    sources: list[Source]
    status: Status
    error: str | None


class QueryResult(Extraction):
    query_id: str
    keyword: str
    search_url: str


_READ_ANSWER = r"""
({selectors, deadlineReached}) => {
    const isVisible = node => node.getClientRects().length > 0
        && node.checkVisibility({visibilityProperty: true, opacityProperty: true});
    const visible = selector => [...document.querySelectorAll(selector)].find(isVisible);
    const result = (status, answer = "", sources = []) => ({status, answer, sources});

    const body = visible(selectors.body);
    const loading = visible(selectors.loading);
    if (!body && !loading && visible(selectors.no_answer)) return result("no_answer");

    if (body && !loading && visible(selectors.complete) && body.innerText.trim()) {
        const render = (node, depth = 0) => {
            if (node.nodeType === Node.TEXT_NODE) return node.textContent.replace(/\s+/g, " ");
            if (node.nodeType !== Node.ELEMENT_NODE || !isVisible(node)) return "";
            const tag = node.tagName;
            if (tag === "BR") return "\n";
            const children = level => [...node.childNodes].map(child => render(child, level)).join("");
            if (tag === "OL" || tag === "UL") {
                const items = [...node.children].filter(item => item.tagName === "LI");
                const step = node.reversed ? -1 : 1;
                let number = node.hasAttribute("start") ? node.start : (node.reversed ? items.length : 1);
                return "\n" + items.filter(isVisible).map(item => {
                    if (item.hasAttribute("value")) number = item.value;
                    const marker = tag === "OL" ? `${number}.` : "-";
                    number += step;
                    const content = [...item.childNodes].map(child => render(child, depth + 1)).join("").trim();
                    return `${"  ".repeat(depth)}${marker} ${content}`;
                }).join("\n") + "\n";
            }
            const content = children(depth);
            if (/^H[1-6]$/.test(tag)) {
                return `\n\n${"#".repeat(Number(tag[1]))} ${content.trim()}\n\n`;
            }
            if (tag === "P" || tag === "BLOCKQUOTE" || tag === "PRE") return "\n\n" + content.trim() + "\n\n";
            return getComputedStyle(node).display === "block" ? "\n" + content + "\n" : content;
        };
        const answer = render(body).replace(/ +\n/g, "\n").replace(/\n{3,}/g, "\n\n").trim();
        if (answer) {
            const sources = [];
            const seen = new Set();
            for (const link of document.querySelectorAll(selectors.source_links)) {
                if (!(link instanceof HTMLAnchorElement) || !isVisible(link)
                    || !link.getAttribute("href")?.trim()) continue;
                const name = link.innerText.trim() || link.getAttribute("aria-label")?.trim();
                if (!name || !["http:", "https:"].includes(link.protocol) || seen.has(link.href)) continue;
                seen.add(link.href);
                sources.push({name, url: link.href});
            }
            return result(sources.length ? "success" : "no_sources", answer, sources);
        }
    }

    if (deadlineReached) return result(body || loading ? "answer_timeout" : "no_answer");
    return false;
}
"""


def extract_answer(page: Page, selectors: AnswerSelectors, timeout_ms: int) -> Extraction:
    """等待完成信号后读取正文和引用，截止时区分缺失与未完成。"""
    if timeout_ms <= 0:
        raise ValueError("回答等待时限必须大于 0 毫秒。")

    arguments = {"selectors": asdict(selectors), "deadlineReached": False}
    try:
        handle = page.wait_for_function(_READ_ANSWER, arg=arguments, timeout=timeout_ms)
    except PlaywrightTimeoutError:
        arguments["deadlineReached"] = True
        content = page.evaluate(_READ_ANSWER, arguments)
    else:
        try:
            content = handle.json_value()
        finally:
            handle.dispose()

    error = f"综合回答等待超时（{timeout_ms} 毫秒）。" if content["status"] == "answer_timeout" else None
    return {**content, "error": error}
