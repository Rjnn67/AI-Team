
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from manager import ask_manager_with_meta


app = FastAPI(title="AI Team API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    messages: list[dict]
    department: str = "both"


class ChatResponse(BaseModel):
    answer: str
    department: str


@app.get("/")
def home():
    return {"status": "AI Team API is running"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        answer, department = ask_manager_with_meta(request.messages)

        return ChatResponse(
            answer=answer,
            department=department,
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )
