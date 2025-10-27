from qiskit.circuit.library import EfficientSU2
import matplotlib.pyplot as plt
import io
import base64


def generate_vqe_circuit_image(num_qubits: int = 6, reps: int = 2, entanglement: str = 'linear') -> str:
    """Generate and return base64-encoded image of the VQE circuit.

    Args:
        num_qubits: Number of qubits in the ansatz
        reps: Number of repetitions (layers)
        entanglement: Entanglement pattern for EfficientSU2

    Returns:
        Base64 data (without prefix) for a PNG image of the circuit
    """
    ansatz = EfficientSU2(num_qubits, reps=reps, entanglement=entanglement)

    # Draw circuit using matplotlib backend
    fig = ansatz.decompose().draw(output='mpl', fold=-1)
    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight')
    plt.close(fig)
    buf.seek(0)

    # Convert image to base64
    img_base64 = base64.b64encode(buf.read()).decode('utf-8')
    return img_base64
