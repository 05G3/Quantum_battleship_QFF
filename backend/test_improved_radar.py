"""
Test script to verify improved quantum radar with sunk ship detection and accurate probabilities
"""
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from game_logic.battleship_game import BattleshipGame, GameState
from quantum_radar.quantum_radar import QuantumRadar, Direction


def test_sunk_ship_detection():
    """Test that probabilities are not shown for sunk ships"""
    print("=== Testing Sunk Ship Detection ===\n")
    
    # Create game and radar instances
    game = BattleshipGame()
    radar = QuantumRadar()
    
    # Start the game
    game.start_game()
    
    # Create a test board with a sunk ship
    print("Creating test scenario: Sunk ship at (3,3), (3,4), (3,5)")
    
    # Manually place hits to simulate a sunk ship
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
    
    print(f"\nAdjacent cell probabilities:")
    all_zero = True
    for direction, cell_info in prediction['adjacent_cells'].items():
        if cell_info['is_valid']:
            prob_percent = cell_info['probability'] * 100
            print(f"  {direction.upper()}: {prob_percent:.1f}% at {cell_info['position']}")
            if prob_percent > 0:
                all_zero = False
        else:
            print(f"  {direction.upper()}: Invalid/Already shot")
    
    if all_zero:
        print("SUCCESS: No probabilities shown for sunk ship!")
    else:
        print("FAILED: Probabilities still shown for sunk ship!")
    
    return all_zero


def test_accurate_probabilities():
    """Test that higher probabilities correspond to actual ship parts"""
    print(f"\n" + "="*50)
    print("=== Testing Accurate Probabilities ===\n")
    
    # Create game and radar instances
    game = BattleshipGame()
    radar = QuantumRadar()
    
    # Start the game
    game.start_game()
    
    # Create a test board with a ship part
    print("Creating test scenario: Ship part at (3,4), hit at (3,3)")
    
    # Manually place a hit and a ship part
    game.target_board.cells[3][3] = 2  # Hit
    game.target_board.cells[3][4] = 1  # Ship part (not hit yet)
    
    # Test quantum prediction at the hit
    hit_position = (3, 3)
    board_state = game.target_board.cells  # Use actual board state for testing
    
    print(f"Testing quantum prediction at hit position: {hit_position}")
    print("Board state around hit:")
    for r in range(2, 5):
        row_str = ""
        for c in range(2, 6):
            if r == 3 and c == 3:
                row_str += "H "  # Hit
            elif r == 3 and c == 4:
                row_str += "S "  # Ship part
            else:
                row_str += ". "  # Empty
        print(f"  {row_str}")
    
    # Debug: Print actual board state values
    print(f"\nDebug - Actual board state values:")
    print(f"  (3,3): {board_state[3][3]} (should be 2 for hit)")
    print(f"  (3,4): {board_state[3][4]} (should be 1 for ship part)")
    print(f"  (3,2): {board_state[3][2]} (should be 0 for empty)")
    
    # Get quantum prediction
    prediction = radar.predict_adjacent_cells(hit_position, board_state)
    
    print(f"\nQuantum Radar Analysis:")
    print(f"Hit position: {prediction['hit_position']}")
    print(f"Quantum confidence: {prediction['quantum_confidence']:.2%}")
    
    print(f"\nAdjacent cell probabilities:")
    right_prob = None
    for direction, cell_info in prediction['adjacent_cells'].items():
        if cell_info['is_valid']:
            prob_percent = cell_info['probability'] * 100
            print(f"  {direction.upper()}: {prob_percent:.1f}% at {cell_info['position']}")
            if direction == 'right':
                right_prob = prob_percent
        else:
            print(f"  {direction.upper()}: Invalid/Already shot")
    
    # Check if right direction has highest probability (where ship part is)
    if right_prob and right_prob > 70:
        print("SUCCESS: Highest probability correctly points to ship part!")
        return True
    else:
        print("FAILED: Highest probability doesn't point to ship part!")
        return False


