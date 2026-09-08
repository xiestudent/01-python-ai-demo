from fastapi import FastAPI

from ai_service import ask_deepseek

app = FastAPI()


@app.get("/")
def index():
    return {"message": "AI Service running"}


@app.post("/chat")
def chat(question: str):

    answer = ask_deepseek(question)

    return {"question": question, "answer": answer}
