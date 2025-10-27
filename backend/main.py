"""
Quantum Battleship Game - Main FastAPI Application
"""
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from contextlib import asynccontextmanager

from api.game_routes import router as game_router
from api.quantum_routes import router as quantum_router
from quantum_radar.vqe_circuit import generate_vqe_circuit_image
from utils.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    # Startup
    print("🚀 Starting Quantum Battleship Game Server...")
    print("🔬 Initializing Quantum Radar System...")
    yield
    # Shutdown
    print("🛑 Shutting down Quantum Battleship Game Server...")


app = FastAPI(
    title="Quantum Battleship Game",
    description="A battleship game enhanced with quantum radar for ship part prediction",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(game_router, prefix="/api/game", tags=["game"])
app.include_router(quantum_router, prefix="/api/quantum", tags=["quantum"])

# Static files (serve generated circuit/histogram images)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to Quantum Battleship Game!",
        "version": "1.0.0",
        "features": [
            "Classic Battleship gameplay",
            "Quantum radar for ship part prediction",
            "Real-time quantum state visualization"
        ]
    }


@app.get("/api/circuit")
async def get_vqe_circuit():
    """Generate VQE circuit diagram and return it as base64 data URL."""
    try:
        img_base64 = generate_vqe_circuit_image(num_qubits=6)
        return JSONResponse(content={"image": f"data:image/png;base64,{img_base64}"})
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "quantum-battleship"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
