# 01-python-ai-demo

一个用于学习和实践 **Python AI 应用 / RAG** 的示例项目。

项目从基础 AI Chat 出发，逐步加入会话记忆、Redis、流式输出、文档上传、Embedding、FAISS、Reranker 和 RAG，目标是把常见 AI 应用的核心链路完整跑通，并保留足够清晰的代码结构，便于继续扩展。

## 项目功能

目前已实现：

- FastAPI 聊天接口
- 浏览器端流式聊天
- Redis 会话历史持久化
- 多会话隔离与历史恢复
- Running Summary 上下文压缩
- TXT / PDF 知识文件上传
- PDF 按页解析
- Chunk 切分与 Metadata
- BGE 中文 Embedding
- FAISS 向量检索
- Cross-Encoder Reranker 精排
- Hybrid RAG / Strict RAG
- RAG Context 注入 LLM
- PDF 来源文件和页码 Metadata

## 核心流程

### 文档入库

```text
TXT / PDF
→ 文档解析
→ Chunk
→ Metadata
→ Embedding
→ FAISS
```

PDF 会按页解析，并保留页码信息：

```python
{
    "source": "example.pdf",
    "page": 4,
    "chunk_id": 0,
    "token_count": 267
}
```

### RAG 查询

```text
Question
→ Embedding
→ FAISS 粗召回
→ Reranker 精排
→ Threshold
→ Final TopK
→ RAG Context
→ DeepSeek
→ Answer
```

当前检索采用两阶段方案：

- **FAISS**：快速召回候选 Chunk
- **Reranker**：进一步判断 Question 与 Chunk 的相关性

## 技术栈

- Python 3.12
- FastAPI
- OpenAI SDK
- Redis
- sentence-transformers
- `BAAI/bge-small-zh-v1.5`
- `BAAI/bge-reranker-base`
- FAISS
- PyMuPDF
- tiktoken
- HTML / JavaScript
- marked
- DOMPurify

LLM 当前通过 OpenAI SDK 兼容接口调用公司 AI Gateway 的 `deepseek-v4-flash`。

## 项目结构

```text
01-python-ai-demo/
├── app/
│   ├── main.py
│   ├── models/
│   │   └── request.py
│   ├── services/
│   │   ├── ai.py
│   │   ├── memory.py
│   │   ├── context_service.py
│   │   ├── summary_service.py
│   │   ├── document_service.py
│   │   ├── chunk_service.py
│   │   ├── embedding_service.py
│   │   ├── faiss_vector_store.py
│   │   ├── reranker_service.py
│   │   ├── knowledge_service.py
│   │   └── rag_service.py
│   └── static/
│       └── chat.html
├── tests/
├── LEARNING_PROGRESS.md
├── requirements.txt
└── README.md
```

## 运行项目

### 1. 创建虚拟环境

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. 配置环境变量

在项目根目录创建 `.env`：

```dotenv
DEEPSEEK_API_KEY=你的模型调用密钥
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
# REDIS_PASSWORD=Redis启用密码时填写
```

### 3. 启动服务

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

访问：

- Chat：http://127.0.0.1:8000/
- Swagger：http://127.0.0.1:8000/docs

## HTTP 接口

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| GET | `/` | 聊天页面 |
| POST | `/chat` | 普通聊天 |
| POST | `/chat/stream` | 流式聊天 |
| GET | `/conversations/{conversation_id}/messages` | 获取会话历史 |
| POST | `/knowledge/upload` | 上传 TXT / PDF 到知识库 |

上传接口使用 `multipart/form-data`，当前支持：

- `.txt`
- `.pdf`

## 当前限制

- FAISS 索引和 Metadata 当前仍保存在进程内存中，服务重启后会丢失。
- 暂无知识文档列表、删除、更新和重建索引能力。
- 来源信息已经进入 Metadata，但还没有作为独立结构化 Citation 返回前端。
- 流式接口目前仍使用 `text/plain`，尚未升级为 SSE。
- 当前只支持 UTF-8 TXT 和可直接提取文本层的 PDF。

## 下一步

近期计划：

1. Source Attribution：让回答和来源信息分离
2. 返回结构化 `sources`
3. Streaming 从 `text/plain` 升级到 SSE
4. 前端展示 PDF 文件名和页码
5. FAISS 索引与 Metadata 持久化
6. 文档删除 / 更新 / 重建索引
7. Retrieval Evaluation
8. 后续再尝试 Milvus / pgvector 等向量数据库

## 学习记录

项目的详细学习过程、实验结果和阶段性总结统一记录在：

`LEARNING_PROGRESS.md`
