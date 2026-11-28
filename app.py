"""app.py — Streamlit UI for QKey (BB84 Quantum Key Distribution Simulator).

Strictly UI only; all quantum and protocol logic is imported from bb84.py.
"""

import streamlit as st
import pandas as pd
from bb84 import DEFAULT_THRESHOLD, build_table, run_bb84

# Page configuration
st.set_page_config(page_title="QKey", layout="centered")

# Initialize session state
st.session_state.setdefault("runs", {})
st.session_state.setdefault("last_mode", None)

tab_overview, tab_sim, tab_results = st.tabs(["Overview", "Simulation", "Results & Analysis"])

# ==============================================================================
# Tab 1: Overview
# ==============================================================================
with tab_overview:
    st.header("QKey — Quantum Key Distribution Simulator")
    st.write(
        "QKey is an educational simulator for the BB84 quantum key distribution protocol. "
        "It demonstrates how quantum state preparation and measurement allow two parties "
        "to establish a shared candidate key and identify possible disturbance caused by eavesdropping."
    )

    st.subheader("What is BB84?")
    st.write(
        "Developed by Charles Bennett and Gilles Brassard in 1984, BB84 was the first quantum key distribution protocol. "
        "It enables two parties to establish a shared random candidate key over an insecure quantum channel. "
        "Because measuring unknown quantum states irreversibly disturbs them, any intercept-resend attempt introduces detectable errors."
    )

    st.subheader("Key Roles")
    st.markdown("- **Alice**: Prepares and sends single qubits in randomly chosen bases.")
    st.markdown("- **Bob**: Measures incoming qubits in independently chosen random bases.")
    st.markdown("- **Eve** *(optional)*: Intercepts qubits, measures them in her own random bases, and resends newly prepared qubits to Bob.")

    st.subheader("Workflow")
    st.code("Alice prepares states → quantum channel → (optional) Eve → Bob measures → compare bases → test sample → candidate key or abort")

    st.subheader("Glossary")
    st.markdown("- **Qubit**: The fundamental quantum information unit, simulated here on a single-qubit register.")
    st.markdown("- **Z basis**: The computational basis ({|0⟩, |1⟩}).")
    st.markdown("- **X basis**: The diagonal basis (|+⟩, |−⟩).")
    st.markdown("- **Hadamard gate (H)**: Quantum gate that transforms between the Z and X bases.")
    st.markdown("- **Measurement**: Reading a qubit in a chosen basis, collapsing its superposition into a definite classical bit.")
    st.markdown("- **QBER**: Quantum Bit Error Rate, estimated by comparing a disclosed random sample of sifted bits.")

    st.info("Open the **Simulation** tab to run it.")

# ==============================================================================
# Tab 2: Simulation
# ==============================================================================
with tab_sim:
    st.header("Run BB84 Simulation")

    n_qubits = st.selectbox("Number of qubits", [100, 500, 1000], index=1)
    mode = st.radio("Mode", ["Without Eve", "With Eve"], index=0)

    seed_input = st.text_input("Optional seed (leave empty for random)", value="")
    parsed_seed = None
    if seed_input.strip():
        try:
            parsed_seed = int(seed_input.strip())
            if parsed_seed < 0:
                st.error("Seed must be a non-negative integer.")
                parsed_seed = None
        except ValueError:
            st.error("Invalid seed: please enter an integer.")
            parsed_seed = None

    threshold_pct = st.number_input(
        "QBER threshold (%) (illustrative, not a universal security limit)",
        min_value=0.0,
        max_value=100.0,
        value=float(DEFAULT_THRESHOLD * 100.0),
        step=1.0,
    )
    threshold_fraction = threshold_pct / 100.0

    if st.button("Run BB84 Simulation"):
        with st.spinner("Running quantum simulation on AerSimulator..."):
            with_eve_flag = (mode == "With Eve")
            res = run_bb84(
                n=n_qubits,
                with_eve=with_eve_flag,
                seed=parsed_seed,
                threshold=threshold_fraction,
            )
            st.session_state["runs"][mode] = res
            st.session_state["last_mode"] = mode

    # Display results if available
    active_run = st.session_state["runs"].get(mode) or (
        st.session_state["runs"].get(st.session_state["last_mode"])
        if st.session_state["last_mode"]
        else None
    )

    if active_run is not None:
        st.caption(f"Run completed using seed: **{active_run['seed']}**")
        st.subheader("Protocol Stages")

        n_val = active_run["n_qubits"]
        n_sift = active_run["n_sifted"]
        n_tst = active_run["n_test"]
        status_val = active_run["status"]
        k_len = active_run["key_length"]
        has_eve = active_run["with_eve"]

        st.markdown(f"1. Alice generated {n_val} random bits and bases.")
        st.markdown(f"2. Alice encoded them into quantum states.")
        st.markdown(f"3. States passed through the (ideal) quantum channel.")
        if has_eve:
            st.markdown(f"4. Eve intercepted, measured, and resent all {n_val} qubits.")
        else:
            st.markdown("4. Eve not present on the quantum channel.")
        st.markdown(f"5. Bob chose random bases and measured.")
        st.markdown(f"6. Bases compared: {n_sift} positions matched (sifted bits).")

        if status_val == "insufficient":
            st.markdown("7. Sifted sample was too small (< 40 sifted bits or < 10 test bits); no test sample disclosed.")
            st.markdown("8. Outcome: insufficient sample. No candidate key retained.")
        else:
            st.markdown(f"7. {n_tst} sifted bits disclosed as a random test sample.")
            if status_val == "accept":
                st.markdown(f"8. Test bits removed. Outcome: candidate key of {k_len} bits retained.")
            else:
                st.markdown("8. Test bits removed. Outcome: aborted due to high disturbance. No candidate key retained.")

        st.subheader("Data Transmission Table")
        rows_choice = st.selectbox("Rows to show", [20, 50, 100, "All"], index=0)
        table_df = build_table(active_run)
        if rows_choice != "All":
            table_df = table_df.head(int(rows_choice))
        st.dataframe(table_df, hide_index=True)

