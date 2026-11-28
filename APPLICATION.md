# QKey — BB84 Quantum Key Distribution Simulator
### Application Specification (single source of truth)

> Tagline: **Explore. Simulate. Detect.**
> Project title: *Design and Simulation of a BB84-Based Quantum Key Distribution Protocol with Eavesdropping Detection Using Qiskit*

This file describes WHAT to build. A separate file (`BUILD_PROMPT.md`) describes HOW to build it, stage by stage.
If anything here conflicts with a prompt, **this file wins**.

---

## 1. Purpose and boundaries

A small, educational Streamlit app where a user runs the BB84 protocol and sees what happens, with and without an eavesdropper (Eve). Built by two beginners with a very tight deadline. **Simple and correct beats big.**

**Not building** (do not add, even "to be helpful"): real quantum hardware, photon networks, user accounts, login, database, cloud deployment, error correction, privacy amplification, authentication, noise models, animations, multi-page navigation, Plotly, custom CSS, extra tabs, extra files.

**Honest framing:** this is a classroom simulation on an ideal simulator. It does not prove real-world security. Its output is a **candidate key**, never a "secure key".

---

## 2. Tech stack

| Purpose | Tool |
|---|---|
| Language | Python 3.10+ |
| UI | Streamlit |
| Quantum circuits | Qiskit |
| Simulator | qiskit-aer (`AerSimulator`) |
| Numbers | NumPy |
| Tables | Pandas |
| Charts | `st.bar_chart` only |
| Tests | pytest |

Rules:
- Use modern Qiskit: `AerSimulator`, `transpile`, `backend.run(...)`. **Never** use the removed `execute()` or `from qiskit import Aer`.
- Pin exact versions in `requirements.txt` (install latest first, then record the installed versions of qiskit, qiskit-aer, numpy, pandas, streamlit, pytest).

---

## 3. File structure (exactly this)

```text
QKey-BB84/
├── app.py                  # Streamlit UI only. No quantum or protocol logic.
├── bb84.py                 # ALL logic: circuits, Eve, sifting, QBER, decision, key
├── test_bb84.py            # pytest tests
├── requirements.txt        # pinned versions
├── README.md               # install + run + test instructions
└── .streamlit/
    └── config.toml         # light theme
```

`.streamlit/config.toml`:

```toml
[theme]
primaryColor = "#1F6FEB"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F5F7FA"
textColor = "#1F2933"
font = "sans serif"
```

---

## 4. Science rules (must be exactly right)

### 4.1 Encoding convention
- Basis: `0` = Z (computational), `1` = X (diagonal). Display as "Z" / "X" in the UI.
- Bit values: `0` or `1`.

### 4.2 State preparation (Alice, and Eve when she resends)
Apply gates in this order: **X first (only if bit is 1), then H (only if basis is X)**.

| Bit | Basis | Gates | State |
|---|---|---|---|
| 0 | Z | none | \|0⟩ |
| 1 | Z | X | \|1⟩ |
| 0 | X | H | \|+⟩ |
| 1 | X | X, then H | \|−⟩ |

### 4.3 Measurement (Bob, and Eve when she intercepts)
- Z basis: measure directly.
- X basis: apply **H, then measure**.

### 4.4 Eve (intercept-resend)
For every qubit Eve independently picks a random basis, measures Alice's state in that basis, and gets a bit. She then **prepares a fresh qubit from HER measured bit in HER basis** (rule 4.2) and sends that to Bob. She does not know and never uses Alice's original bit or basis.
Implementation: two batches of circuits, no mid-circuit measurement.
- Batch A: prepare (Alice bit, Alice basis), measure in Eve basis → Eve bits.
- Batch B: prepare (Eve bit, Eve basis), measure in Bob basis → Bob bits.

Without Eve: one batch: prepare (Alice bit, Alice basis), measure in Bob basis → Bob bits.

