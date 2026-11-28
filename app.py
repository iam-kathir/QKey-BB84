"""app.py — Enhanced Modern UI for QKey (BB84 Quantum Key Distribution Simulator).

Features an interactive quantum circuit inspector, live photon pipeline diagram,
dual-mode comparative analysis, bitstream viewer, and data filtering studio.
"""

import streamlit as st
import pandas as pd
import numpy as np
from bb84 import (
    DEFAULT_THRESHOLD,
    build_table,
    get_qubit_circuit,
    get_state_symbol,
    run_bb84,
)

# Page configuration
st.set_page_config(
    page_title="QKey — BB84 Quantum Simulator",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject modern styling
st.markdown(
    """
    <style>
    /* Global modern clean typography and background accents */
    .main-header {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 50%, #0F172A 100%);
        padding: 24px 30px;
        border-radius: 16px;
        color: #F8FAFC;
        border: 1px solid rgba(255, 255, 255, 0.08);
        margin-bottom: 24px;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
    }
    .main-header h1 {
        margin: 0;
        font-size: 2.2rem;
        font-weight: 700;
        letter-spacing: -0.5px;
        background: linear-gradient(90deg, #38BDF8, #818CF8, #C084FC);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .main-header p {
        margin: 6px 0 0 0;
        color: #94A3B8;
        font-size: 1.05rem;
    }
    .badge-bar {
        display: flex;
        gap: 10px;
        margin-top: 14px;
        flex-wrap: wrap;
    }
    .tag {
        display: inline-flex;
        align-items: center;
        background: rgba(255, 255, 255, 0.08);
        color: #E2E8F0;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.8rem;
        font-weight: 500;
        border: 1px solid rgba(255, 255, 255, 0.12);
    }
    .metric-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.08);
    }
    .metric-label {
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #64748B;
        font-weight: 600;
        margin-bottom: 4px;
    }
    .metric-value {
        font-size: 1.85rem;
        font-weight: 700;
        color: #0F172A;
    }
    .metric-sub {
        font-size: 0.8rem;
        color: #64748B;
        margin-top: 2px;
    }
    .stage-card {
        background: #F8FAFC;
        border-left: 4px solid #3B82F6;
        padding: 12px 18px;
        border-radius: 0 8px 8px 0;
        margin-bottom: 10px;
        font-size: 0.95rem;
        color: #334155;
    }
    .stage-card.eve {
        border-left-color: #EF4444;
    }
    .stage-card.success {
        border-left-color: #10B981;
    }
    .circuit-box {
        background: #0F172A;
        color: #38BDF8;
        font-family: 'Courier New', Courier, monospace;
        padding: 16px;
        border-radius: 10px;
        border: 1px solid #334155;
        overflow-x: auto;
        white-space: pre;
        font-size: 0.95rem;
    }
    .key-stream {
        background: #F1F5F9;
        font-family: 'Courier New', Courier, monospace;
        padding: 14px;
        border-radius: 8px;
        color: #0F172A;
        font-weight: 600;
        word-break: break-all;
        letter-spacing: 2px;
        border: 1px solid #CBD5E1;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Initialize Session State
st.session_state.setdefault("runs", {})
st.session_state.setdefault("last_mode", None)

# Hero Header
st.markdown(
    """
    <div class="main-header">
        <h1>🌌 QKey — Quantum Key Distribution Simulator</h1>
        <p>Interactive simulation of the BB84 protocol on <strong>Qiskit AerSimulator</strong> with eavesdropping disturbance analysis.</p>
        <div class="badge-bar">
            <span class="tag">⚡ Qiskit Aer 2.6+</span>
            <span class="tag">🔬 Single-Qubit Circuits</span>
            <span class="tag">🎯 Deterministic RNG Control</span>
            <span class="tag">🛡️ Real-Time QBER Verification</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Navigation tabs
tab_sim, tab_inspector, tab_results, tab_overview = st.tabs(
    ["🚀 Simulation Console", "🔍 Qubit & Circuit Inspector", "📊 Results & Analytics", "📖 Protocol Theory & Overview"]
)

# ==============================================================================
# Tab 1: Simulation Console
# ==============================================================================
with tab_sim:
    col_ctrl, col_display = st.columns([1, 2], gap="large")

    with col_ctrl:
        st.subheader("⚙️ Transmission Controls")

        n_qubits = st.selectbox(
            "Number of Qubits (N)",
            [100, 500, 1000],
            index=1,
            help="Total single photons generated and transmitted from Alice to Bob."
        )

        mode_choice = st.radio(
            "Quantum Channel Scenario",
            ["Without Eve (Ideal Channel)", "With Eve (Intercept-Resend)"],
            index=0,
            help="Choose whether Eve intercepts, measures, and resends every photon."
        )
        is_eve = (mode_choice == "With Eve (Intercept-Resend)")
        mode_key = "With Eve" if is_eve else "Without Eve"

        seed_raw = st.text_input(
            "Random Seed (Optional)",
            value="",
            help="Leave blank for a random run, or set an integer for reproducible results."
        )
        parsed_seed = None
        if seed_raw.strip():
            try:
                parsed_seed = int(seed_raw.strip())
                if parsed_seed < 0:
                    st.error("Seed must be non-negative.")
                    parsed_seed = None
            except ValueError:
                st.error("Invalid integer seed.")
                parsed_seed = None

        thresh_val = st.slider(
            "QBER Security Threshold (%)",
            min_value=1.0,
            max_value=35.0,
            value=float(DEFAULT_THRESHOLD * 100.0),
            step=1.0,
            help="If test sample error rate exceeds this, the channel is considered disturbed and the candidate key is aborted."
        )
        thresh_fraction = thresh_val / 100.0

        run_btn = st.button("⚡ Execute BB84 Simulation", type="primary", use_container_width=True)

        if run_btn:
            with st.spinner("Executing single-qubit quantum circuits on AerSimulator..."):
                res = run_bb84(
                    n=n_qubits,
                    with_eve=is_eve,
                    seed=parsed_seed,
                    threshold=thresh_fraction
                )
                st.session_state["runs"][mode_key] = res
                st.session_state["last_mode"] = mode_key

        st.markdown("---")
        st.markdown(
            """
            **Quick Presets:**
            - **Normal Run**: 500 qubits, Without Eve $\to$ Expected QBER: **0.0%**
            - **Attack Simulation**: 500 qubits, With Eve $\to$ Expected QBER: **~25%**
            - **Small Sample Fluctuation**: 100 qubits, With Eve $\to$ Demonstrates statistical noise
            """
        )

    with col_display:
        active_run = st.session_state["runs"].get(mode_key) or (
            st.session_state["runs"].get(st.session_state["last_mode"])
            if st.session_state["last_mode"]
            else None
        )

        if active_run is None:
            st.info("👈 Configure parameters on the left and click **Execute BB84 Simulation** to run.")
        else:
            cur_mode = "With Eve" if active_run["with_eve"] else "Without Eve"
            st.subheader(f"Transmission Flow: {cur_mode} (Seed: {active_run['seed']})")

            # 8 Protocol Stages Card Stack
            n_val = active_run["n_qubits"]
            n_sift = active_run["n_sifted"]
            n_tst = active_run["n_test"]
            status_val = active_run["status"]
            k_len = active_run["key_length"]
            has_eve = active_run["with_eve"]

            st.markdown(f'<div class="stage-card"><strong>Stage 1 & 2:</strong> Alice generated <strong>{n_val}</strong> random bits and encoded them into physical quantum states (|0⟩, |1⟩, |+⟩, |−⟩).</div>', unsafe_allow_html=True)
            
            if has_eve:
                st.markdown(f'<div class="stage-card eve"><strong>Stage 3 & 4 (Eavesdropping):</strong> Eve intercepted all <strong>{n_val}</strong> qubits, collapsed their states by measuring in random bases, and resent newly prepared photons to Bob.</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="stage-card"><strong>Stage 3 & 4:</strong> Photons traversed an undisturbed ideal quantum optical channel.</div>', unsafe_allow_html=True)

            st.markdown(f'<div class="stage-card"><strong>Stage 5 & 6 (Sifting):</strong> Bob measured in independent bases. Classical basis comparison revealed <strong>{n_sift}</strong> matching positions (~{(n_sift/n_val)*100:.1f}% sifting rate).</div>', unsafe_allow_html=True)

            if status_val == "insufficient":
                st.markdown('<div class="stage-card" style="border-left-color: #F59E0B;"><strong>Stage 7 & 8:</strong> Insufficient sample size (&lt;40 sifted bits or &lt;10 test bits). Protocol terminated safely without disclosing test bits.</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="stage-card"><strong>Stage 7:</strong> Alice and Bob publicly disclosed <strong>{n_tst}</strong> random sifted bits (~25%) to estimate channel disturbance (QBER).</div>', unsafe_allow_html=True)
                
                if status_val == "accept":
                    st.markdown(f'<div class="stage-card success"><strong>Stage 8 (Accepted):</strong> Disclosed test bits were removed. A candidate key of <strong>{k_len} bits</strong> is retained for Alice and Bob.</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="stage-card eve"><strong>Stage 8 (Aborted):</strong> Disclosed test bits revealed disturbance exceeding the threshold. The candidate key was completely discarded.</div>', unsafe_allow_html=True)

            # Data transmission table controls
            st.markdown("### 📋 Quantum Transmission Record")
            c_filter, c_rows = st.columns([2, 1])
            with c_filter:
                filter_choice = st.selectbox(
                    "Filter Records:",
                    ["All Transmissions", "Sifted Bits Only", "Candidate Key Bits Only", "Disclosed Test Bits Only", "Disturbed / Differing Bits Only"],
                    index=0
                )
            with c_rows:
                rows_choice = st.selectbox("Rows to View:", [20, 50, 100, "All"], index=0)

            raw_df = build_table(active_run)

            # Apply filters
            if filter_choice == "Sifted Bits Only":
                raw_df = raw_df[raw_df["Basis match"] == "✓"]
            elif filter_choice == "Candidate Key Bits Only":
                raw_df = raw_df[raw_df["Protocol Role"].str.contains("Candidate Key", na=False)]
            elif filter_choice == "Disclosed Test Bits Only":
                raw_df = raw_df[raw_df["Protocol Role"].str.contains("Disclosed Test", na=False)]
            elif filter_choice == "Disturbed / Differing Bits Only":
                raw_df = raw_df[raw_df["Bit agreement"] == "✗"]

            display_df = raw_df if rows_choice == "All" else raw_df.head(int(rows_choice))
            st.dataframe(display_df, use_container_width=True, hide_index=True)

            # CSV Download
            csv_data = raw_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Export Full Transmission Log (CSV)",
                data=csv_data,
                file_name=f"bb84_simulation_{cur_mode.lower().replace(' ', '_')}_seed{active_run['seed']}.csv",
                mime="text/csv",
            )

# ==============================================================================
# Tab 2: Qubit & Circuit Inspector
# ==============================================================================
with tab_inspector:
    st.header("🔍 Single-Qubit & Quantum Circuit Inspector")
    st.write(
        "Inspect the exact single-qubit quantum circuit executed on `AerSimulator` "
        "and track a photon's state transformation from Alice through the channel to Bob."
    )

    last_mode = st.session_state["last_mode"]
    if not last_mode or last_mode not in st.session_state["runs"]:
        st.info("Execute a simulation in the **Simulation Console** first to inspect individual qubits.")
    else:
        run_data = st.session_state["runs"][last_mode]
        n_total = run_data["n_qubits"]

        col_select, col_meta = st.columns([1, 2])
        with col_select:
            qubit_idx = st.number_input(
                f"Select Qubit Index (0 to {n_total - 1}):",
                min_value=0,
                max_value=n_total - 1,
                value=0,
                step=1
            )

        a_bit = int(run_data["alice_bits"][qubit_idx])
        a_basis = int(run_data["alice_bases"][qubit_idx])
        b_bit = int(run_data["bob_bits"][qubit_idx])
        b_basis = int(run_data["bob_bases"][qubit_idx])
        has_eve = run_data["with_eve"]

        e_basis = int(run_data["eve_bases"][qubit_idx]) if has_eve else None
        e_bit = int(run_data["eve_bits"][qubit_idx]) if has_eve else None

        basis_names = {0: "Z (Computational)", 1: "X (Diagonal)"}
        a_state = get_state_symbol(a_bit, a_basis)

        with col_meta:
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Alice Bit & Basis", f"{a_bit} ({basis_names[a_basis][:1]})", a_state)
            if has_eve:
                e_state = get_state_symbol(e_bit, e_basis)
                m2.metric("Eve Intercept", f"{e_bit} ({basis_names[e_basis][:1]})", e_state)
            else:
                m2.metric("Eve Status", "Inactive", "Direct Channel")
            m3.metric("Bob Basis & Bit", f"{b_bit} ({basis_names[b_basis][:1]})")
            is_sifted = (a_basis == b_basis)
            m4.metric("Basis Match", "✓ Sifted" if is_sifted else "✗ Discarded")

        st.markdown("### ⚡ Qiskit Aer Circuit Execution")
        circuit_text = get_qubit_circuit(
            bit=a_bit,
            prep_basis=a_basis,
            meas_basis=b_basis,
            eve_basis=e_basis,
            eve_bit=e_bit
        )
        st.markdown(f'<div class="circuit-box">{circuit_text}</div>', unsafe_allow_html=True)

        st.markdown("### 🔬 Step-by-Step Physics Breakdown")
        col_p1, col_p2, col_p3 = st.columns(3)
        with col_p1:
            st.markdown(
                f"""
                **1. Alice's State Preparation**
                - Random bit: `{a_bit}`
                - Random basis: `{basis_names[a_basis]}`
                - Gates: `{'X gate, then H gate' if a_basis == 1 and a_bit == 1 else ('H gate' if a_basis == 1 else ('X gate' if a_bit == 1 else 'None (identity)'))}`
                - Prepared quantum state: **{a_state}**
                """
            )
        with col_p2:
            if has_eve:
                st.markdown(
                    f"""
                    **2. Eve's Intercept-Resend Attack**
                    - Eve's chosen basis: `{basis_names[e_basis]}`
                    - State projection outcome: `{e_bit}`
                    - Resent state to Bob: **{get_state_symbol(e_bit, e_basis)}**
                    - *Notice:* If Eve's basis differed from Alice's, the state collapsed!
                    """
                )
            else:
                st.markdown(
                    """
                    **2. Optical Quantum Channel**
                    - State traversed ideal free space without interception.
                    - Coherence preserved perfectly.
                    """
                )
        with col_p3:
            bit_match_str = "Agrees" if a_bit == b_bit else "Differs (Disturbance)"
            st.markdown(
                f"""
                **3. Bob's Measurement & Protocol Role**
                - Bob's chosen basis: `{basis_names[b_basis]}`
                - Measured bit: `{b_bit}`
                - Bases match: `{'Yes (Sifted)' if is_sifted else 'No (Discarded)'}`
                - If sifted, bits: `{bit_match_str}`
                """
            )

# ==============================================================================
# Tab 3: Results & Analytics
# ==============================================================================
with tab_results:
    st.header("📊 Protocol Decision & Statistical Analytics")

    last_mode = st.session_state["last_mode"]
    if not last_mode or last_mode not in st.session_state["runs"]:
        st.info("Execute a simulation in the **Simulation Console** to view analytical results.")
    else:
        run = st.session_state["runs"][last_mode]

        # Top KPI Metric Cards
        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        with kpi1:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">Total Qubits Sent</div>
                    <div class="metric-value">{run['n_qubits']}</div>
                    <div class="metric-sub">Generated photons</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with kpi2:
            sift_pct = (run['n_sifted'] / run['n_qubits']) * 100.0
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">Sifted Bits</div>
                    <div class="metric-value">{run['n_sifted']}</div>
                    <div class="metric-sub">{sift_pct:.1f}% basis match (ideal ~50%)</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with kpi3:
            qber_str = f"{run['qber']*100.0:.1f}%" if run['qber'] is not None else "Insufficient"
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">Estimated QBER</div>
                    <div class="metric-value" style="color: {'#EF4444' if run['status'] == 'abort' else '#10B981'};">{qber_str}</div>
                    <div class="metric-sub">Threshold: {run['threshold']*100.0:.1f}%</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with kpi4:
            k_len_display = str(run['key_length']) if run['status'] == 'accept' else "0"
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">Candidate Key Length</div>
                    <div class="metric-value" style="color: {'#10B981' if run['status'] == 'accept' else '#64748B'};">{k_len_display}</div>
                    <div class="metric-sub">Bits retained</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("<br>", unsafe_allow_html=True)

        # Status Decision Banner
        if run["status"] == "accept":
            st.success(
                f"✅ **PROTOCOL ACCEPTED**: Estimated QBER ({run['qber']*100.0:.1f}%) remained below the illustrative "
                f"threshold ({run['threshold']*100.0:.1f}%). A candidate key of **{run['key_length']} bits** was distilled."
            )
            keys_match_str = "Yes (100% Identical)" if run["keys_match"] else "No"
            st.caption(f"🔒 **Simulator-Only Cross Check:** Alice's and Bob's distilled candidate keys match: **{keys_match_str}**.")
        elif run["status"] == "abort":
            st.error(
                f"🚨 **PROTOCOL ABORTED**: Estimated QBER ({run['qber']*100.0:.1f}%) exceeded the illustrative "
                f"threshold ({run['threshold']*100.0:.1f}%). Excessive physical disturbance detected; all candidate key bits were safely destroyed."
            )
        else:
            st.warning(
                "⚠️ **INSUFFICIENT SAMPLE SIZE**: Too few sifted or test bits to estimate QBER with statistical validity. "
                "No candidate key produced."
            )

        # Key Stream Display
        if run["status"] == "accept" and run["key_alice"] is not None:
            st.subheader("🔑 Distilled Candidate Key Viewer")
            alice_key_str = "".join(str(b) for b in run["key_alice"])
            bob_key_str = "".join(str(b) for b in run["key_bob"])

            # Group into 4-bit nibbles for readability
            formatted_alice = " ".join(alice_key_str[i:i+4] for i in range(0, min(len(alice_key_str), 128), 4))
            formatted_bob = " ".join(bob_key_str[i:i+4] for i in range(0, min(len(bob_key_str), 128), 4))

            c_ka, c_kb = st.columns(2)
            with c_ka:
                st.markdown(f"**Alice's Candidate Key (first {min(len(alice_key_str), 128)} bits):**")
                st.markdown(f'<div class="key-stream">{formatted_alice}</div>', unsafe_allow_html=True)
            with c_kb:
                st.markdown(f"**Bob's Candidate Key (first {min(len(bob_key_str), 128)} bits):**")
                st.markdown(f'<div class="key-stream">{formatted_bob}</div>', unsafe_allow_html=True)

        # Charts Section
        st.markdown("### 📈 Visual Analytics")
        ch1_col, ch2_col = st.columns(2)

        with ch1_col:
            if run["status"] != "insufficient":
                st.markdown("**Chart 1: Test Sample Bit Agreement**")
                matching = run["n_test"] - run["n_errors"]
                differing = run["n_errors"]
                chart1_df = pd.DataFrame(
                    {"Count": [matching, differing]},
                    index=["Matching (No Disturbance)", "Differing (Disturbance)"]
                )
                st.bar_chart(chart1_df, color="#38BDF8")
                st.caption(f"Tested {run['n_test']} disclosed bits. Errors: {differing} ({run['qber']*100.0:.1f}%).")

        with ch2_col:
            runs_dict = st.session_state["runs"]
            if "Without Eve" in runs_dict and "With Eve" in runs_dict:
                r_no = runs_dict["Without Eve"]
                r_eve = runs_dict["With Eve"]
                if r_no["qber"] is not None and r_eve["qber"] is not None:
                    st.markdown("**Chart 2: Comparative Channel Disturbance (QBER %)**")
                    chart2_df = pd.DataFrame(
                        {"QBER (%)": [r_no["qber"] * 100.0, r_eve["qber"] * 100.0]},
                        index=["Without Eve (Ideal)", "With Eve (Attacked)"]
                    )
                    st.bar_chart(chart2_df, color="#818CF8")
                    st.caption("Eavesdropping induces theoretical ~25% error rate among sifted bits.")
            else:
                st.info("💡 Run both 'Without Eve' and 'With Eve' scenarios to display the comparative side-by-side disturbance chart.")

        # Technical Notes
        st.markdown("---")
        st.subheader("📌 Essential Technical Framing")
        st.info(
            "- **Sample estimate**: QBER is an estimate derived from a disclosed sample, not a confirmation of channel security.\n"
            "- **Disturbance origin**: A high QBER indicates disturbance, which can arise from eavesdropping, channel noise, or implementation imperfections. It does not uniquely identify an eavesdropper.\n"
            "- **Channel security**: A low QBER does not certify an undisturbed channel.\n"
            "- **Illustrative threshold**: The 11% threshold is an illustrative benchmark, not a universally valid security boundary.\n"
            "- **Candidate key**: The final output is an unamplified candidate key, not a production-grade key.\n"
            "- **Full protocol requirements**: Production QKD requires an authenticated classical channel, information reconciliation (error correction), and privacy amplification. This classroom simulation does not include these stages.\n"
            "- **Sample fluctuations**: Under intercept-resend, the expected ~25% QBER is an asymptotic average; small samples fluctuate due to statistical variance."
        )

# ==============================================================================
# Tab 4: Protocol Theory & Overview
# ==============================================================================
with tab_overview:
    st.header("📖 BB84 Protocol Foundations & Architecture")

    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.subheader("What is BB84?")
        st.write(
            "Proposed in 1984 by Charles Bennett and Gilles Brassard, BB84 was the world's first quantum key distribution protocol. "
            "It exploits fundamental quantum physical principles—namely the **No-Cloning Theorem** and **Heisenberg's Uncertainty Principle**—to allow "
            "Alice and Bob to agree on a shared random candidate key across an insecure channel."
        )

        st.subheader("The Three Core Roles")
        st.markdown("- **Alice (Transmitter)**: Prepares individual qubits in one of four states across two non-orthogonal bases ($Z$ or $X$).")
        st.markdown("- **Bob (Receiver)**: Measures incoming photons using independently selected random bases.")
        st.markdown("- **Eve (Eavesdropper)**: Intercepts photons, measures them in her own bases, and resends newly generated states.")

    with col_t2:
        st.subheader("Quantum States & Bases")
        basis_guide = pd.DataFrame({
            "Basis": ["Z (Computational)", "Z (Computational)", "X (Diagonal)", "X (Diagonal)"],
            "Bit Value": [0, 1, 0, 1],
            "State Symbol": ["|0⟩", "|1⟩", "|+⟩", "|−⟩"],
            "Gate Sequence": ["None", "X", "H", "X, then H"]
        })
        st.dataframe(basis_guide, hide_index=True, use_container_width=True)

    st.markdown("---")
    st.subheader("Why Does Eavesdropping Cause Exactly ~25% Error Rate?")
    st.markdown(
        """
        When Eve mounts an **intercept-resend attack**:
        1. **Eve's Basis Choice**: Eve has no knowledge of Alice's basis, so she guesses correctly only $50\%$ of the time.
        2. **When Eve guesses correctly ($50\%$ probability)**: She measures the true bit and resends the exact state. When Bob measures in Alice's basis, he gets $0\%$ error.
        3. **When Eve guesses wrong ($50\%$ probability)**: She measures in the orthogonal basis, completely collapsing the superposition into a random outcome ($50\%$ chance of $0$, $50\%$ chance of $1$). When Bob subsequently measures in Alice's basis, he has a $50\%$ chance of error.
        
        $$\\text{Total Error Rate (QBER)} = (0.50 \\times 0\\%) + (0.50 \\times 50\\%) = 25\\%$$
        
        Because this disturbance is governed by the laws of quantum measurement collapse, Eve cannot listen without introducing detectable noise!
        """
    )

    st.subheader("Complete Workflow")
    st.code("Alice prepares states → quantum channel → (optional) Eve → Bob measures → compare bases → test sample → candidate key or abort")
