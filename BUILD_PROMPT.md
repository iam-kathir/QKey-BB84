# BUILD_PROMPT.md — How to build QKey with Antigravity

**How to use this file**
1. Put `APPLICATION.md` and this file in an empty project folder named `QKey-BB84`.
2. Open the folder in Antigravity.
3. Paste **Stage 0**, then wait for it to finish. Then Stage 1, and so on. **One stage at a time.** Do not paste everything at once.
4. After each stage, do the "Your check" step. Only move on if it passes.

Why stages? Small steps give fewer bugs, and the science engine gets proven correct before any UI exists.

---

## Stage 0 — Rules for the agent (paste once, first)

```text
You are building a small educational app called QKey (BB84 quantum key distribution simulator) for two beginner students with a very tight deadline.

Read APPLICATION.md fully and carefully. It is the single source of truth. If anything I say later conflicts with it, APPLICATION.md wins.

Ground rules for the whole project:
- Keep it SIMPLE. Exactly the files listed in APPLICATION.md section 3. No extra files, folders, frameworks, or dependencies.
- Do NOT add features that are not in APPLICATION.md (no Plotly, no custom CSS, no database, no noise model, no animations, no extra tabs).
- Use modern Qiskit only: AerSimulator, transpile, backend.run. Never execute() or "from qiskit import Aer".
- Quantum measurement results must come from Qiskit Aer, never from a random number generator.
- Write short, readable code with simple comments. The students must be able to explain it.
- Work in stages. Do only what the current stage asks, then stop and report.

First task: do NOT write code yet. Reply with (1) a 6-line summary of what you understood, and (2) any ambiguity you found in APPLICATION.md. Then wait for Stage 1.
```

**Your check:** the summary should mention single-qubit circuits, X-before-H, Eve resending her own result, sifting, test sample removal, candidate key, 3 tabs. If it misses these, say "Re-read APPLICATION.md sections 4 and 5" and ask again.

---

## Stage 1 — Environment and engine

```text
Stage 1: environment and engine. Do NOT build app.py yet.

1. Create a virtual environment and install: qiskit, qiskit-aer, numpy, pandas, streamlit, pytest (latest versions). Then write requirements.txt with the exact installed versions of those packages (pinned with ==).
2. Create .streamlit/config.toml exactly as in APPLICATION.md section 3.
3. Create bb84.py following APPLICATION.md sections 4, 5 and 6:
   - constants, prepare(), measure(), run_batch(), analyze(), run_bb84(), build_table()
   - analyze() must be pure NumPy (no Qiskit inside it)
   - draw random numbers in the fixed order from section 5, always, even when Eve is off
   - if the seed is None, generate one and store it in the result
4. Run a quick manual smoke test (a few printed lines, not a file): run_bb84 with 500 qubits Without Eve and With Eve, seed=1, and print n_sifted, n_test, qber, status, key_length for each.

Then stop and show me the printed output and the installed versions. Do not write tests or UI yet.
```

**Your check (compare with APPLICATION.md section 10):**
- Without Eve: QBER exactly `0.0`, status `accept`, sifted around 250, key around 188.
- With Eve: QBER roughly 0.15 to 0.35, status `abort`.
- If Without Eve gives QBER above 0, something is wrong with gate order or basis handling. Paste the output to me.

---

## Stage 2 — Tests

```text
Stage 2: tests. Create test_bb84.py with the 9 tests from APPLICATION.md section 9, using fixed seeds. Run pytest.

If a test fails, decide carefully whether the CODE or the TEST is wrong, using the science rules in APPLICATION.md section 4. Never weaken or delete a test just to make it pass, and never hard-code results. Fix the real cause.

Special attention:
- Test 2 (wrong basis gives about 50/50) proves circuits in one batch do not all share the same random outcome. If it fails with suspiciously identical results, apply the fallback in APPLICATION.md section 4.6.
- Test 4 (Eve at 2000 qubits gives error rate between 0.20 and 0.30 over all sifted bits).

When all tests pass, show me the pytest summary, then stop.
```

**Your check:** all tests green. If some fail and Antigravity "fixes" by loosening ranges a lot, push back: "Explain the root cause first."

---

## Stage 3 — The app