### 4.5 Quantum results must come from Qiskit
Every measured bit comes from running a circuit on `AerSimulator`. Never replace a measurement with a random number generator.
Classical randomness (NumPy) is used only for: Alice's bits, Alice's bases, Bob's bases, Eve's bases, and picking the test sample.

### 4.6 Circuit execution
- One **single-qubit** circuit per transmitted qubit (1 qubit, 1 classical bit). This also avoids Qiskit's multi-bit ordering confusion.
- Build all circuits for a batch in a list, `transpile` once, run once with `shots=1, memory=True`, and read each result with `result.get_memory(i)[0]` → `"0"` or `"1"`.
- Use `seed_simulator` for reproducibility. Add a test proving results are not all correlated (see Tests).
- If a batch of 1000 circuits is too slow (more than about 10 s), fall back to: group circuits by identical type and run each group with `shots=group_size, memory=True`, assigning the shots in order. Only do this if needed.

---

## 5. Protocol and constants

Constants at top of `bb84.py`:

```python
TEST_FRACTION = 0.25          # share of sifted bits disclosed for the QBER test
MIN_SIFTED = 40               # fewer sifted bits than this -> "insufficient"
MIN_TEST = 10                 # fewer test bits than this -> "insufficient"
DEFAULT_THRESHOLD = 0.11      # illustrative only, NOT a universal security limit
```

Steps:
1. Alice generates `n` random bits and `n` random bases.
2. Alice prepares the states (4.2).
3. Channel is ideal (no noise).
4. If Eve is on: intercept-resend (4.4).
5. Bob picks `n` random bases and measures (4.3).
6. **Sifting:** keep positions where Alice's basis == Bob's basis (about 50%).
7. **Test sample:** `k = round(TEST_FRACTION * n_sifted)`. If `n_sifted < MIN_SIFTED` or `k < MIN_TEST` → status `"insufficient"`, QBER = `None` (never 0), no key. Otherwise pick `k` sifted positions at random without replacement.
8. **QBER** = (test positions where Alice bit != Bob bit) / k.
9. **Decision:** `qber <= threshold` → `"accept"`, else `"abort"`.
10. **Candidate key:** only on accept. Alice's key = Alice bits at sifted positions **excluding test positions**. Bob's key likewise. Test bits are never in the key. On abort or insufficient: no key, `key_length = 0`.
11. **Simulator-only check:** `keys_match = (key_alice == key_bob)` on accept, else `None`. Always label it "simulator-only check". Real users cannot see the other side's key.

### Random number order (important for fair comparison)
Use one `rng = np.random.default_rng(seed)`. Draw in this fixed order, **always**, even if Eve is off:
1. Alice bits, 2. Alice bases, 3. Bob bases, 4. Eve bases, 5. (later) test sample.
So the same seed gives the same Alice and Bob choices in both modes, which makes the two modes directly comparable.

### Seed handling
- If the user leaves the seed empty, generate one (e.g. `int(np.random.SeedSequence().entropy % 2**31)`), **use it, and display it** so the run can be reproduced.
- Aer seeds: use `seed` for the first batch and `seed + 1_000_000` for Eve's second batch.

---

## 6. `bb84.py` public functions

Keep them small and commented.

```text
prepare(qc, bit, basis)                      # rule 4.2, modifies circuit
measure(qc, basis)                           # rule 4.3, modifies circuit
run_batch(bits, prep_bases, meas_bases, seed)-> np.ndarray of ints (0/1), via Aer
analyze(alice_bits, alice_bases, bob_bits, bob_bases, rng, threshold)
                                             # PURE NumPy. Sifting, test sample,
                                             # QBER, decision, key. No Qiskit here.
run_bb84(n, with_eve, seed, threshold=DEFAULT_THRESHOLD) -> dict
build_table(result) -> pandas.DataFrame      # for the UI
```

### Result dict (returned by `run_bb84`)

