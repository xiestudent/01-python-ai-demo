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
```

- Chunk 与 Query 必须使用同一个 Embedding 模型
- Embedding 用于语义向量化，不负责切文本或回答问题
- `IndexFlatIP` 是精确搜索；HNSW 是 ANN 图搜索
- FAISS 负责候选召回，Reranker 负责候选精排
- similarity 更适合做 Recall 排序，不适合作为绝对“相关 / 不相关”判断
- Reranker 更适合做 Precision，但仍需结合阈值与测试集校准
- Metadata 是知识库管理和来源追踪的基础
- LLM 外部的检索、记忆、策略、Metadata、过滤与控制逻辑，是 AI 应用架构的重要组成部分

## 当前阶段

RAG 核心检索、精排、回答策略和最小入库 Pipeline 已经完成。

当前已完成：

```text
Chunk
→ Embedding
→ Vector Store
→ FAISS IndexFlatIP
→ HNSW / ANN 实验
→ RAG Service
→ Streaming Web Chat
→ Similarity Threshold 实验
→ Reranker
→ Rerank Threshold
→ Hybrid / Strict RAG
→ Metadata
→ index_text() 文本入库 Pipeline
→ FAISS 边界问题 Debug
```

## 下一步

开始进入 **真实文件上传与文档解析**：

```text
POST /knowledge/upload
→ FastAPI UploadFile
→ document_service
→ TXT / PDF / Word → Text
→ index_text()
→ Chunk
→ Metadata
→ Embedding
→ FAISS
→ RAG Query
```

下一阶段学习目标：
- 理解 `UploadFile` / `multipart/form-data`
- 设计知识上传 API
- 完成 TXT 文档上传与解析
- 扩展 `document_service.py`
- 再逐步支持 PDF / Word
- 将 `source / filename / content_type` 等信息写入 Metadata
- 验证“上传一份真实文档 → 提问 → RAG 回答 → 返回来源”的完整流程

## 后续路线

- PDF / Word 文档解析
- RAG API / 前端文件上传
- Source Citation / 前端来源展示
- FAISS 索引持久化
- 文档删除 / 更新 / 重建索引
- Retrieval Evaluation / 测试集
- Metadata Filter
- 真正的独立向量数据库（Milvus / pgvector / Chroma 等）
- 中文 Chunk 边界优化
- 更适合中文 / Markdown 的语义切分
- Embedding 模型 tokenizer 精确匹配
- token 阈值触发 Running Summary
- HNSW / IVF 底层算法细节
- Docker 化与部署
