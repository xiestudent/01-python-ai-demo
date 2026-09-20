# 01-python-ai-demo 学习记录

## 项目目标

从 Java 后端开发过渡到 Python AI 应用开发，
独立完成一个基础 AI Chat 服务，并逐步实现完整 RAG 能力。

## 已完成

### Python / 工程基础
- Python 3.12
- VS Code
- venv / pip / .env
- Git / GitHub
- VS Code Debug / `debugpy`
- 已能通过断点观察 Embedding、FAISS、Reranker、LLM Context 的数据流
- 进一步理解 Python 缩进会直接决定代码块与控制流，已通过 Debug 定位并修复一次 `for` 循环缩进问题

### FastAPI
- POST `/chat`
- POST `/chat/stream`
- Pydantic 请求模型
- Swagger
- VS Code Debug
- FastAPI `lifespan` 启动初始化

### LLM
- OpenAI SDK
- 公司 DeepSeek 网关
- System Prompt
- Streaming

### 会话管理
- `conversation_id`
- Redis 持久化
- 多会话隔离
- 刷新恢复历史
- localStorage
- Running Summary
- Recent Turns

### 前端
- HTML + JS
- Fetch
- ReadableStream
- Markdown 渲染
- 网页端流式聊天

### RAG：Chunk
- Chunk 基础流程
- `chunk_size / overlap`
- 段落优先切分
- `tiktoken / cl100k_base` 基本原理
- 理解正确入库顺序：Document → Parse/Clean → Chunk → Metadata → Embedding
- 已发现中文按 token 硬切可能出现边界不自然、乱码等问题，暂作为技术债保留

### RAG：Embedding
- 使用 `sentence-transformers`
- 使用 `BAAI/bge-small-zh-v1.5`
- 文本 Chunk → 512 维 Vector
- 用户问题 → Query Vector
- 文档和问题使用同一个 Embedding 模型
- `normalize_embeddings=True`：把向量长度归一化为 1
- 理解 Embedding 不负责回答问题，只负责把语义映射成可计算的向量

### RAG：相似度与 TopK
- 理解 Cosine Similarity（余弦相似度）
- 理解向量方向越接近，语义通常越相似
- 归一化后可直接使用 `np.dot()` 计算余弦相似度
- 理解 Dot Product / Inner Product 与 Cosine Similarity 的关系
- 对全部 Chunk 相似度排序并取 TopK
- 理解 similarity 属于 `Question × Chunk` 的关系，不是 Chunk 自身固定属性

### RAG：内存版 Vector Store
- 使用 Python List 保存 Chunk + Vector
- `add_vectors()` 保存文本与向量
- `search_vectors()` 遍历全部向量并通过 `np.dot()` 检索 TopK
- 理解该方案属于 Brute Force / Exact Search

### RAG：FAISS 精确检索
- 安装并使用 `faiss-cpu`
- 使用 `IndexFlatIP`
- `index.add()` 添加向量
- `index.search()` 返回 `scores + indices`
- 理解 `IP = Inner Product`
- 因 Embedding 已归一化，`IndexFlatIP` 的分数与当前 `np.dot()` Cosine Similarity 结果一致
- 已验证同一批数据下，手写 `np.dot()` 与 FAISS `IndexFlatIP` 的 TopK 和分数一致
- 理解 `IndexFlatIP` 是 Exact Search，并不是图搜索

### RAG：FAISS HNSW / ANN
- 理解 Exact Search 与 ANN（Approximate Nearest Neighbor）的区别
- 理解 HNSW 通过图结构缩小搜索范围
- 已使用 `IndexHNSWFlat`
- 理解关键参数：`M / efConstruction / efSearch`
- 理解 Recall@K
- 已完成 1 万 / 5 万个 512 维随机向量的 Flat 与 HNSW 性能实验
- 观察到 HNSW 查询更快，但建索引更慢；`efSearch` 增大后 Recall 提升、查询优势下降
- 1 万向量、`efSearch=256` 时实验约 Recall@10 = 86.8%，查询约快 2.46 倍

### RAG：检索接入真实 AI Chat
- 实现 `rag_service.py`
- `retrieve_relevant_chunks()`：Question → Embedding → FAISS TopK
- `build_rag_context()`：把检索 Chunk 整理成 LLM 可读 Context
- RAG Context 作为额外 `system` message 注入 DeepSeek
- Redis 只保存用户真实问题和 AI 回答，不保存拼接后的 RAG Prompt
- 已完成端到端：Question → Embedding → FAISS → RAG Context → DeepSeek → Answer

