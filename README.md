# 01-python-ai-demo

一个用于学习和实践 **Python AI 应用 / RAG** 的完整示例项目。

项目从最初的 FastAPI + LLM Chat，逐步扩展到会话记忆、Redis、Streaming、Chunk、Embedding、FAISS、Reranker、Hybrid / Strict RAG、TXT / PDF 知识入库和 Metadata 来源追踪。

当前重点不是做生产级产品，而是把 AI 应用中各个关键模块拆开实现、调试并理解它们之间的数据流。

## 当前能力

### AI Chat
- FastAPI 提供普通聊天和流式聊天接口。
- 通过 OpenAI SDK 调用公司 AI Gateway 的 `deepseek-v4-flash`。
- 前端使用 `fetch + ReadableStream` 实现流式输出。
- 使用 `marked + DOMPurify` 渲染 Markdown 回答。

### 会话记忆
- 使用 `conversation_id` 区分不同聊天会话。
- 浏览器通过 `localStorage` 保存当前会话 ID。
- Redis 保存完整聊天历史。
- 页面刷新后可重新加载当前会话历史。
- 支持 Running Summary：
  - 保留最近两轮完整问答。
  - 更早的历史逐步压缩为摘要。
  - Redis 中仍保留完整原始历史。

### RAG 检索
当前查询链路：

```text
Question
→ Embedding
→ FAISS Recall
→ Reranker
→ Rerank Threshold
→ Final TopK
→ RAG Context
→ Conversation Context
→ DeepSeek
→ Answer
```

- Embedding：`BAAI/bge-small-zh-v1.5`
- 向量维度：512
- Embedding 使用 `normalize_embeddings=True`
- FAISS 当前使用 `IndexFlatIP`
- 因向量已归一化，Inner Product 可用于等价比较余弦相似度
- Reranker：`BAAI/bge-reranker-base`
- 已将粗召回和精排拆分：
  - FAISS / Embedding 负责 Recall
  - Cross-Encoder Reranker 负责 Precision
- 支持 `min_rerank_score` 过滤明显不相关资料

### Hybrid RAG / Strict RAG
业务服务已经实现两种回答策略：

- **Hybrid RAG**
  - 找到可靠知识库资料时使用 RAG Context。
  - 没有可靠资料时允许 LLM 使用自身训练知识回答。

- **Strict RAG**
  - 找不到可靠知识库资料时直接返回：
    `当前知识库中没有足够资料回答该问题。`
  - 不继续调用 LLM 自由回答。

当前 HTTP 聊天路由没有暴露 `strict_rag` 参数，因此通过网页 / 当前 API 调用时默认使用 Hybrid 模式。

## 知识入库

当前已经形成两类入库 Pipeline。

### TXT

```text
UploadFile
→ bytes
→ UTF-8 text
→ ChunkService
→ Chunk + Metadata
→ Embedding
→ FAISS
```

### PDF

```text
UploadFile
→ PDF bytes
→ PyMuPDF
→ Page
→ ChunkService
→ Chunk + Metadata(source/page/chunk_id/token_count)
→ Embedding
→ FAISS
```

PDF 按页解析，因此检索结果可以保留页码。

当前 Metadata 示例：

```python
{
    "source": "rag_pdf_parser_test.pdf",
    "page": 4,
    "chunk_id": 0,
    "token_count": 267,
}
```

## Chunk 策略

`ChunkService` 当前采用：

- 段落优先切分
- 默认最大 `500 token`
- 默认 `80 token overlap`
- 超长单段落退化为 token 窗口切分
- 使用 `cl100k_base` 做 token 计数

当前已知技术债：中文 token 硬切边界仍可能不够自然，后续可继续优化语义切分。

## HTTP 接口

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| GET | `/` | 返回聊天页面 |
| POST | `/chat` | 返回完整回答 JSON |
| POST | `/chat/stream` | `text/plain` 流式返回回答 |
| GET | `/conversations/{conversation_id}/messages` | 获取会话历史 |
| POST | `/knowledge/upload` | 上传 TXT / PDF 并写入当前 FAISS 知识库 |

聊天请求：

```json
{
  "conversation_id": "demo-001",
  "question": "什么是粗召回？"
}
```

上传接口使用 `multipart/form-data`，当前支持：

- `.txt`
- `.pdf`

