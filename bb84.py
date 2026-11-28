"""bb84.py — Core logic for BB84 Quantum Key Distribution Simulator.

All quantum circuit construction, Aer simulation, classical sifting,
test sample selection, QBER estimation, and decision logic reside here.
"""

import numpy as np
import pandas as pd
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

# Constants
TEST_FRACTION = 0.25          # Share of sifted bits disclosed for the QBER test
MIN_SIFTED = 40               # Fewer sifted bits than this -> "insufficient"
MIN_TEST = 10                 # Fewer test bits than this -> "insufficient"
DEFAULT_THRESHOLD = 0.11      # Illustrative threshold, NOT a universal security limit
MAX_SEED = 2**31 - 1          # 32-bit signed integer boundary for AerSimulator


def prepare(qc: QuantumCircuit, bit: int, basis: int) -> None:
    """Prepare single qubit state on qubit 0.
    
    Encoding:
      basis: 0 = Z (computational), 1 = X (diagonal)
      bit: 0 or 1
    Gate order: X first (only if bit == 1), then H (only if basis == 1 / X).
    """
    if bit == 1:
        qc.x(0)
    if basis == 1:
        qc.h(0)


def measure(qc: QuantumCircuit, basis: int) -> None:
    """Measure single qubit 0 into classical bit 0.
    
    Z basis (0): measure directly.
    X basis (1): apply H gate, then measure.
    """
    if basis == 1:
        qc.h(0)
    qc.measure(0, 0)


def run_batch(
    bits: np.ndarray,
    prep_bases: np.ndarray,
    meas_bases: np.ndarray,
    seed: int
) -> np.ndarray:
    """Execute a batch of single-qubit circuits on AerSimulator.
    
    One single-qubit circuit per transmitted bit (1 qubit, 1 classical bit).
    Runs transpile and backend.run once with shots=1, memory=True.
    """
    n = len(bits)
    if n == 0:
        return np.array([], dtype=int)

    circuits = []
    for b, pb, mb in zip(bits, prep_bases, meas_bases):
        qc = QuantumCircuit(1, 1)
        prepare(qc, int(b), int(pb))
        measure(qc, int(mb))
        circuits.append(qc)

    backend = AerSimulator()
    transpiled_circuits = transpile(circuits, backend)
    job = backend.run(
        transpiled_circuits,
        shots=1,
        memory=True,
        seed_simulator=seed
    )
    result = job.result()
    
    measured = [int(result.get_memory(i)[0]) for i in range(n)]
    return np.array(measured, dtype=int)


def analyze(
    alice_bits: np.ndarray,
    alice_bases: np.ndarray,
    bob_bits: np.ndarray,
    bob_bases: np.ndarray,
    rng: np.random.Generator,
    threshold: float = DEFAULT_THRESHOLD
) -> dict:
    """Pure NumPy analysis: sifting, test sample, QBER, decision, candidate key.
    
    No Qiskit code in this function.
    """
    # 1. Sifting: identify indices where Alice and Bob used the same basis
    sifted_idx = np.where(alice_bases == bob_bases)[0]
    n_sifted = int(len(sifted_idx))

    # 2. Test sample determination
    k = int(round(TEST_FRACTION * n_sifted))

    # 3. Insufficient sample check
    if n_sifted < MIN_SIFTED or k < MIN_TEST:
        return {
            "sifted_idx": sifted_idx,
            "test_idx": np.array([], dtype=int),
            "n_sifted": n_sifted,
            "n_test": 0,
            "n_errors": 0,
            "qber": None,
            "status": "insufficient",
            "key_alice": None,
            "key_bob": None,
            "key_length": 0,
            "keys_match": None,
        }

    # 4. Pick k sifted positions at random without replacement
    test_idx = rng.choice(sifted_idx, size=k, replace=False)
    n_test = k

    # 5. QBER calculation on the test sample
    test_errors = int(np.sum(alice_bits[test_idx] != bob_bits[test_idx]))
    qber = float(test_errors / n_test)

    # 6. Decision and candidate key extraction
    if qber <= threshold:
        status = "accept"
        # Candidate key excludes all disclosed test positions
        key_idx = np.setdiff1d(sifted_idx, test_idx)
        key_alice = alice_bits[key_idx]
        key_bob = bob_bits[key_idx]
        key_length = int(len(key_alice))
        keys_match = bool(np.array_equal(key_alice, key_bob))
    else:
        status = "abort"
        key_alice = None
        key_bob = None
        key_length = 0
        keys_match = None

    return {
        "sifted_idx": sifted_idx,
        "test_idx": test_idx,
        "n_sifted": n_sifted,
        "n_test": n_test,
        "n_errors": test_errors,
        "qber": qber,
        "status": status,
        "key_alice": key_alice,
        "key_bob": key_bob,
        "key_length": key_length,
        "keys_match": keys_match,
    }


