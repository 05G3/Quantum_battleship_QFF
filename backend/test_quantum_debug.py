"""
Quick test to verify quantum radar is working
"""
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from game_logic.battleship_game import BattleshipGame
from quantum_radar.quantum_radar import QuantumRadar

def test_quantum_radar():
    """Test quantum radar with a simple scenario"""
    print("Testing Quantum Radar...")
    
    # Create game and radar
    game = BattleshipGame()
    radar = QuantumRadar()
    
    # Start game
    game.start_game()
    
    # Create a test scenario: hit at (3,3), ship part at (3,4)
    print("Setting up test scenario...")
    game.target_board.cells[3][3] = 2  # Hit
    game.target_board.cells[3][4] = 1  # Ship part
    
    # Set last hit position
    game.last_hit_position = (3, 3)
    
    # Get board state (without hiding ships)
    board_state = game.get_board_state(hide_ships=False)
    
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
    
    # Get quantum prediction
    print("\nGetting quantum prediction...")
    prediction = radar.predict_adjacent_cells((3, 3), board_state)
    
    print(f"\nQuantum Prediction Result:")
    print(f"Hit position: {prediction['hit_position']}")
    print(f"Quantum confidence: {prediction['quantum_confidence']:.2%}")
    
    print(f"\nAdjacent cell probabilities:")
    for direction, cell_info in prediction['adjacent_cells'].items():
        if cell_info['is_valid']:
            prob_percent = cell_info['probability'] * 100
            print(f"  {direction.upper()}: {prob_percent:.1f}% at {cell_info['position']} (state: {cell_info['cell_state']})")
        else:
            print(f"  {direction.upper()}: Invalid/Already shot (state: {cell_info['cell_state']})")
    
    # Check if right direction has high probability (where ship part is)
    right_prob = prediction['adjacent_cells']['right']['probability']
    if right_prob > 0.7:
        print(f"\nSUCCESS: High probability ({right_prob:.1%}) for ship part!")
    else:
        print(f"\nISSUE: Low probability ({right_prob:.1%}) for ship part")

if __name__ == "__main__":
    try:
        test_quantum_radar()
    except Exception as e:
        print(f"Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