| Key | Meaning |
|---|---|
| `n_qubits`, `with_eve`, `seed`, `threshold` | inputs actually used |
| `alice_bits`, `alice_bases`, `bob_bases`, `bob_bits` | arrays |
| `eve_bases`, `eve_bits` | arrays, or `None` when Eve is off |
| `sifted_idx`, `test_idx` | index arrays |
| `n_sifted`, `n_test`, `n_errors` | ints |
| `qber` | float 0–1, or `None` if insufficient |
| `status` | `"accept"`, `"abort"`, or `"insufficient"` |
| `key_alice`, `key_bob` | arrays, or `None` |
| `key_length` | int (0 if no key) |
| `keys_match` | bool, or `None` |

### Table columns (`build_table`)
`Index`, `Alice bit`, `Alice basis`, `Eve basis` and `Eve result` (**only if Eve was on**), `Bob basis`, `Bob result`, `Basis match` (✓ / ✗), `Bit agreement`.
**`Bit agreement` shows "-" wherever bases do not match** (a mismatch there is not an error and must not look like one). Where bases match: ✓ if bits equal, ✗ otherwise.
The table is built from the real run arrays, never hard-coded.

---

## 7. UI specification (`app.py`)

Exactly **three tabs**: `Overview`, `Simulation`, `Results & Analysis`.
Page title "QKey", wide layout off (default). Clean, minimal, light theme.

State: `st.session_state["runs"]` is a dict `{"Without Eve": result, "With Eve": result}` (latest run per mode) and `st.session_state["last_mode"]`. Run the simulation inside the Simulation tab block, before the Results tab block executes, so Tab 3 sees fresh data in the same script run.

### Tab 1 — Overview (static text, keep it short)
- Title "QKey — Quantum Key Distribution Simulator" and a 2-sentence description.
- "What is BB84?" (3–4 sentences: first QKD protocol, lets two parties build a shared random key and notice if someone disturbed the quantum states).
- Three one-liners: **Alice** prepares and sends; **Bob** measures; **Eve** (optional) intercepts, measures, and resends.
- Workflow as ONE text line:
  `Alice prepares states → quantum channel → (optional) Eve → Bob measures → compare bases → test sample → candidate key or abort`
- Glossary (short, beginner language): qubit, Z basis, X basis, Hadamard gate (H), measurement, QBER.
- Final line: "Open the **Simulation** tab to run it."
- No textbook-length content.

### Tab 2 — Simulation
Controls:
- Number of qubits: selectbox `100, 500, 1000`, default **500**.
- Mode: radio `Without Eve` / `With Eve`, default Without Eve.
- Optional seed: text/number input, empty = random (show the seed used after the run).
- Threshold: number input, default 11%, label "QBER threshold (illustrative, not a universal security limit)".
- One button: **Run BB84 Simulation**. Show `st.spinner` while running.

After a run, show the 8 stages as plain text with REAL numbers from the run:
1. Alice generated N random bits and bases.
2. Alice encoded them into quantum states.
3. States passed through the (ideal) quantum channel.
4. Eve intercepted, measured, and resent all N qubits (or: Eve not present).
5. Bob chose random bases and measured.
6. Bases compared: M positions matched (sifted bits).
7. K sifted bits disclosed as a random test sample.
8. Test bits removed. Outcome: candidate key of L bits / aborted / insufficient sample.

Then the data table: selectbox "Rows to show": `20, 50, 100, All` (default 20). Use `st.dataframe(..., hide_index=True)`.
Optional (nice to have, skip if short on time): an expander "Example circuit" showing one qubit's circuit as text drawing.

### Tab 3 — Results & Analysis
If no run exists: `st.info("Run a simulation first in the Simulation tab.")` and stop.

Otherwise for the latest run show:
- `st.metric` row(s): Total qubits sent · Sifted bits (matching bases) · Test sample size · Test errors · QBER (`"Insufficient sample"` if `None`, never 0) · Candidate key length (`"—"` if none).
- One status box:
  - accept → `st.success`: "QBER (X%) did not exceed the illustrative threshold (T%). A candidate key of L bits is retained for this simulation."
  - abort → `st.error`: "QBER (X%) exceeded the illustrative threshold (T%). The run is aborted and no key is kept."
  - insufficient → `st.warning`: "Insufficient sample: too few sifted or test bits to estimate QBER reliably. No key is produced."
