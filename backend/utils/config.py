"""
Configuration settings for Quantum Battleship Game
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings"""
    
    # Server settings
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    
    # Game settings
    board_size: int = 10
    ship_sizes: List[int] = [5, 4, 3, 3, 2]  # Carrier, Battleship, Cruiser, Submarine, Destroyer
    max_ships: int = 5
    
    # Quantum settings
    quantum_backend: str = "qasm_simulator"
    quantum_shots: int = 1024
    quantum_entanglement_strength: float = 0.8
    
    # Redis settings
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    
    class Config:
        env_file = ".env"


settings = Settings()
