import streamlit as st


st.title("企业信息查询助手")

company_name = st.text_input(
    "企业名称",
    placeholder="请输入完整企业名称",
)

if st.button("开始查询"):
    company_name = company_name.strip()

    if not company_name:
        st.warning("请输入企业名称")
    else:
        st.write(f"正在查询：{company_name}")