def test_pattern_detection():
    """Test pattern detection with ship parts"""
    print(f"\n" + "="*50)
    print("=== Testing Pattern Detection with Ship Parts ===\n")
    
    # Create game and radar instances
    game = BattleshipGame()
    radar = QuantumRadar()
    
    # Start the game
    game.start_game()
    
    # Create a test board with horizontal pattern
    print("Creating test scenario: Horizontal ship at (3,2), (3,3), (3,4)")
    
    # Manually place hits and ship parts
    game.target_board.cells[3][2] = 2  # Hit
    game.target_board.cells[3][3] = 2  # Hit
    game.target_board.cells[3][4] = 1  # Ship part (not hit yet)
    
    # Test quantum prediction at the middle hit
    hit_position = (3, 3)
    board_state = game.target_board.cells  # Use actual board state for testing
    
    print(f"Testing quantum prediction at hit position: {hit_position}")
    print("Board state around hit:")
    for r in range(2, 5):
        row_str = ""
        for c in range(1, 6):
            if r == 3 and c == 2:
                row_str += "H "  # Hit
            elif r == 3 and c == 3:
                row_str += "H "  # Hit
            elif r == 3 and c == 4:
                row_str += "S "  # Ship part
            else:
                row_str += ". "  # Empty
        print(f"  {row_str}")
    
    # Debug: Print actual board state values
    print(f"\nDebug - Actual board state values:")
    print(f"  (3,2): {board_state[3][2]} (should be 2 for hit)")
    print(f"  (3,3): {board_state[3][3]} (should be 2 for hit)")
    print(f"  (3,4): {board_state[3][4]} (should be 1 for ship part)")
    print(f"  (3,5): {board_state[3][5]} (should be 0 for empty)")
    
    # Get quantum prediction
    prediction = radar.predict_adjacent_cells(hit_position, board_state)
    
    print(f"\nQuantum Radar Analysis:")
    print(f"Hit position: {prediction['hit_position']}")
    print(f"Quantum confidence: {prediction['quantum_confidence']:.2%}")
    
    print(f"\nAdjacent cell probabilities:")
    right_prob = None
    left_prob = None
    for direction, cell_info in prediction['adjacent_cells'].items():
        if cell_info['is_valid']:
            prob_percent = cell_info['probability'] * 100
            print(f"  {direction.upper()}: {prob_percent:.1f}% at {cell_info['position']}")
            if direction == 'right':
                right_prob = prob_percent
            elif direction == 'left':
                left_prob = prob_percent
        else:
            print(f"  {direction.upper()}: Invalid/Already shot")
    
    # Check if right direction has high probability (where ship part is)
    if right_prob and right_prob > 70:
        print("SUCCESS: High probability correctly points to ship part continuation!")
        return True
    else:
        print("FAILED: High probability doesn't point to ship part continuation!")
        return False


def main():
    """Run all tests"""
    print("Testing Improved Quantum Radar\n")
    
    test1_passed = test_sunk_ship_detection()
    test2_passed = test_accurate_probabilities()
    test3_passed = test_pattern_detection()
    
    print(f"\n" + "="*50)
    print("=== Test Results ===")
    print(f"Sunk Ship Detection: {'PASSED' if test1_passed else 'FAILED'}")
    print(f"Accurate Probabilities: {'PASSED' if test2_passed else 'FAILED'}")
    print(f"Pattern Detection: {'PASSED' if test3_passed else 'FAILED'}")
    
    all_passed = test1_passed and test2_passed and test3_passed
    print(f"\nOverall: {'ALL TESTS PASSED' if all_passed else 'SOME TESTS FAILED'}")
    
    if all_passed:
        print("\nQuantum radar is working perfectly!")
        print("- No probabilities shown for sunk ships")
        print("- Highest probabilities point to actual ship parts")
        print("- Pattern detection works correctly")
    else:
        print("\nSome issues need to be fixed")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Test failed: {str(e)}")
        sys.exit(1)