# ==============================================================================
# Tab 3: Results & Analysis
# ==============================================================================
with tab_results:
    st.header("Results & Analysis")

    last_mode = st.session_state["last_mode"]
    if not last_mode or last_mode not in st.session_state["runs"]:
        st.info("Run a simulation first in the Simulation tab.")
    else:
        run = st.session_state["runs"][last_mode]

        # Metric cards
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Qubits Sent", run["n_qubits"])
        col1.metric("Sifted Bits (Matching Bases)", run["n_sifted"])

        if run["status"] == "insufficient":
            col2.metric("Test Sample Size", "—")
            col2.metric("Test Errors", "—")
            col3.metric("QBER", "Insufficient sample")
            col3.metric("Candidate Key Length", "—")
        else:
            col2.metric("Test Sample Size", run["n_test"])
            col2.metric("Test Errors", run["n_errors"])
            qber_display = f"{run['qber'] * 100.0:.1f}%"
            col3.metric("QBER", qber_display)
            key_len_disp = str(run["key_length"]) if run["status"] == "accept" else "—"
            col3.metric("Candidate Key Length", key_len_disp)

        # Status Box
        st.subheader("Protocol Decision")
        qber_pct_str = f"{run['qber'] * 100.0:.1f}%" if run["qber"] is not None else "N/A"
        thresh_pct_str = f"{run['threshold'] * 100.0:.1f}%"

        if run["status"] == "accept":
            st.success(
                f"QBER ({qber_pct_str}) did not exceed the illustrative threshold ({thresh_pct_str}). "
                f"A candidate key of {run['key_length']} bits is retained for this simulation."
            )
            keys_match_str = "Yes" if run["keys_match"] else "No"
            st.caption(f"Simulator-only check: Alice's and Bob's candidate keys match: {keys_match_str}.")
        elif run["status"] == "abort":
            st.error(
                f"QBER ({qber_pct_str}) exceeded the illustrative threshold ({thresh_pct_str}). "
                "The run is aborted and no key is kept."
            )
        else:
            st.warning(
                "Insufficient sample: too few sifted or test bits to estimate QBER reliably. "
                "No key is produced."
            )

        # Chart 1: Test sample comparison
        if run["status"] != "insufficient":
            st.subheader("Chart 1: Test Sample Bit Comparison")
            matching_count = run["n_test"] - run["n_errors"]
            differing_count = run["n_errors"]
            chart1_df = pd.DataFrame(
                {"Count": [matching_count, differing_count]},
                index=["Matching", "Differing"],
            )
            st.bar_chart(chart1_df)

        # Chart 2: Comparative analysis if both modes have been run
        runs_dict = st.session_state["runs"]
        if "Without Eve" in runs_dict and "With Eve" in runs_dict:
            run_no_eve = runs_dict["Without Eve"]
            run_eve = runs_dict["With Eve"]

            if run_no_eve["qber"] is not None and run_eve["qber"] is not None:
                st.subheader("Chart 2: Mode Comparison — QBER (%)")
                chart2_df = pd.DataFrame(
                    {
                        "QBER (%)": [
                            run_no_eve["qber"] * 100.0,
                            run_eve["qber"] * 100.0,
                        ]
                    },
                    index=["Without Eve", "With Eve"],
                )
                st.bar_chart(chart2_df)
                st.caption(
                    "With intercept-resend, QBER among sifted bits is about 25% on average; small samples fluctuate."
                )

        # Required careful wording notes
        st.subheader("Important Technical Notes")
        st.info(
            "- **Sample estimate**: QBER is an estimate derived from a disclosed sample, not a confirmation of channel security.\n"
            "- **Disturbance origin**: A high QBER indicates disturbance, which can arise from eavesdropping, channel noise, or implementation imperfections. It does not uniquely identify an eavesdropper.\n"
            "- **Channel security**: A low QBER does not certify an undisturbed channel.\n"
            "- **Illustrative threshold**: The 11% threshold is an illustrative benchmark, not a universally valid security boundary.\n"
            "- **Candidate key**: The final output is an unamplified candidate key, not a production-grade key.\n"
            "- **Full protocol requirements**: Production QKD requires an authenticated classical channel, information reconciliation (error correction), and privacy amplification. This classroom simulation does not include these stages.\n"
            "- **Sample fluctuations**: Under intercept-resend, the expected ~25% QBER is an asymptotic average; small samples fluctuate due to statistical variance."
        )