### RAG：Streaming / Web Chat
- 提取 `build_ai_context()`
- `ask_deepseek()` 与 `stream_deepseek()` 共用 Conversation Context + RAG Context
- 网页 `/chat/stream` 已验证可基于检索资料流式回答

### RAG：知识库启动初始化
- 新增 `knowledge_service.py`
- FastAPI `lifespan` 启动时自动初始化 Demo Knowledge
- 理解当前 FAISS 仍驻留 Python 进程内存中，进程退出后数据消失

### RAG：Retrieval Quality / Threshold
- 理解 `TopK != 都相关`
- 已验证：
  - Redis 正确资料 similarity 约 `0.6484`
  - FAISS 正确资料 similarity 约 `0.5997`
  - Spring Boot / MySQL 无答案时，FastAPI 错误资料仍可达到约 `0.58`
- 理解固定 similarity threshold 容易误杀正确资料
- 理解 FAISS 只能在已有候选中排序，不能判断知识库是否真的存在答案
- 理解 Top1、绝对 similarity、Top1-Top2 gap 都不足以稳定判断相关性

### RAG：Reranker / 精排
- 使用 `BAAI/bge-reranker-base`
- 实现独立 `reranker_service.py`
- 理解 Bi-Encoder Embedding 与 Cross-Encoder Reranker 的区别
- 理解：
  - FAISS / Embedding 负责高效粗召回
  - Reranker 负责少量候选的精排
- 已形成两阶段检索：

```text
Question
→ Embedding
→ FAISS TopN Candidate
→ Reranker
→ Rerank Threshold
→ Final TopK
```

- 已验证：
  - Redis 问题正确 Chunk rerank score 约 `0.9978`
  - FAISS 问题正确 Chunk rerank score 约 `0.9981`
  - Spring Boot / MySQL 无答案时全部候选 rerank score 约 `0.00004`
- 理解 Reranker 仍然会排序，第一名不等于一定相关
- 理解 `similarity` 与 `rerank_score` 是两套不同评分体系
- 理解 `Recall First, Precision Second`

### RAG：Hybrid / Strict RAG
- 已实现并测试 Hybrid RAG 与 Strict RAG
- Hybrid：知识库无答案时允许模型使用自身知识回答
- Strict：知识库无可靠资料时直接返回“当前知识库中没有足够资料回答该问题”
- 已验证四种情况：
  - 有知识 + Hybrid：知识库回答
  - 有知识 + Strict：知识库回答
  - 无知识 + Hybrid：模型自身知识回答
  - 无知识 + Strict：明确拒绝知识库外回答
- 理解企业制度、合同、操作手册等高约束知识库通常更适合 Strict RAG

### RAG：Metadata 与知识入库 Pipeline
- Vector Store 从仅保存纯文本升级为保存 `Document + Metadata`
- Metadata 当前包含：
  - `source`
  - `chunk_id`
  - `token_count`
- 理解 Metadata 的作用：
  - 来源追踪 / Citation
  - 后续按文档、部门、页码等过滤
  - 文档更新与删除定位
  - 调试与问题追踪
- 新增 / 完善 `index_text(text, source)` 入库流程
- 已完成纯文本真实入库测试：

```text
Raw Text
→ ChunkService
→ Chunk + Metadata
→ Embedding
→ FAISS
→ Query
→ FAISS Recall
→ Reranker
→ 返回 Content + Metadata
```

- 已验证测试文档 `project-introduction.txt`：
  - 入库 Chunk 数量：1
  - Embedding Score 约 `0.5659`
  - Rerank Score 约 `0.5806`
  - Metadata 可正确返回 `source / chunk_id / token_count`

### RAG：FAISS TopK 边界与 Debug
- 理解当 FAISS 只有 1 条向量却请求 Top10 时，会返回：
  - 1 个有效结果
  - 其余 `index=-1`
  - score 约为 float32 最小值 `-3.4028235e+38` 作为占位
- 理解 `index=-1` 是无效 FAISS 结果，必须过滤
- 理解 Python `list[-1]` 会取最后一个元素，因此无效 index 如果未过滤会造成错误映射
- 已通过 Debug 定位一次异常 similarity，最终原因是 `document = _documents[index]` / `results.append()` 缩进到了 `for` 循环之外
- 修复后 similarity 恢复正常
- 后续可增加：

```python
actual_top_k = min(top_k, _index.ntotal)
```

减少无意义占位结果，同时保留 `if index < 0: continue` 作为防御性保护


