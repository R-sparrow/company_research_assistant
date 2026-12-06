# 企业信息查询助手

## 项目目标

本项目计划制作一个企业公开信息查询助手，用于查询并整理企业的公开资料。

## 当前进度

第一阶段已经完成以下内容：

- 建立基础项目结构
- 创建 Streamlit 本地网页界面
- 支持输入企业名称
- 点击“开始查询”后显示输入提示或待查询的企业名称

当前版本不会执行联网搜索、网页抓取、新闻查询或本地模型调用。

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
