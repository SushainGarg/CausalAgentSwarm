import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import router as api_router
from app.core.config import settings

# Initialize the FastAPI core engine
app = FastAPI(
    title="Macro-Intel Agent Swarm Engine",
    description="Decoupled Multi-Agent LangGraph parallel processing engine for historical aviation anomaly diagnostics.",
    version="1.0.0"
)

# =====================================================================
# CORS SETUP: Permits your decoupled frontend client to talk to this API
# =====================================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with your exact frontend URL domain (Vercel/Netlify)
    allow_credentials=True,
    allow_methods=["*"],  # Allows standard GET, POST, OPTIONS requests
    allow_headers=["*"],
)

# Register our streaming endpoint routes
app.include_router(api_router, prefix="/api")

@app.get("/health")
def system_health_check():
    """Simple baseline route to verify the web server layer is alive."""
    return {"status": "online", "engine": "LangGraph Swarm Core v1.0"}

# Convenience runner block for debugging directly via standard Python files
if __name__ == "__main__":
    uvicorn.run(
        "main:app", 
        host=settings.HOST, 
        port=settings.PORT, 
        reload=True # Automatically restarts the server whenever code changes
    )