### RAG：真实文件上传与文档解析
- 已实现 POST `/knowledge/upload`
- 理解 `UploadFile / multipart/form-data`
- 当前支持：
  - UTF-8 TXT
  - PDF
- TXT 入库流程：

```text
UploadFile
→ bytes
→ UTF-8 text
→ Chunk
→ Metadata
→ Embedding
→ FAISS
```

- PDF 使用 `PyMuPDF` 按页提取文本
- 新增 `index_pages()`，PDF 入库流程：

```text
PDF
→ Page
→ Chunk
→ Metadata(source/page/chunk_id/token_count)
→ Embedding
→ FAISS
```

- 已使用 4 页测试 PDF 验证：
  - PDF 文本解析正常
  - 入库 Chunk 数量：4
  - “Strict RAG 在没有可靠资料时会怎样？”正确命中第 4 页
  - Metadata 可正确返回 `source / page / chunk_id / token_count`
- 已通过 Swagger 验证 TXT / PDF 上传后可直接参与网页 RAG 问答

### RAG：Structured Source Attribution
- 理解“Metadata 已进入 Vector Store”不等于“LLM 一定会输出来源”
- 明确架构原则：
  - Answer 属于生成式信息，由 LLM 负责
  - Source / Page 属于确定性信息，由应用程序负责
- 重构 Retrieval 数据流：
  - `retrieve_relevant_chunks()` 只执行一次
  - 同一份 Retrieval Results 同时生成 RAG Context 与 Sources
- `build_rag_context(results)`：只负责把检索结果整理为 LLM Context
- `build_sources(results)`：从 Metadata 中构造结构化来源
- `build_ai_context()` 当前返回：
  - `context`
  - `rag_results`
  - `sources`
- 普通 `POST /chat` 已升级为返回：

```json
{
  "conversation_id": "source-test-001",
  "answer": "模型回答",
  "sources": [
    {
      "source": "rag_pdf_parser_test.pdf",
      "page": 3,
      "chunk_id": 0
    }
  ]
}
```

- 已验证：
  - 知识库命中时：Answer + Sources
  - Hybrid RAG 无知识库命中时：Answer + `[]`

### Streaming：SSE 与结构化事件
- `POST /chat/stream` 已从纯 `text/plain` 升级为 `text/event-stream`
- 理解 SSE 基本格式：

```text
event: content
data: {"content":"..."}

event: sources
data: {"sources":[...]}

event: done
data: {}
```

- 服务端 Streaming 当前定义三类业务事件：
  - `content`
  - `sources`
  - `done`
- 使用 `encode_sse()` 将业务事件编码为 SSE
- 已配置：
  - `Cache-Control: no-cache`
  - `X-Accel-Buffering: no`
- 前端仍使用 `fetch + ReadableStream` 处理 POST SSE
- 理解原生 `EventSource` 更偏向 GET 场景，不适合当前带 JSON body 的 POST Chat
- 前端已实现 SSE buffer 解析，理解：
  - 网络分片边界 != SSE 事件边界
  - 必须等待 `\n\n` 才能确认完整事件
- 已验证浏览器 Console 能正确收到：
  - RAG 来源文件
  - PDF 页码
  - chunk_id

### 前端：Citation UI
- 前端已新增独立的来源显示区域
- SSE `sources` 事件不再只打印 Console，而是渲染到当前 AI 回答下方
- 展示格式：

```text
参考来源
📄 rag_pdf_parser_test.pdf · 第 3 页
```

- 前端会按 `source + page` 去重，避免同一页多个 Chunk 重复展示
- 当前 Citation 是由 Retrieval Metadata 确定性生成，不依赖 LLM 自己输出


### Conversation Message / Citation 持久化
- `add_message()` 已支持可选 `sources`
- Assistant 消息可持久化为：

```python
{
    "role": "assistant",
    "content": "...",
    "sources": [
        {
            "source": "rag_pdf_parser_test.pdf",
            "page": 3,
            "chunk_id": 0
        }
    ]
}
```

- Redis 中 Answer 与 Sources 已作为同一条 Conversation Message 保存
- 页面刷新后 `loadHistory()` 可恢复 Answer + Citation
- 兼容旧消息：旧数据没有 `sources` 时按空列表处理
- 理解应用自己的 Conversation Message 与发给 LLM 的 Provider Message 不是同一个数据模型
- `build_context()` 只向 LLM 提取标准的 `role + content`，避免把 `sources` 等业务字段直接传给模型接口

