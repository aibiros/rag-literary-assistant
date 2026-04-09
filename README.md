# 红楼问答台

这是一个基于 LangChain 的 RAG 智能问答项目，后端使用 FastAPI，前端是静态网页工作台。当前项目已经支持：

- DeepSeek 作为问答模型
- OpenAI `text-embedding-3-small` 作为 embedding 模型
- Chroma 向量检索
- 本地文档导入与样例库导入
- 引用片段展示
- 当 embedding 配置不可用时，自动回退到本地词法检索

## 项目结构

- `app/`：后端代码
- `web/`：前端页面、样式和脚本
- `data/docs/`：本地文档知识库目录
- `data/samples/`：样例知识库目录
- `data/chroma/`：索引与本地检索数据
- `tests/`：自动化测试

## 环境准备

建议使用 Python 3.11。

1. 创建虚拟环境

```bash
python -m venv .venv
```

2. 激活虚拟环境

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

3. 安装依赖

```bash
pip install -r requirements.txt
```

## 环境变量

项目读取以下环境变量：

### DeepSeek 问答模型

- `DEEPSEEK_API_KEY`
- `DEEPSEEK_BASE_URL`
- `DEEPSEEK_CHAT_MODEL`

如果后两项未提供，代码默认使用：

- `https://api.deepseek.com`
- `deepseek-chat`

### OpenAI Embedding

- `EMBEDDING_API_KEY`
- `EMBEDDING_BASE_URL`
- `EMBEDDING_MODEL`

如果 embedding 配置不可用，系统仍可运行，但会退回到本地词法检索，而不是向量检索。

你可以参考 `.env.example`，或者直接在系统环境变量中设置这些值。

## 启动项目

```bash
uvicorn app.main:app --reload
```

启动后打开：

```text
http://127.0.0.1:8000
```

## 使用方式

### 方式一：使用样例知识库

1. 把样例文本放到 `data/samples/`
2. 打开网页
3. 点击“重建样例知识库”
4. 等待建库完成后开始提问

### 方式二：使用本地文档知识库

1. 把 `.md`、`.txt` 文件放到 `data/docs/`
2. 打开网页
3. 点击“重建本地文档库”
4. 建库完成后开始问答

## 当前实现说明

- 回答会附带引用片段，便于回看原文
- 页面加载时会自动检查是否已有本地索引
- 向量入库已改为分批提交，避免 embedding 单次请求 token 超限
- 当前前端已经重做为双栏工作台式界面

## 运行测试

```bash
pytest -v
```

## 常见问题

### 1. 页面右上角显示“未建库”

说明当前本地没有可用索引，或者尚未重建知识库。点击“重建样例知识库”或“重建本地文档库”即可。

### 2. 能不能只用 DeepSeek，不配 embedding？

可以。系统会自动回退到词法检索，但检索质量通常不如向量检索。

### 3. 为什么已经有文本，回答还是说证据不足？

这通常是因为：

- 问题过于宽泛
- 检索命中的章节不准确
- 当前文本中没有直接证据

建议把问题问得更具体一些，例如人物、章节或情节级问题。
