from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
from typing import List, Optional, Literal
import time
import json

app = FastAPI()

# -------------------- /v1/models --------------------
@app.get("/v1/models")
async def list_models():
    return {
        "object": "list",
        "data": [
            {"id": "gpt-4", "object": "model", "created": 1687888000, "owned_by": "openai"},
            {"id": "gpt-3.5-turbo", "object": "model", "created": 1672531200, "owned_by": "openai"},
        ]
    }

# -------------------- Chat Message Schema --------------------
class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str

class ChatRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    temperature: Optional[float] = 1.0
    top_p: Optional[float] = 1.0
    n: Optional[int] = 1
    stream: Optional[bool] = False
    stop: Optional[List[str]] = None
    max_tokens: Optional[int] = 100
    presence_penalty: Optional[float] = 0.0
    frequency_penalty: Optional[float] = 0.0
    logit_bias: Optional[dict] = None
    user: Optional[str] = None

# -------------------- /v1/chat/completions --------------------
@app.post("/v1/chat/completions")
async def chat_completions(request: Request, body: ChatRequest):
    fake_response = "Hello! This is a simulated response from the assistant."

    if body.stream:
        # Streaming version
        async def fake_stream():
            for token in fake_response.split():
                chunk = {
                    "id": "chatcmpl-streamed",
                    "object": "chat.completion.chunk",
                    "choices": [{
                        "delta": {"content": token + " "},
                        "index": 0,
                        "finish_reason": None
                    }]
                }
                yield f"data: {json.dumps(chunk)}\n\n"
                time.sleep(0.1)
            yield "data: [DONE]\n\n"

        return StreamingResponse(fake_stream(), media_type="text/event-stream")

    # Non-stream version
    return JSONResponse({
        "id": "chatcmpl-nonstream",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": body.model,
        "choices": [{
            "index": 0,
            "message": {
                "role": "assistant",
                "content": fake_response
            },
            "finish_reason": "stop"
        }],
        "usage": {
            "prompt_tokens": 10,
            "completion_tokens": 10,
            "total_tokens": 20
        }
    })