- If accepted, a small line: "Simulator-only check: Alice's and Bob's candidate keys match: Yes/No."
- Chart 1 (always, when sample is sufficient): `st.bar_chart` of test-sample bits, "Matching" vs "Differing".
- Chart 2 (only when BOTH modes have been run): `st.bar_chart` of QBER (%) for "Without Eve" vs "With Eve". Caption: "With intercept-resend, QBER among sifted bits is about 25% on average; small samples fluctuate."
- "Notes" box (always shown, short) with the careful wording in section 8.
- Optional (only if time): `st.download_button` for the table as CSV.

---

## 8. Required careful wording (use these ideas on screen and in README)

- QBER is an **estimate from a disclosed sample**, not proof of anything.
- A high QBER can mean eavesdropping **or** noise or implementation errors. It does not prove Eve is present.
- A low QBER does **not** prove the channel is secure.
- The 11% threshold is **illustrative**, not universally valid.
- The final output is a **candidate key**, not a production-secure key.
- Real QKD also needs an **authenticated classical channel**, **error correction**, and **privacy amplification**. This simulator has none of these.
- The expected ~25% QBER under intercept-resend is an average over many bits. A small sample can differ a lot.
- Never write "Eve detected" or "secure key". Write "possible disturbance" and "candidate key".

---

## 9. Tests (`test_bb84.py`, pytest, fixed seeds so they never flake)

1. **Preparation and measurement:** for all 4 (bit, basis) combos, measuring in the same basis gives back the bit every time (200 circuits each).
2. **Wrong basis is random:** prepare in X, measure in Z, 1000 circuits: share of ones between 0.40 and 0.60 (this also proves circuits are not all sharing one seed).
3. **No Eve, 500 qubits:** every sifted bit agrees, `qber == 0.0`, status `accept`.
4. **With Eve, 2000 qubits:** error rate over ALL sifted bits (use `sifted_idx`) between 0.20 and 0.30.
5. **Empty/small sample:** `analyze` on hand-made data with fewer than 40 sifted bits returns `qber is None`, status `insufficient`, `key_length == 0`.
6. **Test bits removed:** on an accepted run, `key_length == n_sifted - n_test` and key positions never overlap `test_idx`.
7. **Threshold logic:** hand-made data where Bob equals Alice on all sifted bits → accept; where Bob differs on all sifted bits → abort and `key_alice is None`.
8. **Reproducibility:** same seed gives identical arrays; a different seed gives different arrays.
9. **Eve really resends her own result:** with Eve on, `eve_bits` are not identical to `alice_bits` (they differ on roughly 25% of positions overall).

---

## 10. Expected behavior (use to sanity-check the finished app)

| Setting | Sifted | Test sample | QBER | Outcome |
|---|---|---|---|---|
| 500 qubits, Without Eve | ~250 | ~62 | exactly 0% | Accept, key ~188 bits |
| 500 qubits, With Eve | ~250 | ~62 | ~25% (roughly 15–35%) | Abort (wrongly accepts in under 1% of runs) |
| 1000 qubits, With Eve | ~500 | ~125 | ~25% | Abort |
| 100 qubits, With Eve | ~50 | ~12 | ~25% but very noisy | Accepts about 1 run in 6 (small-sample luck). Good to explain in the report. |
| 100 qubits, Without Eve | ~50 | ~12 | exactly 0% | Accept |

If the numbers are far from this, something is wrong.

---

## 11. Definition of done

- [ ] `pytest` passes, all tests.
- [ ] `streamlit run app.py` starts with no errors.
- [ ] Table values come from the actual run (change the seed → table changes).
- [ ] Both modes behave as in section 10.
- [ ] Insufficient sample shows a message, never "0%".
- [ ] No forbidden features (section 1), no extra files.
- [ ] README explains install, run, test, and limitations in under one page.
