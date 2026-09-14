# Python AI Demo

用于学习 Python、FastAPI 和模型调用的聊天项目。通过 OpenAI SDK 调用 AI Gateway 的 `deepseek-v4-flash`，使用 Redis 保存会话消息和摘要。

## 当前功能

- 浏览器聊天页面：流式显示回答，支持新建会话。
- 多轮对话：通过 `conversation_id` 区分会话，浏览器使用 localStorage 保存当前会话 ID，刷新后加载历史。
- 普通聊天和流式聊天接口。
- 上下文管理：保留最近两轮完整问答和当前问题，更早的消息逐步合并为摘要。
- Redis 保留完整聊天记录、摘要和已摘要消息数量；摘要压缩的是发送给模型的上下文，不会删除原始历史。

## 项目结构

```text
01-python-ai-demo/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI 入口和路由
│   ├── models/
│   │   ├── __init__.py
│   │   └── request.py             # ChatRequest 请求模型
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ai.py                  # 普通 / 流式模型调用
│   │   ├── memory.py              # Redis 会话历史和摘要存取
│   │   ├── context_service.py     # 组合系统提示、摘要和近期消息
│   │   ├── summary_service.py     # 调用模型压缩较早的历史
│   │   ├── document_service.py    # PDF / Word → 文本（待实现）
│   │   ├── chunk_service.py       # 文本 → Chunk（待实现）
│   │   ├── embedding_service.py   # Chunk / 问题 → Vector（待实现）
│   │   ├── vector_store.py        # 保存 / 检索 Vector（待实现）
│   │   └── rag_service.py         # 问题 → 检索 → Prompt（待实现）
│   └── static/
│       └── chat.html              # 聊天页面
├── tests/
│   └── test_redis.py              # Redis 连接和读写检查脚本
├── .env                          # 本地配置，不提交 Git
├── .gitignore
├── requirements.txt
└── README.md
```

## 安装与配置

在项目根目录使用 Windows PowerShell 执行：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

已有虚拟环境时跳过创建步骤。准备一个可访问的 Redis 服务，在根目录 `.env` 中填写：

```dotenv
DEEPSEEK_API_KEY=替换为你的模型调用密钥
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
# Redis 启用密码时填写，否则省略这一行
# REDIS_PASSWORD=替换为你的Redis密码
```

当前模型网关地址在 `ai.py` 和 `summary_service.py` 中配置为 `http://ai-token.anlanyun.com/v1`；需要可访问该网关并拥有有效密钥。`.env`、`.venv` 和 Python 缓存已被 Git 忽略。

## 启动与使用

必须在项目根目录执行，确保页面相对路径可以正确解析：

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

- 聊天页面：http://127.0.0.1:8000/
- 接口调试文档：http://127.0.0.1:8000/docs

聊天和历史记录接口需要 Redis；模型回答和历史摘要还需要模型网关，摘要也会产生模型调用。

## HTTP 接口

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| GET | `/` | 返回聊天 HTML 页面 |
| POST | `/chat` | 返回完整回答 JSON |
| POST | `/chat/stream` | 以 `text/plain` 流式返回回答文本 |
| GET | `/conversations/{conversation_id}/messages` | 获取会话完整历史 |

两个聊天接口都要求以下 JSON 请求体：

```json
{
  "conversation_id": "demo-001",
  "question": "请解释 Python 的列表是什么"
}
```

`POST /chat` 返回示例：

```json
{
  "conversation_id": "demo-001",
  "answer": "模型生成的回答"
}
```

历史接口返回 `conversation_id` 和 `messages`，每条消息包含 `role`、`content`。使用相同会话 ID 可以继续对话，使用新的 ID 可以开始新会话。

## RAG 模块规划

新增的五个服务文件目前仅包含模块说明、函数签名和显式的 `NotImplementedError`，尚未实现，也未接入聊天路由。当前项目还不支持上传文档或知识库问答。

计划的数据流程：

```text
文档入库：PDF / Word → document_service → 文本
         → chunk_service → 文本块
         → embedding_service → 向量
         → vector_store 保存文本块和向量

问题检索：问题 → embedding_service → 问题向量
         → vector_store 检索相关文本块
         → rag_service 组合问题与资料，构造 Prompt
         → 后续接入 ai.py 生成回答
```

文档向量与问题向量需要使用同一个 embedding 模型。文档解析库、embedding 模型和向量存储方案留待后续实现时选择，目前未添加这些依赖。

## Redis 检查

配置 Redis 后可手动运行：

```powershell
.\.venv\Scripts\python.exe tests/test_redis.py
```

此脚本会连接真实 Redis，执行 ping，并写入和读取 `test:key`；它不是隔离的单元测试。
