"""main.py — FastAPI entrypoint for LLM SQL Debugger."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import DebugRequest, DebugResponse
from debugger import debug_query
from diff_utils import generate_diff

app = FastAPI(title="LLM SQL Debugger", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/debug", response_model=DebugResponse)
async def debug(req: DebugRequest):
    try:
        result = debug_query(req)
        result.diff = generate_diff(result.original_query, result.fixed_query)
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
