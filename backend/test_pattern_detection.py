"""
Test script to demonstrate improved quantum radar pattern detection
"""
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from game_logic.battleship_game import BattleshipGame, GameState
from quantum_radar.quantum_radar import QuantumRadar, Direction


def test_pattern_detection():
    """Test the improved pattern detection"""
    print("=== Testing Improved Quantum Radar Pattern Detection ===\n")
    
    # Create game and radar instances
    game = BattleshipGame()
    radar = QuantumRadar()
    
    # Start the game
    game.start_game()
    
    # Create a test board with a horizontal ship pattern
    print("Creating test scenario: Horizontal ship at (3,3), (3,4), (3,5)")
    
    # Manually place hits to simulate a horizontal ship
    game.target_board.cells[3][3] = 2  # Hit
    game.target_board.cells[3][4] = 2  # Hit
    game.target_board.cells[3][5] = 2  # Hit
    
    # Test quantum prediction at the middle hit
    hit_position = (3, 4)
    board_state = game.get_board_state(hide_ships=True)
    
    print(f"Testing quantum prediction at hit position: {hit_position}")
    print("Board state around hit:")
    for r in range(2, 6):
        row_str = ""
        for c in range(2, 7):
            if r == 3 and c in [3, 4, 5]:
                row_str += "H "  # Hit
            else:
                row_str += ". "  # Empty
        print(f"  {row_str}")
    
    # Get quantum prediction
    prediction = radar.predict_adjacent_cells(hit_position, board_state)
    
    print(f"\nQuantum Radar Analysis:")
    print(f"Hit position: {prediction['hit_position']}")
    print(f"Quantum confidence: {prediction['quantum_confidence']:.2%}")
    print(f"Recommendation: {prediction['recommendation']['message']}")
    
    print(f"\nAdjacent cell probabilities:")
    for direction, cell_info in prediction['adjacent_cells'].items():
        if cell_info['is_valid']:
            prob_percent = cell_info['probability'] * 100
            print(f"  {direction.upper()}: {prob_percent:.1f}% at {cell_info['position']}")
        else:
            print(f"  {direction.upper()}: Invalid/Already shot")
    
    # Test vertical pattern
    print(f"\n" + "="*50)
    print("Testing vertical ship pattern...")
    
    # Create vertical ship pattern
    game.target_board.cells[2][6] = 2  # Hit
    game.target_board.cells[3][6] = 2  # Hit
    game.target_board.cells[4][6] = 2  # Hit
    
    hit_position = (3, 6)
    board_state = game.get_board_state(hide_ships=True)
    
    print(f"Testing quantum prediction at hit position: {hit_position}")
    print("Board state around hit:")
    for r in range(1, 6):
        row_str = ""
        for c in range(5, 8):
            if c == 6 and r in [2, 3, 4]:
                row_str += "H "  # Hit
            else:
                row_str += ". "  # Empty
        print(f"  {row_str}")
    
    # Get quantum prediction
    prediction = radar.predict_adjacent_cells(hit_position, board_state)
    
    print(f"\nQuantum Radar Analysis:")
    print(f"Hit position: {prediction['hit_position']}")
    print(f"Quantum confidence: {prediction['quantum_confidence']:.2%}")
    print(f"Recommendation: {prediction['recommendation']['message']}")
    
    print(f"\nAdjacent cell probabilities:")
    for direction, cell_info in prediction['adjacent_cells'].items():
        if cell_info['is_valid']:
            prob_percent = cell_info['probability'] * 100
            print(f"  {direction.upper()}: {prob_percent:.1f}% at {cell_info['position']}")
        else:
            print(f"  {direction.upper()}: Invalid/Already shot")
    
    print(f"\n" + "="*50)
    print("✅ Pattern detection test completed!")
    print("The quantum radar should now:")
    print("- Give high probabilities (80-90%) to continue horizontal lines")
    print("- Give high probabilities (80-90%) to continue vertical lines")
    print("- Give low probabilities (10-20%) to perpendicular directions")


if __name__ == "__main__":
    try:
        test_pattern_detection()
    except Exception as e:
        print(f"Test failed: {str(e)}")
        sys.exit(1)
