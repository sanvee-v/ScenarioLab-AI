"""
ScenarioLab AI - FastAPI Backend Server
Provides REST API endpoints for scenario generation, real-time roleplay chat,
and performance evaluation powered by Google Gemini.
"""

import os
import sys
from pathlib import Path
from typing import List, Dict, Optional, Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import uvicorn
from dotenv import load_dotenv

# Ensure backend directory is in path
CURRENT_DIR = Path(__file__).resolve().parent
ROOT_DIR = CURRENT_DIR.parent
FRONTEND_DIR = ROOT_DIR / "frontend"

load_dotenv(ROOT_DIR / ".env")

# Import Gemini service
from gemini_service import (
    generate_scenario,
    chat_simulation,
    evaluate_simulation,
    is_configured,
    GEMINI_MODELS
)

app = FastAPI(
    title="ScenarioLab AI API",
    description="Generative AI-Powered Real-World Simulation Platform",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# PYDANTIC SCHEMAS
# ==========================================

class GenerateScenarioRequest(BaseModel):
    category: str = Field(..., description="Simulation category (e.g. Job Interview, Customer Handling)")
    difficulty: str = Field("Intermediate", description="Beginner, Intermediate, Advanced")
    personality: str = Field("Professional", description="Friendly, Professional, Strict, Challenging")
    custom_prompt: Optional[str] = Field("", description="Optional custom scenario text")


class ChatMessage(BaseModel):
    role: str = Field(..., description="'user' or 'assistant'")
    content: str = Field(..., description="Message text")


class ChatRequest(BaseModel):
    scenario_id: Optional[str] = None
    category: str
    character_name: str
    character_role: str
    character_personality: str
    user_objective: str
    situation: str
    messages: List[ChatMessage] = []
    user_message: str


class EvaluateRequest(BaseModel):
    category: str
    scenario_title: str
    user_objective: str
    situation: str
    character_name: str
    character_role: str
    messages: List[ChatMessage]


# ==========================================
# API ROUTES
# ==========================================

@app.get("/api/health")
async def health_check():
    """Health check endpoint showing API status and Gemini configuration."""
    configured = is_configured()
    return {
        "status": "online",
        "service": "ScenarioLab AI",
        "gemini_configured": configured,
        "mode": "Live Gemini API" if configured else "Demo Simulation Mode",
        "model": GEMINI_MODELS[0] if configured else "simulated-engine"
    }


@app.post("/api/generate-scenario")
async def api_generate_scenario(req: GenerateScenarioRequest):
    """Generate a unique scenario based on category, difficulty, and personality."""
    if not req.category.strip():
        raise HTTPException(status_code=400, detail="Category is required.")

    try:
        scenario = generate_scenario(
            category=req.category,
            difficulty=req.difficulty,
            personality=req.personality,
            custom_prompt=req.custom_prompt or ""
        )
        return scenario
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate scenario: {str(e)}")


@app.post("/api/chat")
async def api_chat(req: ChatRequest):
    """Handle interactive roleplay chat turn."""
    if not req.user_message.strip():
        raise HTTPException(status_code=400, detail="User message cannot be empty.")

    try:
        dict_messages = [{"role": m.role, "content": m.content} for m in req.messages]
        result = chat_simulation(
            category=req.category,
            character_name=req.character_name,
            character_role=req.character_role,
            character_personality=req.character_personality,
            user_objective=req.user_objective,
            situation=req.situation,
            messages=dict_messages,
            user_message=req.user_message.strip()
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")


@app.post("/api/evaluate")
async def api_evaluate(req: EvaluateRequest):
    """Evaluate simulation performance when user ends the session."""
    if not req.messages:
        raise HTTPException(status_code=400, detail="No conversation messages to evaluate.")

    try:
        dict_messages = [{"role": m.role, "content": m.content} for m in req.messages]
        evaluation = evaluate_simulation(
            category=req.category,
            scenario_title=req.scenario_title,
            user_objective=req.user_objective,
            situation=req.situation,
            character_name=req.character_name,
            character_role=req.character_role,
            messages=dict_messages
        )
        return evaluation
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Evaluation error: {str(e)}")


# ==========================================
# STATIC FRONTEND SERVING
# ==========================================

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

    @app.get("/")
    async def serve_index():
        return FileResponse(FRONTEND_DIR / "index.html")

    @app.get("/{full_path:path}")
    async def serve_frontend_files(full_path: str):
        file_path = FRONTEND_DIR / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(file_path)
        # Fallback to index.html for SPA-style routing
        return FileResponse(FRONTEND_DIR / "index.html")


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "127.0.0.1")
    print(f"\n==================================================")
    print(f" ScenarioLab AI - Real-World Simulation Platform")
    print(f" Server running at: http://{host}:{port}")
    print(f" Gemini Status: {'Connected' if is_configured() else 'Demo Mode (No API key found)'}")
    print(f"==================================================\n")
    uvicorn.run("main:app", host=host, port=port, reload=True)
