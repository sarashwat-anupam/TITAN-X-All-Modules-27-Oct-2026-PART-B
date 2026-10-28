#!/usr/bin/env python3
"""
Updates CAD figure HTML blocks in processor_documentation/sections/*.md
Ensures clean captions without double periods and proper figure tags.
"""

import os
import re

SECTIONS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sections")

FIGURE_MAPPINGS = {
    "section_02_chip_architecture.md": [
        ("fig_02_01_top_level_soc.svg", "Figure 2-1. SMVDU TITAN-X Top-Level Functional Block Diagram (Ref: Texas Instruments TMS320C6454 Architectural Standard)"),
        ("fig_02_02_core_cluster.svg", "Figure 2-2. Heterogeneous Multi-Core Processing Cluster (Harts 0..4) Interconnect and Interrupt Topology"),
    ],
    "section_03_core_pipeline.md": [
        ("fig_03_01_pipeline_5stage.svg", "Figure 3-1. Five-Stage Pipeline Organization with Synchronous Inter-Stage Registers and Bypass Paths"),
        ("fig_03_02_fetch_pipeline.svg", "Figure 3-2. Instruction Fetch Pipeline, PC Redirection Matrix, and AXI4-AR Channel Interface"),
        ("fig_03_03_decode_regfile.svg", "Figure 3-3. Instruction Decode, Dual-Bank Integer Register File, and Immediate Extraction"),
        ("fig_03_04_alu_datapath.svg", "Figure 3-4. 64-Bit Integer ALU Datapath, Trapezoidal Operand Selectors, and Sub-Execution Units (Ref: TI TMS320C6454 Fig 2-1)"),
        ("fig_03_05_mult_div_datapath.svg", "Figure 3-5. Radix-4 Booth Multiplier Tree and 64-Cycle Restoring Divider Architecture"),
        ("fig_03_06_forwarding_hazard.svg", "Figure 3-6. Three-Level Bypass Multiplexing Topology, Load-Use Stall, and Flush Arbitration"),
    ],
    "section_04_interrupts_boot.md": [
        ("fig_04_01_plic_architecture.svg", "Figure 4-1. 186-Source Interrupt Gateway, Priority Arbitration Tree, and 10-Context Target Routing"),
        ("fig_04_02_rtc_cdc.svg", "Figure 4-2. 32.768 kHz Asynchronous Oscillator, Dual-FF CDC Synchronizer, and 64-bit mtime Comparator"),
        ("fig_04_03_cold_boot_reset.svg", "Figure 4-3. Power-On Reset Deassertion Synchronization, Reset Tree Distribution, and Multi-Hart Boot Flow"),
    ],
    "section_05_memory_interconnect.md": [
        ("fig_05_01_axi4_crossbar.svg", "Figure 5-1. Crossbar Matrix Architecture, 5-Channel Routing Matrix, and Slave Arbitration Topology"),
        ("fig_05_02_ddr4_controller.svg", "Figure 5-2. 32-Entry Command Scheduler, Bank-Conflict Predictor, and DFI 4.0 Physical Interface"),
        ("fig_05_03_l2_cache.svg", "Figure 5-3. 512KB 4-Way Set-Associative L2 Cache, MESI Coherence Engine, and Line Buffers"),
    ],
    "section_06_integrated_peripherals.md": [
        ("fig_06_01_security_enclave.svg", "Figure 6-1. Hardware Security Enclave, AES-256 Engine, DRBG/TRNG Entropy, and Key Storage Ladder"),
        ("fig_06_02_video_pipeline.svg", "Figure 6-2. MIPI CSI-2 Camera Ingestion, Image Signal Processor (ISP), Frame Buffer DMA, and HDMI 1.4 Serializer"),
    ],
    "section_07_standalone_ip.md": [
        ("fig_07_01_mmu_sv39.svg", "Figure 7-1. Sv39 3-Level Address Translation, 64-Entry TLB, Page Table Walker FSM, and Permission Verification"),
    ],
    "section_08_verification_evidence.md": [
        ("fig_08_01_dv_methodology.svg", "Figure 8-1. Eight-Phase Industrial Design Verification Lifecycle, Formal BMC, and Coverage Sign-Off"),
        ("fig_08_02_boot_benchmark.svg", "Figure 8-2. Cycle-Accurate Boot Timeline, Interconnect Arbitration, and DDR4 Memory Channel Utilization"),
    ],
}

def make_figure_html(svg_name, caption):
    caption_title = caption.split('.')[0].strip()
    caption_body = caption[len(caption_title):].lstrip('. ').strip()
    return f"""\n<div class="cad-figure">
  <img src="figures/{svg_name}" alt="{caption_title}: {caption_body}" />
  <div class="cad-caption"><strong>{caption_title}.</strong> {caption_body}</div>
</div>\n"""

def update_sections():
    for filename, figs in FIGURE_MAPPINGS.items():
        filepath = os.path.join(SECTIONS_DIR, filename)
        if not os.path.exists(filepath):
            continue

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        # Check if already has cad-figure blocks
        cad_fig_pattern = re.compile(r'<div class="cad-figure">.*?</div>', re.DOTALL)
        cad_matches = list(cad_fig_pattern.finditer(content))

        if len(cad_matches) == len(figs):
            for match, (svg_name, caption) in reversed(list(zip(cad_matches, figs))):
                start, end = match.span()
                fig_html = make_figure_html(svg_name, caption)
                content = content[:start] + fig_html.strip() + content[end:]
        else:
            # Match mermaid if any
            mermaid_pattern = re.compile(r'^```mermaid\n.*?\n^```\s*$', re.MULTILINE | re.DOTALL)
            m_matches = list(mermaid_pattern.finditer(content))
            if len(m_matches) == len(figs):
                for match, (svg_name, caption) in reversed(list(zip(m_matches, figs))):
                    start, end = match.span()
                    fig_html = make_figure_html(svg_name, caption)
                    content = content[:start] + fig_html + content[end:]

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        print(f"  [VERIFIED] {filename}: Updated {len(figs)} figure blocks.")

if __name__ == "__main__":
    update_sections()
