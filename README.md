# 企业信息查询助手

## 项目目标

本项目计划制作一个企业公开信息查询助手，用于查询并整理企业的公开资料。

## 当前进度

已完成第一阶段和第二阶段第一部分（查询选项界面与搜索问题生成）。

- Streamlit 页面支持输入企业名称，点击“开始查询”时校验名称是否为空。
- 基础查询固定包含主营业务和产品。可选查询包含是否有生产线、是否为国有企业，默认均未勾选。
- `query_config.py` 集中管理问题模板和内部标识。`search.py` 按配置顺序生成带标识和完整搜索关键词的问题列表。
- 页面依次展示基础查询和已勾选的可选查询所生成的问题，并显示总数。

当前版本仅生成搜索问题。联网搜索、网页自动化、API 和 AI 模型接入留待后续阶段。

## 创建虚拟环境

在 VS Code 终端中运行：

```powershell
python -m venv .venv
```

激活虚拟环境：

```powershell
.venv\Scripts\Activate.ps1
```

## 安装依赖

```powershell
python -m pip install -r requirements.txt
```

## 启动 Streamlit

```powershell
streamlit run app.py
```

启动后，根据终端提示在浏览器中打开本地网页。
