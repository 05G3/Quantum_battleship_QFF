"""
Battleship Game Logic
Handles ship placement, hit detection, and game state management
"""
import random
from typing import List, Tuple, Dict, Optional
from enum import Enum
from dataclasses import dataclass


class CellState(Enum):
    """Cell state enumeration"""
    EMPTY = 0
    SHIP = 1
    HIT = 2
    MISS = 3


class GameState(Enum):
    """Game state enumeration"""
    SETUP = "setup"
    PLAYING = "playing"
    FINISHED = "finished"


@dataclass
class Ship:
    """Ship data structure"""
    id: int
    size: int
    positions: List[Tuple[int, int]]
    hits: int = 0
    
    @property
    def is_sunk(self) -> bool:
        """Check if ship is sunk"""
        return self.hits >= self.size


@dataclass
class GameBoard:
    """Game board data structure"""
    size: int
    cells: List[List[int]]
    ships: List[Ship]
    
    def __init__(self, size: int = 10):
        self.size = size
        self.cells = [[CellState.EMPTY.value for _ in range(size)] for _ in range(size)]
        self.ships = []


class BattleshipGame:
    """
    Single-Player Battleship Game Logic
    
    Handles ship placement, hit detection, and game state management for single-player mode
    """
    
    def __init__(self, board_size: int = 10, ship_sizes: List[int] = None):
        """
        Initialize the single-player battleship game
        
        Args:
            board_size: Size of the game board (default: 10x10)
            ship_sizes: List of ship sizes to place (default: [5, 4, 3, 3, 2])
        """
        self.board_size = board_size
        self.ship_sizes = ship_sizes or [5, 4, 3, 3, 2]
        self.target_board = GameBoard(board_size)  # Board with ships to hit
        self.game_state = GameState.SETUP
        self.last_hit_position: Optional[Tuple[int, int]] = None
        self.hit_count = 0
        self.total_shots = 0
        
    def place_ship(self, board: GameBoard, ship_id: int, size: int, 
                   start_pos: Tuple[int, int], direction: str) -> bool:
        """
        Place a ship on the board
        
        Args:
            board: Game board to place ship on
            ship_id: Unique ship identifier
            size: Size of the ship
            start_pos: Starting position (row, col)
            direction: Direction to place ship ("up", "down", "left", "right")
            
        Returns:
            bool: True if ship was placed successfully
        """
        row, col = start_pos
        positions = []
        
        # Calculate ship positions based on direction
        for i in range(size):
            if direction == "up":
                new_pos = (row - i, col)
            elif direction == "down":
                new_pos = (row + i, col)
            elif direction == "left":
                new_pos = (row, col - i)
            elif direction == "right":
                new_pos = (row, col + i)
            else:
                return False
            
            # Check if position is valid and empty
            if not self._is_valid_position(new_pos[0], new_pos[1]) or \
               board.cells[new_pos[0]][new_pos[1]] != CellState.EMPTY.value:
                return False
            
            positions.append(new_pos)
        
        # Place the ship
        ship = Ship(id=ship_id, size=size, positions=positions)
        board.ships.append(ship)
        
        # Update board cells
        for pos in positions:
            board.cells[pos[0]][pos[1]] = CellState.SHIP.value
        
        return True
    
    def place_ships_randomly(self, board: GameBoard) -> bool:
        """
        Place all ships randomly on the board
        
        Args:
            board: Game board to place ships on
            
        Returns:
            bool: True if all ships were placed successfully
        """
        for i, size in enumerate(self.ship_sizes):
            attempts = 0
            max_attempts = 100
            
            while attempts < max_attempts:
                # Random position and direction
                row = random.randint(0, self.board_size - 1)
                col = random.randint(0, self.board_size - 1)
                direction = random.choice(["up", "down", "left", "right"])
                
                if self.place_ship(board, i, size, (row, col), direction):
                    break
                
                attempts += 1
            
            if attempts >= max_attempts:
                return False
        
        return True
    
    def make_shot(self, position: Tuple[int, int]) -> Dict:
        """
        Make a shot at the specified position (single-player mode)
        
        Args:
            position: Position to shoot at (row, col)
            
        Returns:
            Dict containing shot result information
        """
        row, col = position
        self.total_shots += 1
        
        # Validate position
        if not self._is_valid_position(row, col):
            return {
                "success": False,
                "message": "Invalid position",
                "hit": False,
                "sunk_ship": None
            }
        
        # Check if position was already shot
        if self.target_board.cells[row][col] in [CellState.HIT.value, CellState.MISS.value]:
            return {
                "success": False,
                "message": "Position already shot",
                "hit": False,
                "sunk_ship": None
            }
        
        # Check if it's a hit
        if self.target_board.cells[row][col] == CellState.SHIP.value:
            # Hit!
            self.target_board.cells[row][col] = CellState.HIT.value
            self.hit_count += 1
            
            # Find and update the ship
            sunk_ship = None
            for ship in self.target_board.ships:
                if (row, col) in ship.positions:
                    ship.hits += 1
                    if ship.is_sunk:
                        sunk_ship = ship
                    break
            
            # Store hit position for quantum radar
            self.last_hit_position = position
            
            return {
                "success": True,
                "message": "Hit!",
                "hit": True,
                "position": position,
                "sunk_ship": sunk_ship,
                "game_over": self._check_game_over(),
                "hit_count": self.hit_count,
                "total_shots": self.total_shots
            }
        else:
            # Miss
            self.target_board.cells[row][col] = CellState.MISS.value
            return {
                "success": True,
                "message": "Miss!",
                "hit": False,
                "position": position,
                "sunk_ship": None,
                "game_over": False,
                "hit_count": self.hit_count,
                "total_shots": self.total_shots
            }
    
    def get_board_state(self, hide_ships: bool = True) -> List[List[int]]:
        """
        Get current board state (single-player mode)
        
        Args:
            hide_ships: If True, hide ship positions (for player's view)
            
        Returns:
            List[List[int]]: Board state matrix
        """
        state = []
        for row in self.target_board.cells:
            state_row = []
            for cell in row:
                if hide_ships and cell == CellState.SHIP.value:
                    state_row.append(CellState.EMPTY.value)
                else:
                    state_row.append(cell)
            state.append(state_row)
        return state
    
    def get_ship_positions(self) -> List[Dict]:
        """
        Get information about all ships on the board
        
        Returns:
            List[Dict]: Ship information
        """
        ships_info = []
        for ship in self.target_board.ships:
            ships_info.append({
                "id": ship.id,
                "size": ship.size,
                "positions": ship.positions,
                "hits": ship.hits,
                "is_sunk": ship.is_sunk
            })
        return ships_info
    
    def _is_valid_position(self, row: int, col: int) -> bool:
        """Check if position is within board bounds"""
        return 0 <= row < self.board_size and 0 <= col < self.board_size
    
    def _check_game_over(self) -> bool:
        """Check if all ships are sunk (game over)"""
        return all(ship.is_sunk for ship in self.target_board.ships)
    
    def start_game(self) -> bool:
        """
        Start the game by placing ships randomly
        
        Returns:
            bool: True if game started successfully
        """
        if self.game_state != GameState.SETUP:
            return False
        
        # Place ships randomly on target board
        if not self.place_ships_randomly(self.target_board):
            return False
        
        self.game_state = GameState.PLAYING
        return True
    
    def get_game_status(self) -> Dict:
        """
        Get current game status
        
        Returns:
            Dict: Game status information
        """
        ships_sunk = sum(1 for ship in self.target_board.ships if ship.is_sunk)
        
        return {
            "game_state": self.game_state.value,
            "ships_sunk": ships_sunk,
            "total_ships": len(self.ship_sizes),
            "hit_count": self.hit_count,
            "total_shots": self.total_shots,
            "last_hit_position": self.last_hit_position,
            "accuracy": self.hit_count / self.total_shots if self.total_shots > 0 else 0
        }
    
