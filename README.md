# QKey — BB84 Quantum Key Distribution Simulator

> **Explore. Simulate. Detect.**  
> *Classroom educational simulation of the BB84 Quantum Key Distribution (QKD) protocol using Qiskit.*

---

## Overview

**QKey** is a lightweight educational Streamlit application that simulates the BB84 quantum key distribution protocol with and without an intercept-resend eavesdropper (Eve). It executes single-qubit quantum circuits using modern Qiskit Aer (`AerSimulator`) to demonstrate quantum measurement, basis sifting, parameter estimation, and disturbance detection.

---

## Installation

Ensure you have Python 3.10+ installed.

```bash
# 1. Create a virtual environment
python -m venv .venv

# 2. Activate the virtual environment
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Linux/macOS:
source .venv/bin/activate

# 3. Install pinned dependencies
pip install -r requirements.txt
```

---

## Running the App

```bash
streamlit run app.py
```

Open the displayed local URL (typically `http://localhost:8501`) in your web browser.

---

## Running Tests

Run the complete automated test suite with pytest:

```bash
pytest -v
```

All 9 tests use fixed random seeds for deterministic verification of state preparation, measurement statistics, sifting, test sample exclusion, and intercept-resend error rates.

---

## Protocol Reference & Expected Benchmarks

| Setting | Sifted Bits | Test Sample | Expected QBER | Protocol Outcome |
|---|---|---|---|---|
| **500 qubits, Without Eve** | ~250 | ~62 | 0.0% | Accept (candidate key ~188 bits) |
| **500 qubits, With Eve** | ~250 | ~62 | ~25% (15%–35%) | Abort (high disturbance) |
| **1000 qubits, With Eve** | ~500 | ~125 | ~25% | Abort |
| **100 qubits, With Eve** | ~50 | ~12 | ~25% (noisy) | Accepts in ~1/6 runs due to small-sample fluctuation |
| **100 qubits, Without Eve** | ~50 | ~12 | 0.0% | Accept |

---

## Protocol Limitations & Honest Technical Framing

* **Classroom simulation**: Simulates single-qubit state preparation and projective measurement on an ideal quantum simulator (`AerSimulator`).
* **Disturbance vs. Eavesdropping**: High Quantum Bit Error Rate (QBER) indicates physical disturbance, which can stem from eavesdropping, environmental decoherence, or hardware noise.
* **Sample estimation**: QBER is estimated from a disclosed random sample of sifted bits and does not certify absolute channel integrity.
* **Candidate keys**: Output keys are unamplified candidate keys, not production-grade cryptographic keys.
* **Excluded stages**: Production QKD requires an authenticated classical channel, information reconciliation (error correction), and privacy amplification, which are outside the educational scope of this simulator.