```text
Stage 3: build app.py following APPLICATION.md sections 7 and 8 exactly.

- Exactly 3 tabs: Overview, Simulation, Results & Analysis.
- All logic comes from bb84.py. app.py only handles display and session_state.
- Store the latest run per mode in st.session_state["runs"] and run the simulation in the Simulation tab block before the Results tab block, so Tab 3 sees fresh data in the same run.
- Table: from build_table(), "Bit agreement" must show "-" where bases differ, rows selectbox 20/50/100/All (default 20).
- Results: metrics, status box (success/error/warning), chart 1, chart 2 only when both modes have been run, careful-wording notes, simulator-only keys-match line on accept.
- Insufficient sample must show "Insufficient sample", never 0%.
- Overview must be short and beginner-friendly, with the one-line workflow and glossary.
- Skip the optional extras (example circuit, CSV) for now.

Do not change bb84.py unless you find a real bug, and tell me if you do. Then run: streamlit run app.py, and check it starts without errors. Stop and tell me how to open it.
```

**Your check (5 minutes):**
1. Open the app. Three tabs only, clean look.
2. 500 qubits, Without Eve, press Run. Results tab: QBER 0%, green box, key about 188.
3. Switch to With Eve, run again. QBER around 25%, red box. Chart 2 now appears with both modes.
4. Use the same seed twice. Results should be identical. Change the seed. The table should change.
5. 100 qubits With Eve a few times. It sometimes accepts. That is expected small-sample luck.

---

## Stage 4 — Verification and polish

```text
Stage 4: verification. Do all of this and report:

1. Run pytest again and show the summary.
2. Review app.py and bb84.py against APPLICATION.md section 11 (Definition of done) and report each checkbox honestly (pass/fail).
3. Search the UI text for banned wording: "secure key", "Eve detected", "proves", "guarantee". Fix anything found. The text should say "candidate key" and "possible disturbance".
4. Confirm there are no extra files or unused imports/dependencies.
5. Write README.md (under one page): what QKey is, install steps, how to run, how to test, the limitations list from APPLICATION.md section 8, and the real expected numbers from section 10.

Do not add new features. Report anything you are unsure about.
```

---

## Optional Stage 5 — Only if you have spare time

```text
Stage 5 (optional, small): add (a) an expander "Example circuit" on the Simulation tab that shows the text drawing of one single-qubit circuit from the last run (Alice prep + Bob measure), and (b) st.download_button to export the run table as CSV on the Results tab. Keep it to about 20 lines total. Re-run pytest afterwards.
```

---

## If something breaks (paste the matching prompt)

**Import errors like "cannot import name Aer" or "execute":**
```text
This is a Qiskit version problem. Rewrite the quantum code using only: from qiskit import QuantumCircuit, transpile; from qiskit_aer import AerSimulator; backend.run(transpile(circuits, backend), shots=1, memory=True). Remove every use of execute() and qiskit.Aer.
```

**No-Eve QBER is not 0:**
```text
Without Eve, same-basis measurements must always agree. Check: (1) preparation applies X first then H, (2) X-basis measurement applies H before measure, (3) basis encoding 0=Z, 1=X is used consistently everywhere, (4) bits and bases are not misaligned between arrays. Add a tiny debug test for each of the 4 (bit, basis) combos and fix the root cause.
```

**Eve QBER far from 25%:**
```text
Check that Eve (1) picks her OWN random basis per qubit, (2) measures Alice's state in that basis, (3) prepares a NEW state from HER measured bit in HER basis, and (4) Bob measures that new state. She must never use Alice's bit or basis. QBER must be computed only over sifted test positions.
```

**All random results look identical or correlated:**
```text
Batch execution may be sharing one seed across circuits. Apply the fallback in APPLICATION.md section 4.6: group circuits by identical type and run each group with shots=group_size and memory=True, assigning shots in order, with a distinct seed per group. Then re-run the tests.
```

**Streamlit shows old data or the Results tab is empty after a run:**
```text
Make sure the run happens inside the Simulation tab block and writes to st.session_state["runs"] before the Results tab code executes in the same script run. Do not use st.rerun() unless necessary.
```

**App is slow at 1000 qubits:**
```text
Time run_bb84 at 1000 qubits. If it takes more than about 10 seconds, apply the grouping fallback in APPLICATION.md section 4.6. Do not add caching or async code.
```

**The agent keeps adding extras:**
```text
Stop. Remove everything not listed in APPLICATION.md. Re-read section 1 (not building) and section 3 (file structure), and show me the final file list.
```

---

## What to collect for your report and slides (after Stage 4)

Take screenshots with a fixed seed (for example seed 42):
1. 500 qubits Without Eve, Results tab (QBER 0%, accept).
2. 500 qubits With Eve, Results tab (QBER about 25%, abort).
3. Results tab with both modes run, so the comparison chart shows.
4. 100 qubits With Eve, run several times, to show small-sample luck.
5. The pytest all-pass output.

Report outline: problem and motivation, BB84 steps, Eve's attack and the 25% explanation, implementation (Qiskit single-qubit circuits, X-before-H, H-before-measure), results (screenshots), limitations (section 8 of APPLICATION.md), conclusion.
