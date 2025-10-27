"""
Quantum Battleship Game - Demo Script
Demonstrates the quantum radar system with adjacent cell probabilities
"""
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from game_logic.battleship_game import BattleshipGame, GameState
from quantum_radar.quantum_radar import QuantumRadar, Direction


def demo_quantum_radar():
    """Demonstrate quantum radar with adjacent cell probabilities"""
    print("=== Quantum Battleship Game Demo ===\n")
    
    # Create game and radar instances
    game = BattleshipGame()
    radar = QuantumRadar()
    
    # Start the game (ships placed randomly)
    print("Starting game with randomly placed ships...")
    game.start_game()
    print(f"Game state: {game.game_state.value}")
    print(f"Total ships: {len(game.ship_sizes)}")
    print()
    
    # Simulate some shots
    shots_to_try = [(3, 3), (4, 4), (5, 5), (2, 2), (7, 7)]
    
    for i, shot_pos in enumerate(shots_to_try):
        print(f"--- Shot {i+1}: {shot_pos} ---")
        
        # Make the shot
        result = game.make_shot(shot_pos)
        print(f"Result: {result['message']}")
        
        if result["hit"]:
            print("HIT! Activating quantum radar...")
            
            # Get quantum prediction for adjacent cells
            prediction = radar.predict_adjacent_cells(
                result["position"],
                game.get_board_state(hide_ships=True)
            )
            
            print(f"Quantum confidence: {prediction['quantum_confidence']:.2%}")
            print(f"Recommendation: {prediction['recommendation']['message']}")
            print()
            
            # Show probabilities for each adjacent cell
            print("Adjacent cell probabilities:")
            for direction, cell_info in prediction['adjacent_cells'].items():
                if cell_info['is_valid']:
                    prob_percent = cell_info['probability'] * 100
                    print(f"  {direction.upper()}: {prob_percent:.1f}% at {cell_info['position']}")
                else:
                    print(f"  {direction.upper()}: Invalid position")
            print()
            
            # Show visual representation
            print("Visual representation:")
            print("  [UP]")
            print("[LEFT] [HIT] [RIGHT]")
            print("  [DOWN]")
            print()
            
        else:
            print("Miss. No quantum prediction available.")
            print()
        
        # Check if game is over
        if result.get("game_over"):
            print("Game Over! All ships sunk!")
            break
    
    # Final game statistics
    status = game.get_game_status()
    print("=== Final Statistics ===")
    print(f"Ships sunk: {status['ships_sunk']}/{status['total_ships']}")
    print(f"Total shots: {status['total_shots']}")
    print(f"Hit count: {status['hit_count']}")
    print(f"Accuracy: {status['accuracy']:.1%}")


if __name__ == "__main__":
    try:
        demo_quantum_radar()
    except Exception as e:
        print(f"Demo failed: {str(e)}")
        sys.exit(1)
