"""app.py — Unified Modern Quantum Optics Dashboard for QKey (BB84).

Implements a single, cohesive Bootstrap/Tailwind-inspired visual design system across
the entire application with live reactive charts, structured metric cards, and
consistent component hierarchy.
"""

import streamlit as st
import pandas as pd
from bb84 import (
    DEFAULT_THRESHOLD,
    MAX_SEED,
    build_table,
    get_qubit_circuit,
    get_state_symbol,
    run_bb84,
)

# Page configuration
st.set_page_config(
    page_title="QKey — Quantum Optics Laboratory",
    page_icon=":material/science:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize Session State
st.session_state.setdefault("runs", {})
st.session_state.setdefault("last_mode", None)

# Unified Cohesive Design Tokens & Global CSS
st.html(
    """
    <style>
    /* Cohesive Modern Theme Architecture */
    :root {
        --primary-blue: #2563EB;
        --primary-hover: #1D4ED8;
        --accent-cyan: #06B6D4;
        --success-emerald: #10B981;
        --danger-rose: #F43F5E;
        --card-bg: #FFFFFF;
        --border-subtle: #E2E8F0;
        --text-main: #0F172A;
        --text-muted: #64748B;
    }

    /* Unified Card Hierarchy */
    .unified-card {
        background: var(--card-bg);
        border: 1px solid var(--border-subtle);
        border-radius: 10px;
        padding: 1.25rem;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05);
    }
    .unified-card-header {
        font-size: 0.95rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: var(--text-muted);
        margin-bottom: 0.75rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* Live Badge Tokens */
    .live-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: #EFF6FF;
        color: var(--primary-blue);
        border: 1px solid #BFDBFE;
        padding: 3px 10px;
        border-radius: 9999px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .live-pill-success {
        background: #ECFDF5;
        color: var(--success-emerald);
        border-color: #A7F3D0;
    }
    .live-pill-danger {
        background: #FFF1F2;
        color: var(--danger-rose);
        border-color: #FECDD3;
    }

    /* Monospace Distillation Terminal */
    .key-terminal {
        background: #0F172A;
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 14px;
        font-family: 'Courier New', Courier, monospace;
        font-size: 0.9rem;
        color: #38BDF8;
        word-break: break-all;
        line-height: 1.6;
    }
    .key-terminal-bob {
        color: #34D399;
    }
    </style>
    """
)

# Unified Hero Header
with st.container(border=True):
    col_h1, col_h2 = st.columns([3, 1], vertical_alignment="center")
    with col_h1:
        st.title("QKey // Quantum Optics Bench")
        st.caption("Single-Photon BB84 Quantum Key Distribution Protocol Simulator powered by **Qiskit AerSimulator**.")
    with col_h2:
        with st.container(horizontal=True):
            st.badge("AerSimulator", icon=":material/bolt:")
            st.badge("BB84 Protocol", icon=":material/verified_user:")

# Unified Navigation Tabs
tab_console, tab_inspector, tab_analytics, tab_theory = st.tabs(
    [
        ":material/tune: Control Console",
        ":material/biotech: Photonic Path & Circuit Inspector",
        ":material/speed: Telemetry & Disturbance Analytics",
        ":material/menu_book: Physics & Protocol Theory",
    ]
)

# ==============================================================================
# TAB 1: Control Console & Transmission
# ==============================================================================
with tab_console:
    col_params, col_stream = st.columns([1, 2], gap="large")

    with col_params:
        with st.container(border=True):
            st.subheader("Transmission Parameters", anchor=False)

            n_qubits = st.segmented_control(
                "Photon Pulse Count (N)",
                options=[100, 500, 1000],
                default=500,
                help="Total single-photon pulses transmitted from Alice to Bob.",
            ) or 500

            mode_label = st.segmented_control(
                "Optical Line Status",
                options=["Without Eve (Clean Line)", "With Eve (Intercept-Resend)"],
                default="Without Eve (Clean Line)",
                help="Choose whether Eve intercepts and resends photons along the channel.",
            ) or "Without Eve (Clean Line)"

            is_eve = "With Eve" in mode_label
            mode_key = "With Eve" if is_eve else "Without Eve"

            col_sub1, col_sub2 = st.columns(2)
            seed_valid = True
            parsed_seed = None

            with col_sub1:
                seed_str = st.text_input("Quantum Seed", value="", placeholder="Leave blank for random")
                if seed_str.strip():
                    try:
                        val = int(seed_str.strip())
                        if val < 0 or val > MAX_SEED:
                            st.error(f"Seed must be 0 to {MAX_SEED}.", icon=":material/error:")
                            seed_valid = False
                        else:
                            parsed_seed = val
                    except ValueError:
                        st.error("Invalid integer seed.", icon=":material/error:")
                        seed_valid = False

            with col_sub2:
                thresh_pct = st.number_input(
                    "QBER Limit (%)",
                    min_value=1.0,
                    max_value=35.0,
                    value=float(DEFAULT_THRESHOLD * 100.0),
                    step=1.0,
                    help="Illustrative threshold: maximum allowed error rate on disclosed test bits before aborting.",
                )
            thresh_fraction = thresh_pct / 100.0

            emit_btn = st.button(
                "⚡ EMIT PHOTON PULSES (RUN BB84)",
                type="primary",
                icon=":material/bolt:",
                width="stretch",
            )

            if emit_btn:
                if not seed_valid:
                    st.error("Please enter a valid seed before running.", icon=":material/warning:")
                else:
                    with st.spinner("Simulating quantum transmission on AerSimulator..."):
                        res = run_bb84(
                            n=int(n_qubits),
                            with_eve=is_eve,
                            seed=parsed_seed,
                            threshold=thresh_fraction,
                        )
                        st.session_state["runs"][mode_key] = res
                        st.session_state["last_mode"] = mode_key

        with st.container(border=True):
            st.markdown("#### 📐 Key Distillation Pipeline")
            st.latex(r"N \text{ (Emitted)} \xrightarrow{\text{Sifting}} M \text{ (Matched)} \xrightarrow{- K \text{ (Disclosed)}} L \text{ (Candidate Key)} = M - K")
            st.caption(
                "- **Sifting**: Filters out uncorrelated bases ($\sim 50\%$ match rate).\n"
                "- **Test Sample**: Discloses 25% of sifted bits to estimate channel disturbance.\n"
                "- **Candidate Key**: Built exclusively from undisclosed sifted bits."
            )

    with col_stream:
        active_run = st.session_state["runs"].get(mode_key) or (
            st.session_state["runs"].get(st.session_state["last_mode"])
            if st.session_state["last_mode"]
            else None
        )

        if active_run is None:
            st.info(
                "Select parameters and click **EMIT PHOTON PULSES** to launch live simulation.",
                icon=":material/info:",
            )
        else:
            cur_mode = "With Eve" if active_run["with_eve"] else "Without Eve"
            run_thresh_pct = active_run["threshold"] * 100.0

            # Live Run Summary
            with st.container(border=True):
                st.subheader(f"Optical Transmission Flow: {cur_mode}", anchor=False)
                st.caption(f"Simulator Seed: `{active_run['seed']}` | Pulses: `{active_run['n_qubits']}` | Tested Threshold: `{run_thresh_pct:.1f}%`")

                n_val = active_run["n_qubits"]
                n_sift = active_run["n_sifted"]
                n_tst = active_run["n_test"]
                status_val = active_run["status"]
                k_len = active_run["key_length"]
                has_eve = active_run["with_eve"]

                st.markdown(
                    f"1. **Alice State Preparation**: Generated `{n_val}` random bits and encoded them into physical quantum states ($|0\\rangle, |1\\rangle, |+\\rangle, |-\\rangle$).\n"
                    f"2. **Channel Transit**: "
                    + (
                        f"**Eve intercepted** all `{n_val}` qubits, collapsed states in random bases, and resent new states.\n"
                        if has_eve
                        else "Photons traversed an ideal undisturbed channel.\n"
                    )
                    + f"3. **Bob Measurement**: Bob measured all qubits in independent random bases.\n"
                    f"4. **Basis Sifting**: Public basis comparison revealed **`{n_sift}` matching bases** (~{(n_sift/n_val)*100:.1f}% sifting rate).\n"
                )

                if status_val == "insufficient":
                    st.warning("Sample too small (< 40 sifted bits or < 10 test bits); protocol aborted.", icon=":material/warning:")
                else:
                    st.markdown(f"5. **Parameter Estimation**: Disclosed `{n_tst}` random sifted bits (~25%) to measure QBER.")
                    if status_val == "accept":
                        st.success(
                            f"6. **Protocol Accepted**: Measured QBER did not exceed {run_thresh_pct:.1f}%. A candidate key of **{k_len} bits** is retained.",
                            icon=":material/check_circle:",
                        )
                    else:
                        st.error(
                            f"6. **Protocol Aborted**: Measured QBER exceeded {run_thresh_pct:.1f}%. High disturbance detected; candidate key discarded.",
                            icon=":material/cancel:",
                        )

            # Live Sifting & Yield Breakdown Graph
            with st.container(border=True):
                st.markdown("#### 📊 Live Photon Sifting & Key Yield Funnel")
                funnel_data = pd.DataFrame(
                    {
                        "Bits": [n_val, n_sift, n_tst, k_len if status_val == "accept" else 0],
                    },
                    index=["1. Total Emitted", "2. Sifted (Bases Matched)", "3. Disclosed Test Bits", "4. Candidate Key Retained"],
                )
                st.bar_chart(funnel_data, color="#2563EB", alt="Live sifting and key yield breakdown")

            # Telemetry Table Studio
            with st.container(border=True):
                st.subheader("Quantum Bit Telemetry Table", anchor=False)
                f1, f2 = st.columns([3, 1], vertical_alignment="bottom")
                with f1:
                    filter_choice = st.segmented_control(
                        "Filter telemetry stream",
                        options=["All Pulses", "Sifted Bits", "Candidate Key Bits", "Disclosed Test Bits", "Disturbed Pulses"],
                        default="All Pulses",
                    ) or "All Pulses"
                with f2:
                    rows_choice = st.segmented_control("Rows", options=[20, 50, 100, "All"], default=20) or 20

                raw_df = build_table(active_run)

                if filter_choice == "Sifted Bits":
                    display_filtered_df = raw_df[raw_df["Basis match"] == "✓"]
                elif filter_choice == "Candidate Key Bits":
                    display_filtered_df = raw_df[raw_df["Protocol Role"].str.contains("Candidate Key", na=False)]
                elif filter_choice == "Disclosed Test Bits":
                    display_filtered_df = raw_df[raw_df["Protocol Role"].str.contains("Disclosed Test", na=False)]
                elif filter_choice == "Disturbed Pulses":
                    display_filtered_df = raw_df[raw_df["Bit agreement"] == "✗"]
                else:
                    display_filtered_df = raw_df

                final_df = display_filtered_df if rows_choice == "All" else display_filtered_df.head(int(rows_choice))
                st.dataframe(
                    final_df,
                    width="stretch",
                    hide_index=True,
                    alt="Quantum transmission telemetry table",
                )

                col_dl1, col_dl2 = st.columns(2)
                with col_dl1:
                    full_csv = raw_df.to_csv(index=False).encode("utf-8")
                    st.download_button(
                        label="Download Full Transmission Log (CSV)",
                        data=full_csv,
                        file_name=f"full_telemetry_{cur_mode.lower().replace(' ', '_')}_seed{active_run['seed']}.csv",
                        mime="text/csv",
                        icon=":material/download:",
                    )
                with col_dl2:
                    if filter_choice != "All Pulses":
                        filtered_csv = display_filtered_df.to_csv(index=False).encode("utf-8")
                        st.download_button(
                            label=f"Download Filtered Log ({len(display_filtered_df)} rows)",
                            data=filtered_csv,
                            file_name=f"filtered_{filter_choice.lower().replace(' ', '_')}_seed{active_run['seed']}.csv",
                            mime="text/csv",
                        )

# ==============================================================================
# TAB 2: Photonic Path & Circuit Inspector
# ==============================================================================
with tab_inspector:
    st.subheader("Single-Qubit State & Circuit Inspector", anchor=False)
    st.caption("Inspect individual photon state transitions and the underlying single-qubit Qiskit circuits.")

    last_mode = st.session_state["last_mode"]
    if not last_mode or last_mode not in st.session_state["runs"]:
        st.info("Execute a simulation in the Control Console first to inspect circuits.", icon=":material/info:")
    else:
        run_data = st.session_state["runs"][last_mode]
        n_total = run_data["n_qubits"]

        col_qsel, col_qvis = st.columns([1, 2], gap="medium")
        with col_qsel:
            with st.container(border=True):
                raw_idx = st.number_input(
                    f"Select Qubit Index (0 to {n_total - 1}):",
                    min_value=0,
                    max_value=n_total - 1,
                    value=0,
                    step=1,
                )
                qubit_idx = min(int(raw_idx), n_total - 1)

                a_bit = int(run_data["alice_bits"][qubit_idx])
                a_basis = int(run_data["alice_bases"][qubit_idx])
                b_bit = int(run_data["bob_bits"][qubit_idx])
                b_basis = int(run_data["bob_bases"][qubit_idx])
                has_eve = run_data["with_eve"]

                e_basis = int(run_data["eve_bases"][qubit_idx]) if has_eve else None
                e_bit = int(run_data["eve_bits"][qubit_idx]) if has_eve else None

                a_state = get_state_symbol(a_bit, a_basis)
                is_sifted = (a_basis == b_basis)

                st.markdown(f"**Prepared State:** `{a_state}`")
                st.markdown(f"**Basis Matching Status:** `{'✓ Sifted' if is_sifted else '✗ Discarded'}`")

                polarization_map = {
                    (0, 0): "Horizontal (|0⟩)",
                    (1, 0): "Vertical (|1⟩)",
                    (0, 1): "Diagonal (|+⟩)",
                    (1, 1): "Anti-Diagonal (|−⟩)",
                }
                st.markdown(f"**Polarization Vector:** `{polarization_map.get((a_bit, a_basis))}`")

        with col_qvis:
            with st.container(border=True):
                st.markdown("#### Apparatus Telemetry")
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.metric("Alice Preparation", f"State {a_state}", f"Bit {a_bit}", border=True)
                with c2:
                    if has_eve:
                        e_state = get_state_symbol(e_bit, e_basis)
                        eve_disturbed = (a_basis != e_basis)
                        st.metric(
                            "Eve Intercept",
                            f"State {e_state}",
                            "Collapsed" if eve_disturbed else "Preserved",
                            border=True,
                        )
                    else:
                        st.metric("Quantum Channel", "Clear Fiber", "Ideal Transit", border=True)
                with c3:
                    if is_sifted:
                        bit_status = "Agreed" if a_bit == b_bit else "Disturbed"
                    else:
                        bit_status = "N/A (Basis Mismatch)"
                    st.metric("Bob Measurement", f"Bit {b_bit}", bit_status, border=True)

        # SVG Optical Path
        st.markdown("#### Optical Beamline Path")
        eve_color = "#EF4444" if has_eve else "#2563EB"
        eve_text = "Eve Intercept Tap" if has_eve else "Undisturbed Channel"
        beam_pulse = "#10B981" if (a_bit == b_bit and is_sifted) else ("#EF4444" if (is_sifted and a_bit != b_bit) else "#2563EB")

        svg_diagram = f"""
        <div style="background: rgba(13, 20, 36, 0.7); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 10px; padding: 15px; text-align: center;">
            <svg viewBox="0 0 850 160" width="100%" height="160" style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; font-size: 12px;">
                <line x1="120" y1="80" x2="720" y2="80" stroke="{beam_pulse}" stroke-width="4"/>
                
                <!-- Alice -->
                <rect x="20" y="30" width="100" height="100" rx="8" fill="#1E293B" stroke="#2563EB" stroke-width="1.5"/>
                <text x="70" y="65" fill="#38BDF8" font-weight="bold" text-anchor="middle">ALICE</text>
                <text x="70" y="85" fill="#E2E8F0" text-anchor="middle">State Prep</text>
                <text x="70" y="105" fill="#10B981" font-weight="bold" text-anchor="middle">{a_state}</text>

                <!-- Eve -->
                <rect x="360" y="25" width="120" height="110" rx="8" fill="#1E293B" stroke="{eve_color}" stroke-width="1.5"/>
                <text x="420" y="55" fill="{eve_color}" font-weight="bold" text-anchor="middle">EVE TAP</text>
                <text x="420" y="80" fill="#94A3B8" text-anchor="middle">{eve_text}</text>
                <text x="420" y="105" fill="{eve_color}" text-anchor="middle">{"Basis Mismatch Collapse" if (has_eve and a_basis != e_basis) else ("Basis Matched" if has_eve else "Passive Line")}</text>

                <!-- Bob -->
                <rect x="720" y="30" width="100" height="100" rx="8" fill="#1E293B" stroke="#10B981" stroke-width="1.5"/>
                <text x="770" y="65" fill="#10B981" font-weight="bold" text-anchor="middle">BOB</text>
                <text x="770" y="85" fill="#E2E8F0" text-anchor="middle">Detector</text>
                <text x="770" y="105" fill="#10B981" font-weight="bold" text-anchor="middle">Bit {b_bit}</text>
            </svg>
        </div>
        """
        st.html(svg_diagram)

        st.markdown("#### Qiskit Aer Circuit Representation")
        circuit_text = get_qubit_circuit(
            bit=a_bit,
            prep_basis=a_basis,
            meas_basis=b_basis,
            eve_basis=e_basis,
            eve_bit=e_bit,
        )
        st.code(circuit_text, language="text")

# ==============================================================================
# TAB 3: Telemetry & Disturbance Analytics
# ==============================================================================
with tab_analytics:
    st.subheader("Statistical Analysis & Disturbance Verification", anchor=False)

    last_mode = st.session_state["last_mode"]
    if not last_mode or last_mode not in st.session_state["runs"]:
        st.info("Execute a simulation in the Control Console to view statistical metrics.", icon=":material/info:")
    else:
        run = st.session_state["runs"][last_mode]
        run_threshold = run["threshold"]

        # Unified KPI Metrics Row
        with st.container(horizontal=True):
            st.metric("Total Qubits Sent", f"{run['n_qubits']}", border=True, height="stretch")
            sift_pct = (run["n_sifted"] / run["n_qubits"]) * 100.0
            st.metric(
                "Sifted Bits",
                f"{run['n_sifted']}",
                f"{sift_pct:.1f}% rate",
                delta_description="target ~50%",
                border=True,
                height="stretch",
            )
            qber_str = f"{run['qber']*100.0:.1f}%" if run["qber"] is not None else "Insufficient"
            st.metric("Estimated QBER", qber_str, border=True, height="stretch")
            k_len_disp = str(run["key_length"]) if run["status"] == "accept" else "—"
            st.metric("Candidate Key Length", k_len_disp, border=True, height="stretch")

        # Live Distilled Binary Key View
        if run["status"] == "accept" and run["key_alice"] is not None:
            with st.container(border=True):
                st.markdown("#### Distilled Cryptographic Candidate Key")
                alice_key_str = "".join(str(b) for b in run["key_alice"])
                bob_key_str = "".join(str(b) for b in run["key_bob"])

                formatted_alice = " ".join(alice_key_str[i : i + 4] for i in range(0, min(len(alice_key_str), 128), 4))
                formatted_bob = " ".join(bob_key_str[i : i + 4] for i in range(0, min(len(bob_key_str), 128), 4))

                ca, cb = st.columns(2)
                with ca:
                    st.caption(f"Alice Candidate Key ({len(alice_key_str)} bits total, first 128 shown):")
                    st.code(formatted_alice, language="text")
                with cb:
                    st.caption(f"Bob Candidate Key ({len(bob_key_str)} bits total, first 128 shown):")
                    st.code(formatted_bob, language="text")

                keys_match_str = "100% EXACT BIT MATCH" if run["keys_match"] else "BIT MISMATCH"
                st.caption(f"🔒 **Simulator Internal Audit:** Candidate key agreement: **{keys_match_str}**.")

        # Analytics Charts Row
        c_ch1, c_ch2 = st.columns(2)
        with c_ch1:
            with st.container(border=True):
                if run["status"] != "insufficient":
                    st.markdown("#### Test Sample Bit Agreement")
                    matching = run["n_test"] - run["n_errors"]
                    differing = run["n_errors"]
                    chart1_df = pd.DataFrame(
                        {"Count": [matching, differing]},
                        index=["Matching (Coherent)", "Differing (Disturbed)"],
                    )
                    st.bar_chart(chart1_df, color="#10B981", alt="Test sample matching versus differing photons")
                    st.caption(f"Tested {run['n_test']} disclosed bits. Errors: {differing} ({run['qber']*100.0:.1f}%).")

        with c_ch2:
            with st.container(border=True):
                runs_dict = st.session_state["runs"]
                if "Without Eve" in runs_dict and "With Eve" in runs_dict:
                    r_no = runs_dict["Without Eve"]
                    r_eve = runs_dict["With Eve"]
                    if r_no["qber"] is not None and r_eve["qber"] is not None:
                        st.markdown("#### Comparative Channel Disturbance (QBER %)")
                        chart2_df = pd.DataFrame(
                            {"QBER (%)": [r_no["qber"] * 100.0, r_eve["qber"] * 100.0]},
                            index=["Without Eve (Clean)", "With Eve (Tapped)"],
                        )
                        st.bar_chart(chart2_df, color="#F43F5E", alt="QBER comparison between clean and tapped lines")
                        st.caption("Intercept-resend attack introduces ~25% average error rate among sifted bits.")
                else:
                    st.info("Execute both 'Without Eve' and 'With Eve' to activate comparative disturbance telemetry.", icon=":material/lightbulb:")

        # Notes & Limitations
        with st.container(border=True):
            st.markdown("#### Technical Notes & Honest Framing")
            st.caption(
                "- **Sample estimate**: QBER is an estimate derived from a disclosed sample, not a confirmation of channel security.\n"
                "- **Disturbance origin**: A high QBER indicates disturbance, which can arise from eavesdropping, channel noise, or implementation imperfections. It does not uniquely identify an eavesdropper.\n"
                "- **Channel security**: A low QBER does not certify an undisturbed channel.\n"
                "- **Illustrative threshold**: The 11% threshold is an illustrative benchmark, not a universally valid security boundary.\n"
                "- **Candidate key**: The final output is an unamplified candidate key, not a production-grade key.\n"
                "- **Full protocol requirements**: Production QKD requires an authenticated classical channel, information reconciliation (error correction), and privacy amplification. This classroom simulation does not include these stages.\n"
                "- **Sample fluctuations**: Under intercept-resend, the expected ~25% QBER is an asymptotic average; small samples fluctuate due to statistical variance."
            )

# ==============================================================================
# TAB 4: Physics & Protocol Theory
# ==============================================================================
with tab_theory:
    with st.container(border=True):
        st.subheader("Fundamental Quantum Principles of BB84", anchor=False)
        st.write(
            "The BB84 protocol was formulated by Charles Bennett and Gilles Brassard in 1984. Unlike classical cryptography, which relies on "
            "computational complexity assumptions, BB84 derives security from the fundamental postulates of quantum mechanics."
        )

    t_c1, t_c2 = st.columns(2)
    with t_c1:
        with st.container(border=True):
            st.markdown("#### 1. The No-Cloning Theorem (Wootters & Zurek, 1982)")
            st.write(
                "An unknown quantum state $|\\psi\\rangle$ cannot be cloned into an identical copy. Eve cannot intercept a flying photon, "
                "duplicate its state, keep one, and forward the other to Bob without disturbing the original."
            )

    with t_c2:
        with st.container(border=True):
            st.markdown("#### 2. Mutually Unbiased Bases (MUB)")
            st.write(
                "The computational basis $Z$ ({|0⟩, |1⟩}) and diagonal basis $X$ ({|+⟩, |−⟩}) are **mutually unbiased**. "
                "Measuring a state prepared in basis $Z$ using basis $X$ yields a completely random outcome ($50\\%$ probability for each outcome), "
                "irrevocably erasing the encoded information."
            )

    with st.container(border=True):
        st.markdown("#### Mathematical Proof: The 25% Intercept-Resend Disturbance")
        st.markdown(
            """
            Under an intercept-resend attack:
            1. Alice prepares a photon in a random basis $A \\in \\{Z, X\\}$.
            2. Eve measures in an independently chosen basis $E \\in \\{Z, X\\}$. Thus $P(E = A) = 0.5$ and $P(E \\neq A) = 0.5$.
            3. When $E = A$ (probability $0.5$): Eve measures Alice's exact bit and resends it. When Bob measures in Alice's basis $A$, he observes $0\\%$ error.
            4. When $E \\neq A$ (probability $0.5$): Eve projects the state into the conjugate basis. When Bob subsequently measures in Alice's basis $A$, quantum superposition collapse yields an equal probability of measuring $0$ or $1$, introducing an error rate of $50\\%$.

            $$\\text{Total Error Rate (QBER)} = (0.50 \\times 0\\%) + (0.50 \\times 50\\%) = 25\\%$$

            This 25% disturbance is an intrinsic physical signature of projective quantum measurement collapse!
            """
        )