### RAG：FAISS / Knowledge Base 持久化
- 已实现 `save_vector_store()` / `load_vector_store()`
- 当前持久化文件：
  - `data/vector_store/faiss.index`
  - `data/vector_store/documents.json`
- `faiss.write_index()`：把内存 FAISS Index 写入磁盘
- `faiss.read_index()`：应用启动时恢复 FAISS Index
- Documents / Metadata 同步写入 JSON
- `add_vectors()` 完成向量和 Document 写入后自动持久化
- FastAPI `lifespan` 启动时自动加载知识库
- 增加一致性保护：

```python
if _index.ntotal != len(_documents):
    raise RuntimeError("FAISS 索引数量与 documents 数量不一致")
```

- 已验证：上传 PDF → 正常检索 → 停止 FastAPI → 重启 → 不重新上传 PDF，仍可正常检索并返回 Citation
- 进一步理解 FAISS Index 与 `_documents` 必须保持严格的下标一一对应关系

### RAG：Retrieval Debug / Threshold 误杀案例
- 测试问题：`什么是精排？`
- 正确资料位于 `rag_pdf_parser_test.pdf` 第 3 页
- Debug 验证：
  - FAISS 已成功召回正确 Chunk
  - similarity 约 `0.415`
  - Reranker 仍将正确 Chunk 排在第一
  - rerank score 约 `0.061`
  - 当前 `min_rerank_score=0.1`，因此被 Threshold 过滤
  - 最终 `sources=[]`
- 理解：
  - Reranker 排第一不代表一定通过绝对阈值
  - 固定 Threshold 会存在误杀，需要通过测试集校准
  - 模型最终回答正确，不代表 RAG 一定检索成功；答案也可能来自 Conversation Context 或模型自身知识
- 当前阶段不继续手工微调 0.1 / 0.05 等参数，作为 Retrieval Evaluation 技术债保留
- Chunk 粒度较宽可能稀释局部主题，也是后续可优化方向

## 当前理解

- RAG 可以拆成两条主 Pipeline：

```text
【Ingestion Pipeline】
Document
→ Parse / Clean
→ Chunk
→ Metadata
→ Embedding
→ Vector Store
→ Persistence

【Retrieval + Generation Pipeline】
Question
→ Embedding
→ FAISS Recall
→ Reranker
→ Threshold
→ Final TopK
→ RAG Context
→ Conversation Context
→ LLM
→ Answer
→ Structured Sources
```

- Chunk 与 Query 必须使用同一个 Embedding 模型
- Embedding 用于语义向量化，不负责切文本或回答问题
- `IndexFlatIP` 是精确搜索；HNSW 是 ANN 图搜索
- FAISS 负责候选召回，Reranker 负责候选精排
- similarity 更适合 Recall 排序，不适合作为绝对“相关 / 不相关”判断
- Reranker 更适合 Precision，但仍需要结合测试集校准阈值
- Metadata 是知识库管理、来源追踪、过滤、删除和重建的基础
- FAISS Index 只保存向量索引，业务 Document / Metadata 仍需要独立存储
- 应用数据模型与 LLM Provider 数据模型应分离
- 当前 AI 回答可能同时受到三类信息影响：
  - RAG Knowledge
  - Conversation Memory
  - Model Knowledge
- 因此调试 RAG 时不能只看“回答是否正确”，必须观察 Retrieval Results、similarity、rerank score 与 Sources
- LLM 外部的检索、记忆、策略、Metadata、持久化、过滤与控制逻辑，是 AI 应用架构的重要组成部分

## 当前阶段

`01-python-ai-demo` 已进入 **收尾阶段**。

目前核心链路已经完整跑通：

```text
TXT / PDF Upload
→ Parse
→ Chunk
→ Metadata
→ Embedding
→ FAISS
→ Vector Store Persistence
→ FastAPI Restart Recovery
→ FAISS Recall
→ Reranker
→ Threshold
→ RAG Context
→ Conversation Context
→ DeepSeek
→ SSE Streaming
→ Structured Sources
→ Citation UI
→ Redis Message Persistence
→ Refresh Recovery
```

项目已经完成了第一阶段最重要的学习目标：从最基础的 Python 调用 LLM，逐步搭建出一个具备 Chat、Memory、RAG、Streaming、Citation 和持久化能力的完整 AI 应用骨架。

接下来不再无限扩展高级 RAG 细节。中文 Chunk、复杂 Hybrid Search、Query Rewrite、GraphRAG、复杂 Threshold 调参、HNSW / IVF 深挖等先作为技术债，后续在真实需求或专项学习中处理。

