# QKey — BB84 Quantum Key Distribution Simulator

> **Explore. Simulate. Detect.**  
> *Interactive simulation of the BB84 Quantum Key Distribution protocol on Qiskit AerSimulator.*

---

## What's New in the Enhanced Interface

* **Modern Dark/Slate Dashboard**: Sleek typography, card-based KPIs, glowing state tags, and clear visual hierarchy.
* **Qubit & Quantum Circuit Inspector**: Inspect individual single-qubit circuits rendered in text directly from Qiskit Aer, including state preparation, Eve's intercept-resend, and Bob's measurement.
* **Interactive Bitstream Viewer**: Real-time display of Alice and Bob's distilled candidate key bits formatted in 4-bit nibbles with side-by-side verification.
* **Dynamic Record Studio**: Instant filtering by *Sifted Only*, *Candidate Key Only*, *Disclosed Test Bits*, or *Disturbed Bits*, with one-click CSV export.
* **Side-by-Side Analytics**: Visual bar charts for test sample agreement and dual-mode channel disturbance comparison.

---

## Installation

Ensure you have Python 3.10+ installed.

```bash
# 1. Activate the virtual environment
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Linux/macOS:
source .venv/bin/activate

# 2. Install pinned dependencies
pip install -r requirements.txt
```

---

## Running the Application

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## Running Tests

Run the full automated test suite (9 deterministic verification tests):

```bash
pytest -v
```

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
* **Disturbance vs. Eavesdropping**: High Quantum Bit Error Rate (QBER) indicates physical disturbance, which can stem from eavesdropping, environmental decoherence, or hardware noise. It does not uniquely identify an eavesdropper.
* **Sample estimation**: QBER is estimated from a disclosed random sample of sifted bits and does not certify absolute channel integrity.
* **Candidate keys**: Output keys are unamplified candidate keys, not production-grade cryptographic keys.
* **Excluded stages**: Production QKD requires an authenticated classical channel, information reconciliation (error correction), and privacy amplification.
