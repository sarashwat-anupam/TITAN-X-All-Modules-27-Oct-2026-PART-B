#!/usr/bin/env python3
"""
Master Orchestrator for TITAN-X Semiconductor CAD Vector Figures Generation
Synthesizes all diagrams matching Texas Instruments TMS320C6454 CAD standards
and user's 20-panel visual reference collage.
"""

import os
import sys

# Ensure tools directory is in sys.path
TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

from figures_section_02 import gen_fig_02_01, gen_fig_02_02
from figures_section_03 import (
    gen_fig_03_01, gen_fig_03_02, gen_fig_03_03,
    gen_fig_03_04, gen_fig_03_05, gen_fig_03_06
)
from figures_section_04 import gen_fig_04_01, gen_fig_04_02, gen_fig_04_03
from figures_section_05 import gen_fig_05_01, gen_fig_05_02, gen_fig_05_03
from figures_section_06_07_08 import (
    gen_fig_06_01, gen_fig_06_02, gen_fig_07_01,
    gen_fig_08_01, gen_fig_08_02
)
from figures_functional_timing import (
    gen_fig_01_01, gen_fig_02_03, gen_fig_02_04,
    gen_fig_03_07, gen_fig_03_08, gen_fig_03_09,
    gen_fig_03_10, gen_fig_03_11, gen_fig_03_12,
    gen_fig_04_04, gen_fig_04_05,
    gen_fig_05_04, gen_fig_05_05, gen_fig_05_06, gen_fig_05_07,
    gen_fig_06_03, gen_fig_06_04, gen_fig_06_05,
    gen_fig_08_03, gen_fig_08_04
)
from generate_gods_eye_poster import gen_fig_01_00

def generate_all():
    out_dir = os.path.join(os.path.dirname(TOOLS_DIR), "figures")
    os.makedirs(out_dir, exist_ok=True)
    print(f"--> Generating all Semiconductor CAD Vector Figures into: {out_dir}")

    generators = [
        # Chapter 1 Master Architecture Poster
        ("Section 01 - Figure 1-0 (God's-Eye Master Architecture Poster)", gen_fig_01_00),
        # Baseline Figures
        ("Section 02 - Figure 2-1 (Top-Level SoC)", gen_fig_02_01),
        ("Section 02 - Figure 2-2 (Core Cluster)", gen_fig_02_02),
        ("Section 03 - Figure 3-1 (5-Stage Pipeline)", gen_fig_03_01),
        ("Section 03 - Figure 3-2 (Fetch Unit)", gen_fig_03_02),
        ("Section 03 - Figure 3-3 (Decode & RegFile)", gen_fig_03_03),
        ("Section 03 - Figure 3-4 (ALU Datapath TI Fig 2-1)", gen_fig_03_04),
        ("Section 03 - Figure 3-5 (Radix-4 Mult & Div)", gen_fig_03_05),
        ("Section 03 - Figure 3-6 (Forwarding & Hazard)", gen_fig_03_06),
        ("Section 04 - Figure 4-1 (PLIC Architecture)", gen_fig_04_01),
        ("Section 04 - Figure 4-2 (RTC CDC Prescaler)", gen_fig_04_02),
        ("Section 04 - Figure 4-3 (Cold Boot & Reset Tree)", gen_fig_04_03),
        ("Section 05 - Figure 5-1 (AXI4 15x9 Crossbar)", gen_fig_05_01),
        ("Section 05 - Figure 5-2 (DDR4 Memory Controller)", gen_fig_05_02),
        ("Section 05 - Figure 5-3 (Shared L2 Cache)", gen_fig_05_03),
        ("Section 06 - Figure 6-1 (Security Enclave)", gen_fig_06_01),
        ("Section 06 - Figure 6-2 (Video ISP & HDMI)", gen_fig_06_02),
        ("Section 07 - Figure 7-1 (Sv39 MMU / TLB / PTW)", gen_fig_07_01),
        ("Section 08 - Figure 8-1 (8-Phase DV Methodology)", gen_fig_08_01),
        ("Section 08 - Figure 8-2 (Multi-Core Boot Benchmark)", gen_fig_08_02),
        # Functional, FSM & Timing Figures (Extension)
        ("Section 01 - Figure 1-1 (Address Map & Aperture Layout)", gen_fig_01_01),
        ("Section 02 - Figure 2-3 (RTL Module Hierarchy Tree)", gen_fig_02_03),
        ("Section 02 - Figure 2-4 (Reset Domains & Clock Gating)", gen_fig_02_04),
        ("Section 03 - Figure 3-7 (CPU Core Functional Block Diagram)", gen_fig_03_07),
        ("Section 03 - Figure 3-8 (Instruction Flow & Decision Tree)", gen_fig_03_08),
        ("Section 03 - Figure 3-9 (Load/Store Unit FSM)", gen_fig_03_09),
        ("Section 03 - Figure 3-10 (Pipeline Timing Diagram [RTL-derived])", gen_fig_03_10),
        ("Section 03 - Figure 3-11 (Divider 64-Cycle FSM & Timing)", gen_fig_03_11),
        ("Section 03 - Figure 3-12 (Multi-Hart Execution Timeline [Simulation-derived])", gen_fig_03_12),
        ("Section 04 - Figure 4-4 (Hardware Boot Sequence FSM)", gen_fig_04_04),
        ("Section 04 - Figure 4-5 (RTC CDC 1-Bit Toggle Timing [Simulation-derived])", gen_fig_04_05),
        ("Section 05 - Figure 5-4 (AXI4 5-Channel Handshake Timing [RTL-derived])", gen_fig_05_04),
        ("Section 05 - Figure 5-5 (DDR4 Initialization Flow & FSM)", gen_fig_05_05),
        ("Section 05 - Figure 5-6 (Dependency Graph & Deadlock Proof)", gen_fig_05_06),
        ("Section 05 - Figure 5-7 (Shared L2 MESI Coherence FSM)", gen_fig_05_07),
        ("Section 06 - Figure 6-3 (16550 UART Functional Block Diagram)", gen_fig_06_03),
        ("Section 06 - Figure 6-4 (Scatter-Gather DMA Architecture & FSM)", gen_fig_06_04),
        ("Section 06 - Figure 6-5 (AES-256 Symmetric Encryption 14-Round FSM)", gen_fig_06_05),
        ("Section 08 - Figure 8-3 (UVM Verification Environment Architecture)", gen_fig_08_03),
        ("Section 08 - Figure 8-4 (Multi-Core Boot Waveform Telemetry [Simulation-derived])", gen_fig_08_04),
    ]

    for desc, func in generators:
        path = func(out_dir)
        if not os.path.exists(path) or os.path.getsize(path) == 0:
            print(f"Error: Failed to generate {path} for {desc}", file=sys.stderr)
            sys.exit(1)

    print(f"--> Successfully generated all {len(generators)} CAD SVG figures.")

if __name__ == "__main__":
    generate_all()
