import streamlit as st

from query_config import BASIC_QUERIES, OPTIONAL_QUERIES
from search import generate_baidu_search_url, generate_search_queries


st.title("企业信息查询助手")

company_name = st.text_input(
    "企业名称",
    placeholder="请输入完整企业名称",
)

st.subheader("基础查询")
for template in BASIC_QUERIES.values():
    st.text(template.format(company_name="该企业"))

st.subheader("可选查询")
selected_query_ids = []
for query_id, template in OPTIONAL_QUERIES.items():
    if st.checkbox(template.format(company_name="该企业"), key=query_id):
        selected_query_ids.append(query_id)

if st.button("开始查询"):
    company_name = company_name.strip()

    if not company_name:
        st.warning("请输入企业名称")
    else:
        queries = generate_search_queries(company_name, selected_query_ids)
        st.subheader(f"搜索问题（共 {len(queries)} 条）")
        for number, query in enumerate(queries, start=1):
            keyword = query["keyword"]
            st.text(f"{number}. {keyword}")
            st.markdown(f"[在百度搜索]({generate_baidu_search_url(keyword)})")
