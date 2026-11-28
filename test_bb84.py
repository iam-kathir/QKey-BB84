"""test_bb84.py — Comprehensive Pytest suite covering BB84 protocol verification,
state helpers, circuit generators, DataFrame construction, and boundary conditions.

All tests use fixed seeds to ensure deterministic, flake-free execution.
"""

import numpy as np
import pytest
from bb84 import (
    DEFAULT_THRESHOLD,
    MAX_SEED,
    analyze,
    build_table,
    get_qubit_circuit,
    get_state_symbol,
    run_batch,
    run_bb84,
)


def test_1_prep_and_measure_same_basis():
    """1. Preparation and measurement: for all 4 (bit, basis) combos,
    measuring in the same basis gives back the bit every time (200 circuits each).
    """
    n = 200
    seed = 42
    combos = [
        (0, 0),  # |0>, Z basis
        (1, 0),  # |1>, Z basis
        (0, 1),  # |+>, X basis
        (1, 1),  # |->, X basis
    ]

    for bit, basis in combos:
        bits = np.full(n, bit, dtype=int)
        bases = np.full(n, basis, dtype=int)
        measured = run_batch(bits, bases, bases, seed=seed)
        assert np.all(measured == bit), f"Failed for bit={bit}, basis={basis}"


def test_2_wrong_basis_is_random():
    """2. Wrong basis is random: prepare in X, measure in Z, 1000 circuits.
    Share of ones must be between 0.40 and 0.60 (also proves circuits are not all
    sharing one correlated outcome).
    """
    n = 1000
    seed = 123
    bits = np.zeros(n, dtype=int)       # |+> state
    prep_bases = np.ones(n, dtype=int)  # X basis
    meas_bases = np.zeros(n, dtype=int) # Z basis

    measured = run_batch(bits, prep_bases, meas_bases, seed=seed)
    ones_share = float(np.mean(measured))
    assert 0.40 <= ones_share <= 0.60, f"Expected 0.40 <= {ones_share} <= 0.60"


def test_3_no_eve_500_qubits():
    """3. No Eve, 500 qubits: every sifted bit agrees, qber == 0.0, status accept."""
    res = run_bb84(n=500, with_eve=False, seed=42)
    sifted_idx = res["sifted_idx"]
    assert np.all(res["alice_bits"][sifted_idx] == res["bob_bits"][sifted_idx])
    assert res["qber"] == 0.0
    assert res["status"] == "accept"
    assert res["keys_match"] is True
    assert res["key_length"] == res["n_sifted"] - res["n_test"]


def test_4_with_eve_2000_qubits_all_sifted_error_rate():
    """4. With Eve, 2000 qubits: error rate over ALL sifted bits between 0.20 and 0.30."""
    res = run_bb84(n=2000, with_eve=True, seed=999)
    sifted_idx = res["sifted_idx"]
    sifted_errors = np.sum(res["alice_bits"][sifted_idx] != res["bob_bits"][sifted_idx])
    sifted_error_rate = sifted_errors / len(sifted_idx)
    assert 0.20 <= sifted_error_rate <= 0.30, f"Got error rate: {sifted_error_rate}"


def test_5_empty_small_sample():
    """5. Empty/small sample: analyze on hand-made data with fewer than 40 sifted bits
    returns qber is None, status 'insufficient', key_length == 0.
    """
    rng = np.random.default_rng(10)
    # 30 qubits with identical bases -> exactly 30 sifted bits (< MIN_SIFTED = 40)
    n = 30
    alice_bits = rng.integers(0, 2, size=n)
    alice_bases = np.zeros(n, dtype=int)
    bob_bits = alice_bits.copy()
    bob_bases = np.zeros(n, dtype=int)

    analysis = analyze(alice_bits, alice_bases, bob_bits, bob_bases, rng)
    assert analysis["qber"] is None
    assert analysis["status"] == "insufficient"
    assert analysis["key_length"] == 0
    assert analysis["key_alice"] is None
    assert analysis["key_bob"] is None
    assert analysis["keys_match"] is None


def test_6_test_bits_removed_from_key():
    """6. Test bits removed: on an accepted run, key_length == n_sifted - n_test
    and key positions never overlap test_idx.
    """
    res = run_bb84(n=500, with_eve=False, seed=777)
    assert res["status"] == "accept"
    assert res["key_length"] == res["n_sifted"] - res["n_test"]

    sifted_idx = res["sifted_idx"]
    test_idx = res["test_idx"]
    # Key indices are sifted positions excluding test positions
    expected_key_idx = np.setdiff1d(sifted_idx, test_idx)
    assert len(np.intersect1d(expected_key_idx, test_idx)) == 0
    # Confirm key bits match the non-test sifted positions
    assert np.array_equal(res["key_alice"], res["alice_bits"][expected_key_idx])
    assert np.array_equal(res["key_bob"], res["bob_bits"][expected_key_idx])


