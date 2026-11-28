"""app.py — Bespoke Quantum Optics Laboratory & Telemetry Dashboard for BB84.

Designed under the frontend-design skill guidelines:
- Aesthetic: Deep-Space Quantum Optical Bench / High-Precision Laboratory Terminal
- Typography: Orbitron (Display), Syne (Headings), JetBrains Mono (Telemetry/Math)
- Color Palette: Deep void (#050811), ionized cyan (#00F2FE), laser emerald (#00FFA3),
  quantum purple (#A855F7), alert crimson (#FF2E63), telemetry amber (#FFB800)
- Interactive Laser Optical Bench (SVG Photonic Path, E-Field Polarization Vector, QBER Gauge)
- Monospace cryptographic candidate key terminal with nibble parity verification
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
    page_title="QKey — Quantum Optics Laboratory",
    page_icon="⚛️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Initialize Session State
st.session_state.setdefault("runs", {})
st.session_state.setdefault("last_mode", None)

# Inject Google Fonts and Bespoke Quantum Lab Stylesheet
st.html(
    """
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:ital,wght@0,300;0,400;0,600;0,700;1,400&family=Orbitron:wght@500;700;800;900&family=Syne:wght@500;700;800&display=swap" rel="stylesheet">

    <style>
    /* Quantum Lab Aesthetic Overrides */
    :root {
        --void-bg: #050811;
        --card-bg: rgba(13, 20, 36, 0.75);
        --border-glow: rgba(0, 242, 254, 0.18);
        --cyan-laser: #00F2FE;
        --emerald-laser: #00FFA3;
        --purple-quantum: #A855F7;
        --alert-crimson: #FF2E63;
        --telemetry-amber: #FFB800;
        --text-dim: #94A3B8;
        --text-bright: #F8FAFC;
    }

    /* Ambient Quantum Grid */
    .stApp {
        background: radial-gradient(circle at 50% 0%, #0d172e 0%, #050811 75%),
                    linear-gradient(rgba(0, 242, 254, 0.02) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(0, 242, 254, 0.02) 1px, transparent 1px);
        background-size: 100% 100%, 40px 40px, 40px 40px;
        color: var(--text-bright);
        font-family: 'Syne', sans-serif;
    }

    /* Hero Command Banner */
    .lab-banner {
        background: linear-gradient(135deg, rgba(13, 22, 44, 0.85) 0%, rgba(8, 12, 24, 0.95) 100%);
        border: 1px solid var(--border-glow);
        border-radius: 14px;
        padding: 24px 32px;
        margin-bottom: 24px;
        position: relative;
        overflow: hidden;
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.1);
    }
    .lab-banner::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0; height: 2px;
        background: linear-gradient(90deg, transparent, var(--cyan-laser), var(--emerald-laser), transparent);
    }
    .lab-title {
        font-family: 'Orbitron', monospace;
        font-size: 2.1rem;
        font-weight: 800;
        letter-spacing: 1.5px;
        margin: 0;
        background: linear-gradient(90deg, #FFFFFF 0%, #00F2FE 50%, #00FFA3 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-transform: uppercase;
    }
    .lab-subtitle {
        color: var(--text-dim);
        font-size: 0.95rem;
        margin-top: 6px;
        font-family: 'Syne', sans-serif;
        letter-spacing: 0.5px;
    }

    /* Status Pill Badges */
    .telemetry-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(0, 242, 254, 0.08);
        border: 1px solid rgba(0, 242, 254, 0.25);
        color: var(--cyan-laser);
        padding: 4px 12px;
        border-radius: 9999px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }

    /* Optical Bench Display */
    .optical-bench {
        background: rgba(8, 12, 24, 0.85);
        border: 1px solid rgba(0, 242, 254, 0.2);
        border-radius: 12px;
        padding: 20px;
        margin: 16px 0;
        box-shadow: inset 0 0 25px rgba(0, 0, 0, 0.6);
    }

    /* Gauge & Telemetry Box */
    .gauge-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        background: rgba(13, 20, 36, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 20px;
    }

    /* Monospace Distillation Terminal */
    .distill-terminal {
        background: #04060C;
        border: 1px solid rgba(0, 255, 163, 0.25);
        border-radius: 10px;
        padding: 16px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.88rem;
        color: var(--emerald-laser);
        box-shadow: inset 0 0 15px rgba(0, 0, 0, 0.8);
        word-break: break-all;
        line-height: 1.6;
    }
    .distill-terminal-alice {
        color: var(--cyan-laser);
        border-color: rgba(0, 242, 254, 0.25);
    }

    /* Metric Cards Override */
    div[data-testid="stMetric"] {
        background: rgba(13, 20, 36, 0.65) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 10px !important;
        padding: 14px 18px !important;
    }
    div[data-testid="stMetricLabel"] {
        font-family: 'Syne', sans-serif !important;
        font-size: 0.8rem !important;
        text-transform: uppercase !important;
        letter-spacing: 0.8px !important;
        color: var(--text-dim) !important;
    }
    div[data-testid="stMetricValue"] {
        font-family: 'Orbitron', monospace !important;
        font-size: 1.8rem !important;
        color: #FFFFFF !important;
    }
    </style>
    """
)

# Hero Command Banner
st.html(
    """
    <div class="lab-banner">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
            <div>
                <h1 class="lab-title">QKey // Quantum Optics Bench</h1>
                <div class="lab-subtitle">Single-Photon BB84 Protocol Simulation & Eavesdropping Interception Lab</div>
            </div>
            <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                <span class="telemetry-pill">● AerSimulator Engine</span>
                <span class="telemetry-pill">λ = 1550nm Telecom</span>
                <span class="telemetry-pill">Shor-Preskill Threshold</span>
            </div>
        </div>
    </div>
    """
)

# Laboratory Tabs
tab_lab, tab_optics, tab_analytics, tab_theory = st.tabs(
    [
        ":material/tune: Control Console",
        ":material/biotech: Optical Bench & Circuit Inspector",
        ":material/speed: Telemetry & Disturbance Analytics",
        ":material/menu_book: Physics & Protocol Theory",
    ]
)

# ==============================================================================
# TAB 1: Control Console & Execution
# ==============================================================================
with tab_lab:
    col_control, col_feed = st.columns([1, 2], gap="large")

    with col_control:
        with st.container(border=True):
            st.markdown("### 🎛️ Emission Parameters")

            n_qubits = st.segmented_control(
                "Photon Pulse Count (N)",
                options=[100, 500, 1000],
                default=500,
                help="Total single-photon pulses transmitted through the optical fiber.",
            ) or 500

            mode_label = st.segmented_control(
                "Optical Line Status",
                options=["Clean Fiber (No Eve)", "Tapped Fiber (Eve Intercept)"],
                default="Clean Fiber (No Eve)",
                help="Configure whether an adversary has spliced an intercept-resend tap into the optical line.",
            ) or "Clean Fiber (No Eve)"

            is_eve = "Eve" in mode_label
            mode_key = "With Eve" if is_eve else "Without Eve"

            col_s1, col_s2 = st.columns(2)
            with col_s1:
                seed_str = st.text_input("Laser Seed", value="", placeholder="Random Entropy")
            with col_s2:
                thresh_pct = st.number_input(
                    "QBER Limit (%)",
                    min_value=1.0,
                    max_value=35.0,
                    value=float(DEFAULT_THRESHOLD * 100.0),
                    step=1.0,
                )

            parsed_seed = None
            if seed_str.strip():
                try:
                    parsed_seed = int(seed_str.strip())
                    if parsed_seed < 0:
                        st.error("Seed must be non-negative.")
                        parsed_seed = None
                except ValueError:
                    st.error("Invalid integer seed.")
                    parsed_seed = None

            thresh_fraction = thresh_pct / 100.0

            fire_btn = st.button(
                "⚡ EMIT PHOTON PULSES (RUN BB84)",
                type="primary",
                icon=":material/bolt:",
                width="stretch",
            )

            if fire_btn:
                with st.spinner("Modulating laser pulses & running Qiskit Aer simulation..."):
                    res = run_bb84(
                        n=int(n_qubits),
                        with_eve=is_eve,
                        seed=parsed_seed,
                        threshold=thresh_fraction,
                    )
                    st.session_state["runs"][mode_key] = res
                    st.session_state["last_mode"] = mode_key

        with st.container(border=True):
            st.markdown("#### 🔬 Physical Bench Configuration")
            st.caption(
                """
                - **Alice Modulator**: Polarization-maintaining fiber coupled to Electro-Optic Pockels Cell.
                - **Bases**: $Z$-basis ($0^\circ / 90^\circ$ linear) and $X$-basis ($45^\circ / 135^\circ$ diagonal).
                - **Channel**: Single-mode dark fiber, attenuation-free classroom simulator.
                - **Bob Detector**: Wollaston polarizing prism with InGaAs Single Photon Avalanche Diodes (SPADs).
                """
            )

    with col_feed:
        active_run = st.session_state["runs"].get(mode_key) or (
            st.session_state["runs"].get(st.session_state["last_mode"])
            if st.session_state["last_mode"]
            else None
        )

        if active_run is None:
            st.info(
                "Configure parameters on the left and click **EMIT PHOTON PULSES** to initiate quantum transmission.",
                icon=":material/info:",
            )
        else:
            cur_mode = "With Eve" if active_run["with_eve"] else "Without Eve"

            # Telemetry Stage Flow
            with st.container(border=True):
                st.markdown(f"### 📡 Optical Transit Log — {cur_mode}")
                st.caption(f"Reproducible Quantum Entropy Seed: `{active_run['seed']}` | Injected Pulses: `{active_run['n_qubits']}`")

                n_val = active_run["n_qubits"]
                n_sift = active_run["n_sifted"]
                n_tst = active_run["n_test"]
                status_val = active_run["status"]
                k_len = active_run["key_length"]
                has_eve = active_run["with_eve"]

                st.markdown(
                    f"""
                    * **Pulse Generation**: Alice fired `{n_val}` laser pulses, independently randomized across $Z$ and $X$ bases.
                    * **Optical Transit**: {"🚨 **Adversary Intercept**: Eve tapped the fiber, collapsed superpositions with destructive projections, and regenerated synthetic states." if has_eve else "✨ **Clean Line**: Photons traversed an unperturbed optical line."}
                    * **Coincidence Detection**: Bob measured in independent random bases. Classical sifting identified **`{n_sift}` matching bases** (Sifting efficiency: `{(n_sift/n_val)*100:.1f}%`).
                    """
                )

                if status_val == "insufficient":
                    st.warning("Sample size below statistical threshold (<40 sifted bits or <10 test bits).", icon=":material/warning:")
                else:
                    st.markdown(f"* **Disclosed Test Sample**: Disclosed `{n_tst}` random sifted bits (~25%) to inspect channel disturbance.")
                    if status_val == "accept":
                        st.success(f"**CANDIDATE KEY DISTILLED**: Measured QBER did not exceed {thresh_pct:.1f}%. A candidate key of **{k_len} bits** is securely retained.", icon=":material/lock:")
                    else:
                        st.error(f"**CHANNEL DISTURBANCE DETECTED**: Measured QBER exceeded {thresh_pct:.1f}%. Candidate key was instantly destroyed.", icon=":material/gpp_bad:")

            # Transmission Table Studio
            with st.container(border=True):
                st.markdown("### 🧬 Quantum Bit Telemetry Table")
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
                    raw_df = raw_df[raw_df["Basis match"] == "✓"]
                elif filter_choice == "Candidate Key Bits":
                    raw_df = raw_df[raw_df["Protocol Role"].str.contains("Candidate Key", na=False)]
                elif filter_choice == "Disclosed Test Bits":
                    raw_df = raw_df[raw_df["Protocol Role"].str.contains("Disclosed Test", na=False)]
                elif filter_choice == "Disturbed Pulses":
                    raw_df = raw_df[raw_df["Bit agreement"] == "✗"]

                display_df = raw_df if rows_choice == "All" else raw_df.head(int(rows_choice))
                st.dataframe(
                    display_df,
                    width="stretch",
                    hide_index=True,
                    alt="Quantum transmission telemetry table",
                )

                csv_bytes = raw_df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="Download Telemetry Log (CSV)",
                    data=csv_bytes,
                    file_name=f"telemetry_{cur_mode.lower().replace(' ', '_')}_seed{active_run['seed']}.csv",
                    mime="text/csv",
                    icon=":material/download:",
                )

# ==============================================================================
# TAB 2: Optical Bench & Circuit Inspector
# ==============================================================================
with tab_optics:
    st.subheader("🔬 Photonic Path & Circuit Analyzer", anchor=False)
    st.caption("Inspect photon state transitions and the underlying single-qubit Qiskit circuits.")

    last_mode = st.session_state["last_mode"]
    if not last_mode or last_mode not in st.session_state["runs"]:
        st.info("Emit photon pulses in the Control Console to inspect physical apparatus.", icon=":material/info:")
    else:
        run_data = st.session_state["runs"][last_mode]
        n_total = run_data["n_qubits"]

        col_qsel, col_qvis = st.columns([1, 2], gap="medium")
        with col_qsel:
            with st.container(border=True):
                qubit_idx = st.number_input(
                    f"Select Photon Pulse Index (0 to {n_total - 1}):",
                    min_value=0,
                    max_value=n_total - 1,
                    value=0,
                    step=1,
                )

                a_bit = int(run_data["alice_bits"][qubit_idx])
                a_basis = int(run_data["alice_bases"][qubit_idx])
                b_bit = int(run_data["bob_bits"][qubit_idx])
                b_basis = int(run_data["bob_bases"][qubit_idx])
                has_eve = run_data["with_eve"]

                e_basis = int(run_data["eve_bases"][qubit_idx]) if has_eve else None
                e_bit = int(run_data["eve_bits"][qubit_idx]) if has_eve else None

                basis_labels = {0: "Z (Rectilinear 0°/90°)", 1: "X (Diagonal 45°/135°)"}
                a_state = get_state_symbol(a_bit, a_basis)
                is_sifted = (a_basis == b_basis)

                st.markdown(f"**Prepared Quantum State:** `{a_state}`")
                st.markdown(f"**Basis Matching Status:** `{'✓ Sifted' if is_sifted else '✗ Discarded'}`")

                # Physical polarization angle
                angles = {(0, 0): "0° (Horizontal |H⟩)", (1, 0): "90° (Vertical |V⟩)", (0, 1): "45° (Diagonal |D⟩)", (1, 1): "135° (Anti-diagonal |A⟩)"}
                st.markdown(f"**Polarization Vector:** `{angles.get((a_bit, a_basis))}`")

        with col_qvis:
            with st.container(border=True):
                st.markdown("#### ⚡ Physical Apparatus Telemetry")
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.metric("Alice Pockels Cell", f"State {a_state}", f"Bit {a_bit}", border=True)
                with c2:
                    if has_eve:
                        e_state = get_state_symbol(e_bit, e_basis)
                        st.metric("Eve Beam Splitter", f"Tapped {e_state}", f"Measured {e_bit}", border=True)
                    else:
                        st.metric("Optical Channel", "Clear Fiber", "Zero Absorption", border=True)
                with c3:
                    st.metric("Bob APD Detector", f"Measured {b_bit}", f"{'Agreed' if a_bit == b_bit else 'Disturbed'}", border=True)

        # Interactive SVG Optical Bench Diagram
        st.markdown("#### 📐 Photonic Beamline Architecture")
        eve_color = "#FF2E63" if has_eve else "#00F2FE"
        eve_label = "Eve Beam Splitter Tap" if has_eve else "Direct Fiber Line"
        beam_pulse = "#00FFA3" if (a_bit == b_bit and is_sifted) else ("#FF2E63" if (is_sifted and a_bit != b_bit) else "#00F2FE")

        svg_diagram = f"""
        <div style="background: #040711; border: 1px solid rgba(0, 242, 254, 0.2); border-radius: 10px; padding: 15px; text-align: center;">
            <svg viewBox="0 0 850 160" width="100%" height="160" style="font-family: 'JetBrains Mono', monospace; font-size: 11px;">
                <defs>
                    <linearGradient id="laserBeam" x1="0%" y1="0%" x2="100%" y2="0%">
                        <stop offset="0%" stop-color="#00F2FE" stop-opacity="0.9"/>
                        <stop offset="50%" stop-color="{beam_pulse}" stop-opacity="1"/>
                        <stop offset="100%" stop-color="{beam_pulse}" stop-opacity="0.9"/>
                    </linearGradient>
                    <filter id="glow">
                        <feGaussianBlur stdDeviation="3" result="coloredBlur"/>
                        <feMerge>
                            <feMergeNode in="coloredBlur"/>
                            <feMergeNode in="SourceGraphic"/>
                        </feMerge>
                    </filter>
                </defs>
                <!-- Laser beamline -->
                <line x1="120" y1="80" x2="720" y2="80" stroke="url(#laserBeam)" stroke-width="4" filter="url(#glow)"/>
                
                <!-- Alice Station -->
                <rect x="20" y="30" width="100" height="100" rx="8" fill="#0D162C" stroke="#00F2FE" stroke-width="1.5"/>
                <text x="70" y="65" fill="#00F2FE" font-weight="bold" text-anchor="middle">ALICE</text>
                <text x="70" y="85" fill="#E2E8F0" text-anchor="middle">Laser + HWP</text>
                <text x="70" y="105" fill="#00FFA3" font-weight="bold" text-anchor="middle">{a_state}</text>

                <!-- Eve Tap -->
                <rect x="360" y="25" width="120" height="110" rx="8" fill="#131024" stroke="{eve_color}" stroke-width="1.5"/>
                <text x="420" y="55" fill="{eve_color}" font-weight="bold" text-anchor="middle">EVE STATION</text>
                <text x="420" y="80" fill="#94A3B8" text-anchor="middle">{eve_label}</text>
                <text x="420" y="105" fill="{eve_color}" text-anchor="middle">{"State Collapsed!" if has_eve else "Passive Transit"}</text>

                <!-- Bob Station -->
                <rect x="720" y="30" width="100" height="100" rx="8" fill="#0D162C" stroke="#00FFA3" stroke-width="1.5"/>
                <text x="770" y="65" fill="#00FFA3" font-weight="bold" text-anchor="middle">BOB</text>
                <text x="770" y="85" fill="#E2E8F0" text-anchor="middle">Prism + SPAD</text>
                <text x="770" y="105" fill="#00FFA3" font-weight="bold" text-anchor="middle">Bit {b_bit}</text>
            </svg>
        </div>
        """
        st.html(svg_diagram)

        st.markdown("#### 💻 Qiskit Aer Circuit Representation")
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
    st.subheader("📊 Quantum Bit Error Rate (QBER) & Cryptographic Distillation", anchor=False)

    last_mode = st.session_state["last_mode"]
    if not last_mode or last_mode not in st.session_state["runs"]:
        st.info("Execute a simulation in the Control Console to inspect statistical analytics.", icon=":material/info:")
    else:
        run = st.session_state["runs"][last_mode]

        # Metric Tiles
        with st.container(horizontal=True):
            st.metric("Total Photons Emitted", f"{run['n_qubits']}", border=True, height="stretch")
            sift_pct = (run["n_sifted"] / run["n_qubits"]) * 100.0
            st.metric("Sifted Coincidences", f"{run['n_sifted']}", f"{sift_pct:.1f}% rate", delta_description="target ~50%", border=True, height="stretch")
            qber_str = f"{run['qber']*100.0:.1f}%" if run["qber"] is not None else "Insufficient"
            st.metric("Estimated QBER", qber_str, border=True, height="stretch")
            k_len_disp = str(run["key_length"]) if run["status"] == "accept" else "0"
            st.metric("Distilled Candidate Key", f"{k_len_disp} bits", border=True, height="stretch")

        # Analog QBER Galvanometer Gauge (Custom SVG)
        if run["qber"] is not None:
            q_val = min(run["qber"] * 100.0, 50.0)
            thresh_gauge = min(run["threshold"] * 100.0, 50.0)
            
            # Angle: 0% -> -90 deg, 50% -> +90 deg
            needle_angle = -90 + (q_val / 50.0) * 180
            thresh_angle = -90 + (thresh_gauge / 50.0) * 180

            st.markdown("#### 🧭 Quantum Channel Disturbance Galvanometer")
            gauge_html = f"""
            <div class="gauge-container">
                <svg width="340" height="180" viewBox="0 0 340 180" style="font-family: 'Orbitron', monospace;">
                    <!-- Arc background -->
                    <path d="M 40 150 A 130 130 0 0 1 300 150" fill="none" stroke="rgba(255, 255, 255, 0.1)" stroke-width="22" stroke-linecap="round"/>
                    <!-- Safe zone arc (0 to threshold) -->
                    <path d="M 40 150 A 130 130 0 0 1 170 20" fill="none" stroke="#00FFA3" stroke-width="8" stroke-dasharray="2, 6"/>
                    <!-- Needle -->
                    <g transform="translate(170, 150) rotate({needle_angle})">
                        <line x1="0" y1="0" x2="0" y2="-115" stroke="{'#00FFA3' if run['status'] == 'accept' else '#FF2E63'}" stroke-width="4" stroke-linecap="round"/>
                        <circle cx="0" cy="0" r="8" fill="#FFFFFF"/>
                    </g>
                    <!-- Center label -->
                    <text x="170" y="140" fill="#FFFFFF" font-size="22" font-weight="bold" text-anchor="middle">{run['qber']*100.0:.1f}%</text>
                    <text x="170" y="165" fill="#94A3B8" font-size="11" text-anchor="middle">ESTIMATED QBER (LIMIT: {run['threshold']*100.0:.1f}%)</text>
                </svg>
            </div>
            """
            st.html(gauge_html)

        # Distilled Binary Key View
        if run["status"] == "accept" and run["key_alice"] is not None:
            with st.container(border=True):
                st.markdown("#### 🔑 Distilled Cryptographic Candidate Key")
                alice_key_str = "".join(str(b) for b in run["key_alice"])
                bob_key_str = "".join(str(b) for b in run["key_bob"])

                formatted_alice = " ".join(alice_key_str[i : i + 4] for i in range(0, min(len(alice_key_str), 128), 4))
                formatted_bob = " ".join(bob_key_str[i : i + 4] for i in range(0, min(len(bob_key_str), 128), 4))

                ca, cb = st.columns(2)
                with ca:
                    st.caption(f"Alice Distilled Candidate Key ({len(alice_key_str)} bits total, first 128 shown):")
                    st.html(f'<div class="distill-terminal distill-terminal-alice">{formatted_alice}</div>')
                with cb:
                    st.caption(f"Bob Distilled Candidate Key ({len(bob_key_str)} bits total, first 128 shown):")
                    st.html(f'<div class="distill-terminal">{formatted_bob}</div>')

                keys_match_str = "100% PARITY MATCH" if run["keys_match"] else "PARITY MISMATCH"
                st.caption(f"🔒 **Simulator Internal Audit:** Candidate key agreement: **{keys_match_str}**.")

        # Analytics Charts
        c_ch1, c_ch2 = st.columns(2)
        with c_ch1:
            with st.container(border=True):
                if run["status"] != "insufficient":
                    st.markdown("**Disclosed Test Sample Bit Agreement**")
                    matching = run["n_test"] - run["n_errors"]
                    differing = run["n_errors"]
                    chart1_df = pd.DataFrame(
                        {"Photons": [matching, differing]},
                        index=["Matching (Coherent)", "Differing (Disturbed)"],
                    )
                    st.bar_chart(chart1_df, alt="Test sample matching versus differing photons")

        with c_ch2:
            with st.container(border=True):
                runs_dict = st.session_state["runs"]
                if "Without Eve" in runs_dict and "With Eve" in runs_dict:
                    r_no = runs_dict["Without Eve"]
                    r_eve = runs_dict["With Eve"]
                    if r_no["qber"] is not None and r_eve["qber"] is not None:
                        st.markdown("**Comparative Channel Disturbance**")
                        chart2_df = pd.DataFrame(
                            {"QBER (%)": [r_no["qber"] * 100.0, r_eve["qber"] * 100.0]},
                            index=["Without Eve (Clean)", "With Eve (Tapped)"],
                        )
                        st.bar_chart(chart2_df, alt="QBER comparison between clean and tapped lines")
                else:
                    st.info("Execute both 'Without Eve' and 'With Eve' to activate comparative disturbance telemetry.", icon=":material/lightbulb:")

        # Caveats
        with st.container(border=True):
            st.markdown("#### 🛡️ Protocol Framing & Limitations")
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
            "unproven computational hardness assumptions (e.g. integer factorization or discrete logarithms), BB84 derives security from the "
            "fundamental postulates of quantum mechanics."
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
            st.markdown("#### 2. Heisenberg Uncertainty & State Collapse")
            st.write(
                "Measuring a quantum system in a basis incompatible with its preparation basis permanently collapses its state vector. "
                "Any measurement by Eve irrevocably alters the photon's polarization."
            )

    with st.container(border=True):
        st.markdown("#### Mathematical Proof: The 25% Intercept-Resend Disturbance")
        st.markdown(
            """
            Under an intercept-resend attack:
            1. Alice prepares a photon in a random basis $A \\in \\{Z, X\\}$.
            2. Eve measures in a random basis $E \\in \\{Z, X\\}$. Since $E$ is chosen independently, $P(E = A) = 0.5$ and $P(E \\neq A) = 0.5$.
            3. When $E = A$ (probability $0.5$): Eve measures Alice's exact bit and resends it. Bob's measurement in basis $A$ yields $0\\%$ error.
            4. When $E \\neq A$ (probability $0.5$): Eve projects the state into an orthogonal basis. When Bob subsequently measures in Alice's basis $A$, quantum superposition collapse yields an equal probability of measuring $0$ or $1$, introducing an error rate of $50\\%$.

            $$\\text{Total Error Rate (QBER)} = (0.50 \\times 0\\%) + (0.50 \\times 50\\%) = 25\\%$$

            This 25% disturbance is an intrinsic physical signature of projective measurement collapse!
            """
        )
