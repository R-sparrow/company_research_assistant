"""查询标识及其问题模板，按页面展示顺序定义。"""

BASIC_QUERIES = {
    "main_business": "{company_name}的主营业务是什么",
    "products": "{company_name}的产品是什么",
}

OPTIONAL_QUERIES = {
    "production_line": "{company_name}是否有生产线",
    "state_owned": "{company_name}是国有企业吗",
}
