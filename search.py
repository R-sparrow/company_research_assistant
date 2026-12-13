"""根据查询配置生成企业搜索问题。"""

from collections.abc import Collection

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
