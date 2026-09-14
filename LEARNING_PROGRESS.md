# 01-python-ai-demo 学习记录

## 项目目标

从 Java 后端开发过渡到 Python AI 应用开发，
独立完成一个基础 AI Chat 服务，并逐步实现完整 RAG 能力。

## 已完成

### Python / 工程基础
- Python 3.12
- VS Code
- venv
- pip
- .env
- Git / GitHub

### FastAPI
- POST /chat
- Pydantic 请求模型
- Swagger
- VS Code Debug

### LLM
- OpenAI SDK
- 公司 DeepSeek 网关
- System Prompt
- Streaming

### 会话管理
- conversation_id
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

### RAG：Chunk
- Chunk 基础流程
- chunk_size / overlap
- 段落优先切分
- tiktoken / cl100k_base 基本原理
- 理解 Chunk 负责切文本，Embedding 负责向量化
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
- 已完成：长文档 → Chunk → Embedding → Query Vector → 相似度 → TopK 的最小检索流程

### RAG：内存版 Vector Store
- 使用 Python List 保存 Chunk + Vector
- `add_vectors()` 保存文本与向量
- `search_vectors()` 遍历所有向量并通过 `np.dot()` 检索 TopK
- 理解该方案属于 Brute Force / Exact Search
- 理解数据量大时遍历全部向量会带来性能问题

### RAG：FAISS 精确检索
- 安装并使用 `faiss-cpu`
- 使用 `IndexFlatIP`
- `index.add()` 添加向量
- `index.search()` 返回 scores + indices
- 理解 `IP = Inner Product`
- 因 Embedding 已归一化，`IndexFlatIP` 的分数与当前 `np.dot()` Cosine Similarity 结果一致
- 已验证同一批数据下，手写 `np.dot()` 与 FAISS `IndexFlatIP` 的 TopK 和分数一致

### RAG：FAISS HNSW / ANN
- 理解 Exact Search 与 ANN（Approximate Nearest Neighbor）的区别
- 理解 HNSW 通过图结构缩小搜索范围，不再逐个遍历全部向量
- 已使用 `IndexHNSWFlat`
- 理解关键参数：
  - `M`：节点邻居连接数量
  - `efConstruction`：建索引阶段搜索范围/索引质量
  - `efSearch`：查询阶段候选搜索范围
- 理解 Recall@K：ANN 找回真实 TopK 的比例
- 理解 ANN 的核心是“查询速度 vs 召回率”的权衡
- 已完成 1 万 / 5 万个 512 维随机向量的 Flat 与 HNSW 性能实验
- 观察到：
  - HNSW 建索引明显更慢
  - HNSW 查询明显更快
  - `efSearch` 增大后 Recall 提升，但查询速度优势下降
  - 1 万向量、`efSearch=256` 时实验结果约为 Recall@10 = 86.8%，查询约快 2.46 倍
- 理解小规模数据下 Flat 可能已经足够，中大规模数据再考虑 ANN / HNSW

## 当前理解

- LLM 本身没有真正的聊天记忆
- 会话历史由应用层管理
- Redis 保存完整历史
- 发给 LLM 的上下文不一定等于完整历史
- RAG 负责“找资料”，LLM 负责“理解和回答”
- RAG 检索主链路：

```text
Document
→ Chunk
→ Embedding
→ Vector Store / Index

Question
→ Embedding
→ Query Vector
→ Similarity Search
→ TopK Chunks
→ TopK + Question
→ LLM
→ Answer
```

- Chunk 与 Query 必须使用同一个 Embedding 模型
- Embedding 是文本到向量的映射，不是文本生成
- 向量数据库 / FAISS 没有改变 RAG 原理，只是优化向量保存和检索方式
- `IndexFlatIP` 是精确搜索；HNSW 属于 ANN 近似搜索
- 更高 Recall 通常需要更大的搜索范围，因此会付出更多查询时间

## 暂未深入

- 中文 Chunk 边界优化
- 更适合中文 / Markdown 的语义切分
- Embedding 模型 tokenizer 的精确匹配
- token 阈值触发 Running Summary
- HNSW / IVF 底层算法细节
- FAISS 索引持久化
- 文档元数据管理（source / page / chunk_id 等）
- 真正的独立向量数据库（Milvus / pgvector / Chroma 等）

## 当前阶段

RAG：检索链路基础已经完成。

当前已完成：

```text
Chunk
→ Embedding
→ Cosine Similarity
→ TopK
→ 内存 Vector Store
→ FAISS IndexFlatIP
→ HNSW / ANN
→ Recall / 性能实验
```

## 下一步

开始实现 `rag_service.py`，把当前已经完成的检索能力接回真实 AI Chat：

```text
用户问题
→ Embedding
→ FAISS TopK
→ 组合检索到的 Chunk 为 Context
→ Context + Question
→ DeepSeek
→ 基于知识库资料生成回答
```

后续再逐步补充：

- 文档上传 / document_service
- 文档解析
- 向量索引持久化
- Chunk metadata
- RAG API / 前端文件上传
- Docker 化与部署
