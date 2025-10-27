"""
Simple test script to verify Quantum Battleship Game backend
"""
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from game_logic.battleship_game import BattleshipGame, GameState
from quantum_radar.quantum_radar import QuantumRadar, Direction


def test_battleship_game():
    """Test basic battleship game functionality"""
    print("Testing Single-Player Battleship Game...")
    
    # Create game instance
    game = BattleshipGame()
    
    # Test ship placement
    success = game.place_ship(game.target_board, 0, 3, (2, 2), "right")
    print(f"Ship placement: {'Success' if success else 'Failed'}")
    
    # Test shot
    result = game.make_shot((2, 2))
    print(f"Shot result: {result['message']}")
    
    # Test game start
    game.start_game()
    print(f"Game state: {game.game_state.value}")
    
    # Test game status
    status = game.get_game_status()
    print(f"Game status: {status}")
    
    return True


def test_explain_and_baseline():
    """Test explainable adjacent prediction and classical baseline comparator"""
    print("\nTesting Explainable Prediction and Classical Baseline...")

    radar = QuantumRadar()
    # Construct a small scenario: hit at (3,3), ship part to the right
    board_state = [[0 for _ in range(10)] for _ in range(10)]
    board_state[3][3] = 2  # hit
    board_state[3][4] = 1  # ship part (unhit)

    explanation = radar.explain_adjacent_prediction((3, 3), board_state)
    assert "steps" in explanation and "final" in explanation and "baseline" in explanation
    final = explanation["final"]
    assert "adjacent_cells" in final and "recommendation" in final

    baseline = radar.classical_baseline_adjacent((3, 3), board_state)
    assert "adjacent_cells" in baseline and "recommendation" in baseline

    print("Explainable and baseline predictions produced successfully.")


def test_quantum_radar():
    """Test quantum radar functionality"""
    print("\nTesting Quantum Radar...")
    
    # Create quantum radar
    radar = QuantumRadar()
    
    # Test prediction
    hit_position = (5, 5)
    board_state = [[0 for _ in range(10)] for _ in range(10)]
    
    probabilities = radar.predict_next_ship_part(hit_position, board_state)
    print(f"Quantum prediction: {probabilities}")
    
    # Test adjacent cells prediction
    adjacent_prediction = radar.predict_adjacent_cells(hit_position, board_state)
    print(f"Adjacent cells prediction: {adjacent_prediction}")
    
    # Test best prediction
    direction, confidence = radar.get_best_prediction(hit_position, board_state)
    print(f"Best direction: {direction.value} (confidence: {confidence:.2f})")
    
    return True


def test_integration():
    """Test integration between game and quantum radar"""
    print("\nTesting Integration...")
    
    # Create instances
    game = BattleshipGame()
    radar = QuantumRadar()
    
    # Start game
    game.start_game()
    
    # Simulate a hit
    result = game.make_shot((3, 3))
    if result["hit"]:
        print("Hit detected!")
        
        # Use quantum radar for adjacent cell prediction
        adjacent_prediction = radar.predict_adjacent_cells(
            result["position"],
            game.get_board_state(hide_ships=True)
        )
        print(f"Adjacent cell prediction: {adjacent_prediction['recommendation']}")
        
        # Show probabilities for each adjacent cell
        for direction, cell_info in adjacent_prediction['adjacent_cells'].items():
            if cell_info['is_valid']:
                print(f"   {direction}: {cell_info['probability']:.2%} at {cell_info['position']}")
    
    return True


if __name__ == "__main__":
    print("Starting Quantum Battleship Game Tests...\n")
    
    try:
        test_battleship_game()
        test_quantum_radar()
        test_integration()
        test_explain_and_baseline()
        
        print("\nAll tests passed! Quantum Battleship Game is ready!")
        
    except Exception as e:
        print(f"\nTest failed: {str(e)}")
        sys.exit(1)