def test_7_threshold_logic():
    """7. Threshold logic: hand-made data where Bob equals Alice on all sifted bits
    -> accept; where Bob differs on all sifted bits -> abort and key_alice is None.
    """
    rng = np.random.default_rng(55)
    n = 100
    alice_bits = rng.integers(0, 2, size=n)
    alice_bases = np.zeros(n, dtype=int)
    bob_bases = np.zeros(n, dtype=int)  # 100 sifted bits

    # Case A: Perfect agreement -> accept
    bob_bits_agree = alice_bits.copy()
    res_agree = analyze(alice_bits, alice_bases, bob_bits_agree, bob_bases, rng, threshold=DEFAULT_THRESHOLD)
    assert res_agree["status"] == "accept"
    assert res_agree["qber"] == 0.0
    assert res_agree["key_alice"] is not None
    assert res_agree["key_length"] > 0

    # Case B: Total disagreement -> abort
    bob_bits_differ = 1 - alice_bits
    res_differ = analyze(alice_bits, alice_bases, bob_bits_differ, bob_bases, rng, threshold=DEFAULT_THRESHOLD)
    assert res_differ["status"] == "abort"
    assert res_differ["qber"] == 1.0
    assert res_differ["key_alice"] is None
    assert res_differ["key_bob"] is None
    assert res_differ["key_length"] == 0


def test_8_reproducibility():
    """8. Reproducibility: same seed gives identical arrays;
    different seed gives different arrays.
    """
    run_a = run_bb84(n=200, with_eve=True, seed=12345)
    run_b = run_bb84(n=200, with_eve=True, seed=12345)
    run_c = run_bb84(n=200, with_eve=True, seed=54321)

    assert np.array_equal(run_a["alice_bits"], run_b["alice_bits"])
    assert np.array_equal(run_a["bob_bits"], run_b["bob_bits"])
    assert np.array_equal(run_a["eve_bits"], run_b["eve_bits"])
    assert np.array_equal(run_a["sifted_idx"], run_b["sifted_idx"])
    assert np.array_equal(run_a["test_idx"], run_b["test_idx"])
    assert run_a["qber"] == run_b["qber"]

    # Different seed must differ
    assert not np.array_equal(run_a["alice_bits"], run_c["alice_bits"])


def test_9_eve_resends_own_result():
    """9. Eve really resends her own result: with Eve on, eve_bits are not
    identical to alice_bits (they differ on roughly 25% of positions overall).
    """
    res = run_bb84(n=1000, with_eve=True, seed=888)
    eve_alice_diff = np.mean(res["eve_bits"] != res["alice_bits"])
    # Eve measures in wrong basis ~50% of the time, and when wrong, her bit is random (50% error)
    # Overall diff rate ~ 0.50 * 0.50 = 0.25 (expected 20% to 30%)
    assert 0.20 <= eve_alice_diff <= 0.30, f"Eve-Alice diff: {eve_alice_diff}"


def test_10_circuit_and_state_helpers():
    """10. Test get_state_symbol and get_qubit_circuit helpers."""
    # Test state symbols
    assert get_state_symbol(0, 0) == "|0⟩"
    assert get_state_symbol(1, 0) == "|1⟩"
    assert get_state_symbol(0, 1) == "|+⟩"
    assert get_state_symbol(1, 1) == "|−⟩"

    # Circuit without Eve
    c_no_eve = get_qubit_circuit(bit=1, prep_basis=1, meas_basis=1)
    assert "X" in c_no_eve or "x" in c_no_eve
    assert "H" in c_no_eve or "h" in c_no_eve

    # Circuit with Eve
    c_eve = get_qubit_circuit(bit=0, prep_basis=0, meas_basis=0, eve_basis=1, eve_bit=1)
    assert "Stage A" in c_eve
    assert "Stage B" in c_eve


def test_11_build_table():
    """11. Verify build_table produces expected DataFrame columns and values."""
    res_no_eve = run_bb84(n=100, with_eve=False, seed=42)
    df_no = build_table(res_no_eve)
    assert len(df_no) == 100
    assert "Index" in df_no.columns
    assert "Alice bit" in df_no.columns
    assert "Alice basis" in df_no.columns
    assert "Bob basis" in df_no.columns
    assert "Bob result" in df_no.columns
    assert "Basis match" in df_no.columns
    assert "Bit agreement" in df_no.columns
    assert "Eve basis" not in df_no.columns

    # Verify that mismatch bases have '-' in Bit agreement
    for _, row in df_no.iterrows():
        if row["Basis match"] == "✗":
            assert row["Bit agreement"] == "-"
        else:
            assert row["Bit agreement"] in ["✓", "✗"]

    # Table with Eve
    res_eve = run_bb84(n=100, with_eve=True, seed=42)
    df_eve = build_table(res_eve)
    assert "Eve basis" in df_eve.columns
    assert "Eve result" in df_eve.columns


def test_12_same_seed_alice_bob_invariance():
    """12. Fixed draw order check: Alice's bits, Alice's bases, and Bob's bases
    must be 100% identical between Without Eve and With Eve for the same seed.
    """
    r_no = run_bb84(n=300, with_eve=False, seed=1234)
    r_eve = run_bb84(n=300, with_eve=True, seed=1234)

    assert np.array_equal(r_no["alice_bits"], r_eve["alice_bits"])
    assert np.array_equal(r_no["alice_bases"], r_eve["alice_bases"])
    assert np.array_equal(r_no["bob_bases"], r_eve["bob_bases"])


def test_13_boundary_seed_handling():
    """13. Boundary seed values near MAX_SEED must not raise overflow errors."""
    boundary_seed = MAX_SEED - 10
    res = run_bb84(n=100, with_eve=True, seed=boundary_seed)
    assert res["status"] in ["accept", "abort", "insufficient"]
