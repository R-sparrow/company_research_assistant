"""生成企业搜索问题及百度搜索网址。"""

from collections.abc import Collection
from urllib.parse import urlencode

from query_config import BASIC_QUERIES, OPTIONAL_QUERIES


def generate_search_queries(
    company_name: str, selected_query_ids: Collection[str]
) -> list[dict[str, str]]:
    queries = BASIC_QUERIES.copy()
    queries.update(
        {
            query_id: template
            for query_id, template in OPTIONAL_QUERIES.items()
            if query_id in selected_query_ids
        }
    )

    return [
        {"id": query_id, "keyword": template.format(company_name=company_name)}
        for query_id, template in queries.items()
    ]


def generate_baidu_search_url(keyword: str) -> str:
    return "https://www.baidu.com/s?" + urlencode({"wd": keyword})
