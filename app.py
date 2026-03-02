from fastapi import FastAPI
from pydantic import BaseModel
from Travel import ask
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5174"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Question(BaseModel):
    question: str


@app.post("/ask")
def ask_question(data: Question):
    answer = ask(data.question)
    return {"answer": answer}