## 01-python-ai-demo 收尾计划

### 1. Knowledge Base Management / Document 实体

目标：让知识库从“只有 Chunk + Vector”升级为真正具有 Document 生命周期。

重点：
- 保存原始 TXT / PDF 文件
- 为文档生成 `document_id`
- 建立简单 Document Registry
- 记录：
  - document_id
  - filename
  - file_type
  - chunk_count
  - created_at
  - status
- 提供文档列表
- 能按 document_id 删除文档
- 理解 FAISS 不适合直接删除任意向量时，如何通过“删除 Document → 重新构建 Index”解决
- 为后续 Citation 点击原始文件、文档更新和版本管理建立基础

建议第一版保持简单：

```text
data/
├── uploads/
│   └── 原始 PDF / TXT
└── vector_store/
    ├── faiss.index
    ├── documents.json
    └── document_registry.json
```

### 2. Retrieval Evaluation Lite

目标：从“人工试几个问题”升级为最基本的可重复评测。

准备约 10～20 个测试问题，每条至少记录：

```text
question
expected_source
expected_page / expected_chunk
retrieved_top_k
top1_similarity
top1_rerank_score
hit / miss
```

重点理解：
- Hit@K / Recall@K
- 正确资料是否进入粗召回
- 正确资料是否被 Reranker 排到前面
- Threshold 是否造成误杀
- 将“什么是精排？”的 0.061 Threshold 误杀案例加入测试集

当前阶段只做轻量 Evaluation，不追求复杂 Benchmark。

### 3. Docker 化与项目毕业

目标：让项目可以通过标准化方式启动。

重点：
- FastAPI Dockerfile
- Redis
- Docker Compose
- `.env` 配置
- `data/` Volume 持久化
- 验证容器重启后：
  - Redis 会话仍存在
  - FAISS Knowledge Base 仍存在
  - PDF / TXT 原始资料仍存在
  - Chat / RAG / Citation 正常工作

完成这一步后，`01-python-ai-demo` 正式结束第一阶段学习。

## 01 项目毕业标准

满足以下条件即可停止继续堆功能：

- 能独立解释完整 RAG Ingestion / Retrieval Pipeline
- 能上传 TXT / PDF 并完成知识入库
- 能理解 Chunk / Embedding / Vector Search / Reranker 各自职责
- 能完成 RAG 问答与来源追踪
- 能通过 Debug 定位 Retrieval Pipeline 的问题
- 会话和 Citation 可以持久化
- FAISS Index 与 Metadata 可以持久化和恢复
- 具备最基础的 Document 生命周期管理
- 有一套小型 Retrieval Evaluation 数据集
- 项目可以通过 Docker Compose 启动

## 第一阶段之后：02-python-ai-agent

`01-python-ai-demo` 收尾后，不继续把它扩成大型 RAG 产品，直接开始第二个项目：

```text
02-python-ai-agent
```

核心学习问题从：

```text
LLM 如何获得外部知识？
```

切换为：

```text
LLM 如何使用外部能力？
```

下一阶段重点：
- Structured Output
- Function / Tool Calling
- Tool Schema
- Agent Loop
- Tool Result
- 状态管理
- Tool Error / Retry
- RAG Search 作为一个 Tool
- HTTP API / Database / Redis 等外部能力作为 Tool
- MCP 基础

## 中长期路线

```text
Phase 1  AI Application / RAG
         01-python-ai-demo
         ← 当前收尾

Phase 2  Agent
         Tool Calling
         Structured Output
         Agent Loop
         MCP

Phase 3  AI Application Engineering
         Evaluation
         Tracing
         Observability
         Retry / Timeout / Fallback
         Token / Cost

Phase 4  Vector DB / Data Layer
         pgvector
         Milvus
         Metadata Filter
         Multi Knowledge Base

Phase 5  AI Platform
         Model Gateway
         Model Router
         API Key / Rate Limit
         Prompt / Model Config
         Knowledge Service
         Agent Service

Phase 6  AI Infra
         vLLM / SGLang
         GPU / CUDA 基础
         KV Cache
         Batch / Prefill / Decode
         Kubernetes GPU
         HAMI
         Model Serving
```

学习策略：优先掌握“完整系统主干”，对于 Chunk 边界、Threshold 参数、ANN 参数、模型细节等先保留技术债；当后续真实项目遇到质量、性能或规模问题时，再专项深入。
