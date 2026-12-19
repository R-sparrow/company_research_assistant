# 企业信息查询助手

## 项目目标

本项目计划制作一个企业公开信息查询助手，用于查询并整理企业的公开资料。

## 当前进度

已完成第二阶段第三部分。技术路线是直接提取百度页面已有的 AI 综合回答及引用来源，保留原文的标题、段落和列表结构。项目无需 Ollama、Qwen 或其他本地模型。

- Streamlit 页面支持输入企业名称，点击“开始查询”时校验名称是否为空。
- 基础查询固定包含主营业务和产品。可选查询包含是否有生产线、是否为国有企业，默认均未勾选。
- `query_config.py` 集中管理问题模板和内部标识。`search.py` 按配置顺序生成带标识和完整搜索关键词的问题列表。
- 页面依次展示完整搜索问题及对应的百度搜索链接，并显示总数。链接可手动打开。
- `browser.py` 使用 Playwright 以可见模式启动本机 Microsoft Edge，在独立上下文中加载页面，等待并提取回答，然后关闭上下文和浏览器。
- `extractor.py` 通过 `AnswerSelectors` 集中管理正文、完成标记、加载标记、无回答标记和引用链接的 CSS 选择器。

本阶段的 Streamlit 页面继续提供手动打开的百度搜索链接。提取模块独立运行，自动化验证仅使用本地模拟页面。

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

浏览器验证需要 Windows 已安装并能正常打开 Microsoft Edge 稳定版。Playwright 使用 `channel="msedge"` 调用系统浏览器，安装 Python 依赖即可，无需运行 `playwright install` 下载 Chromium。自动化会话使用独立上下文。启动失败时，查询结果的 `error` 会包含中文提示及 Playwright 的错误详情。

在项目目录中运行以下命令。Edge 会短暂打开本地模拟网页，提取结束后自动关闭。测试覆盖正文结构和引用、动态生成、缺失引用、无综合回答、生成超时和页面访问失败。

```powershell
python -m unittest discover -s tests -v
```

## 调用与返回结果

`visit_page(url, *, query_id, keyword, selectors)` 接收待访问地址、查询标识、完整搜索问题和定位规则。可用 `timeout_ms` 和 `answer_timeout_ms` 分别设置页面访问和回答生成的等待上限，默认分别为 15 秒和 20 秒。

函数返回 `query_id`、`keyword`、`answer`、`sources`、`search_url`、`status` 和 `error`。其中 `sources` 是含 `name` 和 `url` 的列表，`search_url` 是由 `keyword` 生成的百度搜索链接。测试访问本地页面时，结果中仍保留该搜索链接。正文以纯文本保存，标题和列表使用 Markdown 标记。引用来源来自定位规则匹配到的可见链接。

| `status` | 判定条件 |
| --- | --- |
| `success` | 页面出现完成标记，正文和引用均可读取。 |
| `no_sources` | 已取得完整正文，但未找到可用的引用链接。 |
| `no_answer` | 页面明确显示无回答，或到达等待上限时页面中没有可见的回答区域和生成标记。 |
| `answer_timeout` | 到达等待上限时已发现回答区域或生成标记，但回答仍未完成。 |
| `page_error` | 浏览器启动、页面导航或页面内容读取失败，或页面返回 HTTP 错误。 |

生成超时、无回答及访问失败时，`answer` 和 `sources` 为空。生成超时和访问失败会在 `error` 中给出详情，其余状态的 `error` 为 `None`。

## 真实页面适配

`tests/test_browser.py` 中的 CSS 选择器仅对应模拟 HTML。取得允许后，可用人工保存的公开页面片段离线核实百度的正文范围、生成与完成标记、无回答提示及引用区域。动态场景需要保存生成中和完成后的片段，并确认完成标记出现时引用列表也已就绪。真实百度页面的选择器目前尚待配置与验证。

## 启动 Streamlit

```powershell
streamlit run app.py
```

启动后，根据终端提示在浏览器中打开本地网页。