其他格式返回 HTTP 400。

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
│   │   ├── vector_store.py
│   │   ├── faiss_vector_store.py
│   │   ├── reranker_service.py
│   │   ├── knowledge_service.py
│   │   └── rag_service.py
│   └── static/
│       └── chat.html
├── tests/
│   ├── data/
│   ├── test_chunk_service.py
│   ├── test_embedding_service.py
│   ├── test_vector_store.py
│   ├── test_faiss_vector_store.py
│   ├── test_faiss_hnsw_vector_store.py
│   ├── test_faiss_performance.py
│   ├── test_reranker_service.py
│   ├── test_rag_retrieval.py
│   ├── test_rag_service.py
│   ├── test_rag_ai.py
│   ├── test_rag_mode.py
│   ├── test_knowledge_ingestion.py
│   ├── test_pdf_parser.py
│   └── test_redis.py
├── LEARNING_PROGRESS.md
├── requirements.txt
└── README.md
```

## 安装与配置

Windows PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

在项目根目录配置 `.env`：

```dotenv
DEEPSEEK_API_KEY=替换为模型调用密钥
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
# REDIS_PASSWORD=需要密码时填写
```

模型网关当前配置在 AI / Summary Service 中：

```text
http://ai-token.anlanyun.com/v1
```

## 启动

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

访问：

- Chat：http://127.0.0.1:8000/
- Swagger：http://127.0.0.1:8000/docs

## 关键依赖

- FastAPI / Uvicorn
- Redis
- OpenAI SDK
- sentence-transformers
- PyTorch / Transformers
- FAISS CPU
- tiktoken
- PyMuPDF
- python-multipart

## 已完成的关键学习实验

- 手写 `np.dot()` 与 FAISS `IndexFlatIP` 结果对比
- `IndexFlatIP` vs HNSW 性能实验
- Recall@K 与 `efSearch` 权衡
- Similarity Threshold 局限实验
- FAISS 粗召回 + Cross-Encoder Reranker 两阶段检索
- Hybrid / Strict RAG 分支验证
- TXT 真实上传与入库
- PDF 按页解析、页码 Metadata 与检索验证
- FAISS TopK 超过实际向量数时的占位结果分析
- VS Code Debug 跟踪 Embedding → FAISS → Reranker → LLM Context

## 当前限制

1. **FAISS 仅在内存中**
   - 服务重启后向量索引和 `_documents` 会丢失。
   - 尚未实现 FAISS index / metadata 持久化。

2. **上传文档没有文档生命周期管理**
   - 暂无文档列表、删除、更新、重建索引。
   - 重复上传同一文件会继续向当前索引追加数据。

3. **来源引用还未结构化返回**
   - RAG Prompt 已携带 `source / page`。
   - 但当前回答来源仍依赖 LLM 是否主动生成。
   - 前端尚未独立显示可靠的 Citation / Sources。

4. **Streaming 协议仍是 `text/plain`**
   - 当前只能连续传回答文本。
   - 不适合同时传递结构化的 answer、sources、status 等事件。

5. **Strict RAG 尚未暴露到 HTTP 请求模型**
   - Service 已实现。
   - 当前 Web / API 路由默认仍是 Hybrid。

6. **文档格式有限**
   - 当前仅支持 UTF-8 TXT 和可直接提取文本层的 PDF。
   - 尚不支持 DOCX、扫描 PDF OCR、表格结构恢复等。

## 接下来计划

下一阶段优先把“回答内容”和“来源信息”彻底分离，完成可靠 Source Attribution：

```text
Retrieval Results
├── content  → RAG Context → LLM → Answer
└── metadata → Application → Sources
```

计划顺序：

1. 重构 `rag_service.py`
   - 检索结果只执行一次。
   - 同一份 results 同时生成 RAG Context 和 Sources。

2. 定义结构化 Sources
   - `source`
   - `page`
   - `chunk_id`
   - 可选 `similarity / rerank_score`

3. 普通 `/chat` 返回 `answer + sources`

4. 将流式接口从纯 `text/plain` 升级为可承载结构化事件的协议（优先学习 SSE）

5. 前端独立渲染：
   - AI Answer
   - 参考来源文件
   - PDF 页码

之后再继续：

- FAISS 索引与 Metadata 持久化
- 文档列表 / 删除 / 更新 / 重建索引
- Retrieval Evaluation
- Metadata Filter
- DOCX
- 更好的中文 / Markdown Chunk
- Milvus / pgvector 等独立向量数据库
- Docker 化与部署

## 学习记录

详细阶段性学习记录见：

`LEARNING_PROGRESS.md`
