# 企业信息查询助手

## 项目目标

本项目计划制作一个企业公开信息查询助手，用于查询并整理企业的公开资料。

## 当前进度

已完成第一阶段及第二阶段的前两部分，包括查询选项、搜索问题生成、百度搜索链接和浏览器自动化基础功能。

- Streamlit 页面支持输入企业名称，点击“开始查询”时校验名称是否为空。
- 基础查询固定包含主营业务和产品。可选查询包含是否有生产线、是否为国有企业，默认均未勾选。
- `query_config.py` 集中管理问题模板和内部标识。`search.py` 按配置顺序生成带标识和完整搜索关键词的问题列表。
- 页面依次展示完整搜索问题及对应的百度搜索链接，并显示总数。链接可手动打开。
- `browser.py` 使用 Playwright 以可见模式启动本机 Microsoft Edge，在独立上下文中访问网页，处理加载超时，并在访问结束后关闭上下文和浏览器。

自动化验证使用本地模拟网页。自动访问百度留待确认平台访问许可后接入，搜索结果提取、新闻搜索、API 和 AI 模型接入属于后续阶段。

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

在项目目录中激活虚拟环境后，安装 Streamlit 和 Playwright：

```powershell
python -m pip install -r requirements.txt
```

## Microsoft Edge 环境与本地验证

浏览器验证需要 Windows 已安装并能正常打开 Microsoft Edge 稳定版。Playwright 使用 `channel="msedge"` 调用系统浏览器，安装 Python 依赖即可，无需运行 `playwright install` 下载 Chromium。自动化会话使用独立上下文，日常 Edge 的登录状态与浏览数据继续保留在原有配置中。启动失败时，终端会显示中文提示及 Playwright 的错误详情。

在项目目录中运行以下命令。Edge 会短暂打开内嵌模拟网页，加载完成后自动关闭，终端显示成功提示。

```powershell
python -c "from browser import visit_page; visit_page('data:text/html,<title>Local test</title><h1>Local test</h1>'); print('Edge smoke test passed')"
```

## 启动 Streamlit

```powershell
streamlit run app.py
```

启动后，根据终端提示在浏览器中打开本地网页。
