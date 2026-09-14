# 01-python-ai-demo 学习记录

## 项目目标

从 Java 后端开发过渡到 Python AI 应用开发，
独立完成一个基础 AI Chat 服务。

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

### RAG
- Chunk 基础
- chunk_size
- overlap
- 段落优先
- tiktoken / cl100k_base

## 当前理解

- LLM 本身没有真正的聊天记忆
- 会话历史由应用层管理
- Redis 保存完整历史
- 发给 LLM 的上下文不一定等于完整历史
- RAG 负责“找资料”
- LLM 负责“理解和回答”

## 暂未深入

- 中文 Chunk 边界优化
- 精确 tokenizer
- token 阈值摘要

## 当前阶段

RAG

## 下一步

Embedding
→ cosine similarity
→ vector store
→ TopK
→ 接入 FastAPI Chat