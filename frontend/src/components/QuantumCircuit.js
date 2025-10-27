import React, { useEffect, useState } from "react";

function QuantumCircuit() {
  const [imageSrc, setImageSrc] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    fetch("http://127.0.0.1:8000/api/circuit")
      .then((res) => res.json())
      .then((data) => {
        if (data.image) setImageSrc(data.image);
        else if (data.error) setError(data.error);
      })
      .catch((err) => setError(String(err)));
  }, []);

  return (
    <div style={{ textAlign: "center", marginTop: "2rem" }}>
      <h2>Quantum Circuit Diagram</h2>
      {error && (
        <p style={{ color: "#ff6b6b" }}>Error fetching circuit: {error}</p>
      )}
      {imageSrc ? (
        <img
          src={imageSrc}
          alt="Quantum Circuit"
          style={{
            maxWidth: "90%",
            borderRadius: "12px",
            boxShadow: "0 0 15px rgba(0,0,0,0.3)",
          }}
        />
      ) : !error ? (
        <p>Generating quantum circuit...</p>
      ) : null}
    </div>
  );
}

export default QuantumCircuit;
