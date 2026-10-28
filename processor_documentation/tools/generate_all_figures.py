#!/usr/bin/env python3
"""
Master Orchestrator for TITAN-X Semiconductor CAD Vector Figures Generation
Synthesizes all 19 diagrams matching Texas Instruments TMS320C6454 CAD standards.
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

def generate_all():
    out_dir = os.path.join(os.path.dirname(TOOLS_DIR), "figures")
    os.makedirs(out_dir, exist_ok=True)
    print(f"--> Generating all 19 Semiconductor CAD Vector Figures into: {out_dir}")

    generators = [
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
    ]

    for desc, func in generators:
        path = func(out_dir)
        if not os.path.exists(path) or os.path.getsize(path) == 0:
            print(f"Error: Failed to generate {path} for {desc}", file=sys.stderr)
            sys.exit(1)

    print(f"--> Successfully generated all {len(generators)} CAD SVG figures.")

if __name__ == "__main__":
    generate_all()