def run_bb84(
    n: int,
    with_eve: bool,
    seed: int | None = None,
    threshold: float = DEFAULT_THRESHOLD
) -> dict:
    """Run full BB84 simulation using Qiskit AerSimulator.
    
    Generates random choices in a strict order:
      1. Alice bits
      2. Alice bases
      3. Bob bases
      4. Eve bases (always drawn to maintain random stream consistency)
      5. (in analyze) Test sample positions
    """
    if seed is None:
        seed = int(np.random.SeedSequence().entropy % MAX_SEED)
    else:
        seed = int(seed % MAX_SEED)

    rng = np.random.default_rng(seed)

    # Strict draw order for fair comparison between modes
    alice_bits = rng.integers(0, 2, size=n)
    alice_bases = rng.integers(0, 2, size=n)
    bob_bases = rng.integers(0, 2, size=n)
    eve_bases = rng.integers(0, 2, size=n)

    if with_eve:
        # Intercept-resend: Eve intercepts from Alice, then sends to Bob
        eve_bits = run_batch(alice_bits, alice_bases, eve_bases, seed=seed)
        bob_seed = (seed + 1_000_000) % MAX_SEED
        bob_bits = run_batch(eve_bits, eve_bases, bob_bases, seed=bob_seed)
    else:
        eve_bases = None
        eve_bits = None
        bob_bits = run_batch(alice_bits, alice_bases, bob_bases, seed=seed)

    analysis = analyze(
        alice_bits,
        alice_bases,
        bob_bits,
        bob_bases,
        rng,
        threshold=threshold
    )

    return {
        "n_qubits": n,
        "with_eve": with_eve,
        "seed": seed,
        "threshold": threshold,
        "alice_bits": alice_bits,
        "alice_bases": alice_bases,
        "bob_bases": bob_bases,
        "bob_bits": bob_bits,
        "eve_bases": eve_bases,
        "eve_bits": eve_bits,
        "sifted_idx": analysis["sifted_idx"],
        "test_idx": analysis["test_idx"],
        "n_sifted": analysis["n_sifted"],
        "n_test": analysis["n_test"],
        "n_errors": analysis["n_errors"],
        "qber": analysis["qber"],
        "status": analysis["status"],
        "key_alice": analysis["key_alice"],
        "key_bob": analysis["key_bob"],
        "key_length": analysis["key_length"],
        "keys_match": analysis["keys_match"],
    }


def get_state_symbol(bit: int, basis: int) -> str:
    """Return Dirac bra-ket notation for the prepared single-qubit state."""
    if basis == 0:
        return "|0⟩" if bit == 0 else "|1⟩"
    else:
        return "|+⟩" if bit == 0 else "|−⟩"


def get_qubit_circuit(
    bit: int,
    prep_basis: int,
    meas_basis: int,
    eve_basis: int | None = None,
    eve_bit: int | None = None
) -> str:
    """Generate ASCII/text circuit diagram for an individual qubit transmission."""
    if eve_basis is None or eve_bit is None:
        qc = QuantumCircuit(1, 1)
        prepare(qc, int(bit), int(prep_basis))
        qc.barrier()
        measure(qc, int(meas_basis))
        return str(qc.draw(output="text"))
    else:
        qcA = QuantumCircuit(1, 1)
        prepare(qcA, int(bit), int(prep_basis))
        qcA.barrier()
        measure(qcA, int(eve_basis))

        qcB = QuantumCircuit(1, 1)
        prepare(qcB, int(eve_bit), int(eve_basis))
        qcB.barrier()
        measure(qcB, int(meas_basis))

        return f"Stage A (Alice → Eve):\n{qcA.draw(output='text')}\n\nStage B (Eve → Bob):\n{qcB.draw(output='text')}"


def build_table(result: dict) -> pd.DataFrame:
    """Build UI DataFrame from actual run results.
    
    Shows '-' for bit agreement when bases mismatch.
    """
    n = result["n_qubits"]
    alice_bits = result["alice_bits"]
    alice_bases = result["alice_bases"]
    bob_bases = result["bob_bases"]
    bob_bits = result["bob_bits"]
    with_eve = result["with_eve"]
    sifted_set = set(result["sifted_idx"])
    test_set = set(result["test_idx"])

    basis_map = {0: "Z", 1: "X"}
    alice_bases_str = [basis_map[b] for b in alice_bases]
    bob_bases_str = [basis_map[b] for b in bob_bases]

    prep_states = [get_state_symbol(b, ba) for b, ba in zip(alice_bits, alice_bases)]
    basis_match = ["✓" if ab == bb else "✗" for ab, bb in zip(alice_bases, bob_bases)]
    bit_agreement = [
        ("✓" if abit == bbit else "✗") if ab == bb else "-"
        for abit, bbit, ab, bb in zip(alice_bits, bob_bits, alice_bases, bob_bases)
    ]

    roles = []
    for i in range(n):
        if i in test_set:
            roles.append("Disclosed Test")
        elif i in sifted_set:
            if result["status"] == "accept":
                roles.append("Candidate Key")
            else:
                roles.append("Aborted Key")
        else:
            roles.append("Discarded (Mismatch)")

    data = {
        "Index": list(range(n)),
        "Alice bit": alice_bits,
        "Alice basis": alice_bases_str,
        "Prepared State": prep_states,
    }

    if with_eve:
        eve_bases = result["eve_bases"]
        eve_bits = result["eve_bits"]
        data["Eve basis"] = [basis_map[b] for b in eve_bases]
        data["Eve result"] = eve_bits
        data["Eve State"] = [get_state_symbol(b, ba) for b, ba in zip(eve_bits, eve_bases)]

    data["Bob basis"] = bob_bases_str
    data["Bob result"] = bob_bits
    data["Basis match"] = basis_match
    data["Bit agreement"] = bit_agreement
    data["Protocol Role"] = roles

    return pd.DataFrame(data)
