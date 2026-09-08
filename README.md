# Python AI Demo

使用 FastAPI 提供聊天接口，通过 OpenAI SDK 调用公司 AI Gateway 的 DeepSeek 模型。

## 项目结构

```text
01-python-ai-demo/
├── app/
│   ├── main.py              # FastAPI 入口
│   ├── services/
│   │   └── ai.py            # AI 调用
│   └── models/
│       └── request.py       # 请求数据模型
├── .env                    # 本地密钥，不提交 Git
├── .gitignore
├── requirements.txt
└── README.md
```

各 Python 包目录还包含 `__init__.py`。

## 安装与配置

在项目根目录执行（Windows PowerShell）：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

已有 `.venv` 时跳过创建步骤。在根目录 `.env` 中配置密钥：

```dotenv
DEEPSEEK_API_KEY=替换为你的密钥
```

## 启动

在项目根目录执行：

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

访问 http://127.0.0.1:8000/docs，在 `POST /chat` 中点击 **Try it out**，填写请求后点击 **Execute**。

请求示例：

```json
{"question": "请解释 Python 的列表是什么"}
```

返回格式：

```json
{"answer": "模型生成的回答"}
```

`GET /` 用于检查服务是否运行。聊天请求需要有效密钥和网络连接，会调用真实模型。

原来的命令行聊天入口已替换为 FastAPI 服务入口。`.venv`、`.env` 和 Python 缓存由 `.gitignore` 排除。

参考：[FastAPI 请求体文档](https://fastapi.tiangolo.com/tutorial/body/)。
