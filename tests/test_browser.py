"""用本地模拟 HTML 验证 Edge 中的回答提取。"""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from urllib.parse import parse_qs, quote, urlsplit

from browser import visit_page
from extractor import AnswerSelectors


SELECTORS = AnswerSelectors(
    body="[data-answer-body]",
    complete='[data-answer-state="complete"]',
    loading='[data-answer-state="loading"]',
    no_answer="[data-no-answer]",
    source_links="[data-sources] a",
)

SOURCE = '<a href="https://example.com/company">企业公开资料</a>'


class BrowserTest(TestCase):
    def visit(self, url, answer_timeout_ms=3_000):
        result = visit_page(
            url,
            query_id="main_business",
            keyword="示例公司的主营业务是什么",
            selectors=SELECTORS,
            answer_timeout_ms=answer_timeout_ms,
        )
        self.assertEqual(
            set(result),
            {"query_id", "keyword", "answer", "sources", "search_url", "status", "error"},
        )
        self.assertEqual(result["query_id"], "main_business")
        self.assertEqual(result["keyword"], "示例公司的主营业务是什么")
        search_url = urlsplit(result["search_url"])
        self.assertEqual((search_url.scheme, search_url.netloc, search_url.path), ("https", "www.baidu.com", "/s"))
        self.assertEqual(parse_qs(search_url.query)["wd"], [result["keyword"]])
        return result

    def visit_html(self, html, answer_timeout_ms=3_000):
        url = "data:text/html;charset=utf-8," + quote("<!doctype html>" + html)
        return self.visit(url, answer_timeout_ms)

    def test_complete_answer_preserves_structure_and_reads_sources(self):
        result = self.visit_html(f"""
            <section data-answer-state="complete">
                <article data-answer-body>
                    <h2>主营业务</h2>
                    <p>第一段包含<strong>工业设备</strong>。</p>
                    <p>第二段是服务范围。</p>
                    <ol><li>生产设备<ul><li>泵</li></ul></li><li>维修服务</li></ol>
                    <p hidden>不可见内容</p>
                </article>
                <aside data-sources>
                    {SOURCE}{SOURCE}
                    <a href="javascript:void(0)">无效出处</a>
                    <a href="https://example.com/hidden" hidden>隐藏出处</a>
                </aside>
            </section>
            <a href="https://example.com/other">其他搜索结果</a>
        """)
        self.assertEqual(result["status"], "success")
        self.assertEqual(
            result["answer"],
            "## 主营业务\n\n第一段包含工业设备。\n\n第二段是服务范围。\n\n"
            "1. 生产设备\n  - 泵\n2. 维修服务",
        )
        self.assertEqual(result["sources"], [{"name": "企业公开资料", "url": "https://example.com/company"}])
        self.assertIsNone(result["error"])

    def test_waits_for_dynamic_answer_and_citations(self):
        result = self.visit_html(f"""
            <section id="panel" data-answer-state="loading">
                <article id="body" data-answer-body><p>生成中</p></article>
                <aside id="sources" data-sources></aside>
            </section>
            <script>
                setTimeout(() => {{
                    document.querySelector("#body").innerHTML = "<p>完整回答。</p>";
                    document.querySelector("#sources").innerHTML = '{SOURCE}';
                    document.querySelector("#panel").dataset.answerState = "complete";
                }}, 400);
            </script>
        """)
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["answer"], "完整回答。")
        self.assertEqual(len(result["sources"]), 1)
        self.assertIsNone(result["error"])

    def test_complete_answer_without_sources(self):
        result = self.visit_html('<article data-answer-body data-answer-state="complete">完整回答。</article>')
        self.assertEqual(result["status"], "no_sources")
        self.assertEqual(result["answer"], "完整回答。")
        self.assertEqual(result["sources"], [])
        self.assertIsNone(result["error"])

    def test_explicitly_missing_answer(self):
        result = self.visit_html("<p data-no-answer>无综合回答</p>")
        self.assertEqual(result["status"], "no_answer")
        self.assertEqual(result["answer"], "")
        self.assertEqual(result["sources"], [])
        self.assertIsNone(result["error"])

    def test_missing_answer_without_marker(self):
        result = self.visit_html("<h1>普通搜索结果</h1>", answer_timeout_ms=300)
        self.assertEqual(result["status"], "no_answer")
        self.assertIsNone(result["error"])

    def test_loading_timeout_does_not_return_partial_answer(self):
        result = self.visit_html(
            '<article data-answer-body data-answer-state="loading">尚未生成完</article>',
            answer_timeout_ms=300,
        )
        self.assertEqual(result["status"], "answer_timeout")
        self.assertEqual(result["answer"], "")
        self.assertEqual(result["sources"], [])
        self.assertIn("300", result["error"])

    def test_loading_marker_without_answer_body_still_times_out(self):
        result = self.visit_html(
            '<p data-answer-state="loading">正在生成</p><p data-no-answer>无综合回答</p>',
            answer_timeout_ms=300,
        )
        self.assertEqual(result["status"], "answer_timeout")
        self.assertIn("300", result["error"])

    def test_page_access_failure(self):
        with TemporaryDirectory() as directory:
            result = self.visit((Path(directory) / "missing.html").as_uri())
        self.assertEqual(result["status"], "page_error")
        self.assertEqual(result["answer"], "")
        self.assertEqual(result["sources"], [])
        self.assertIn("页面访问失败", result["error"])
