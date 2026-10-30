#!/usr/bin/env python3
"""
CAD Vector Diagrams for Section 02: Chip Architecture (Refined Layout)
- Figure 2-1: Top-Level Functional Block Diagram (TI TMS320C6454 Fig 1-2 Standard)
- Figure 2-2: Heterogeneous Multi-Core Processing Cluster (Harts 0..4)
"""

import os
from cad_engine import CadCanvas

def gen_fig_02_01(out_dir):
    c = CadCanvas(840, 680, title="Figure 2-1: SMVDU TITAN-X Top-Level Functional Block Diagram")

    # Header block (TI Style)
    c.text(25, 22, "SMVDU TITAN-X SoC", font_size=11, font_weight="bold", text_anchor="start")
    c.text(815, 22, "SMVDU VLSI LABS", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 815, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 2-1. Top-Level Functional Block Diagram (Ref: TI TMS320C6454 Standard)", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # Outer chip boundary (TITAN-X SoC)
    chip_x, chip_y, chip_w, chip_h = 135, 55, 680, 530
    c.draw_chip_frame(chip_x, chip_y, chip_w, chip_h, chip_label="TITAN-X SoC", sublabel="64-Bit RISC-V Heterogeneous Application SoC")

    # 1. External Off-Chip Devices (Left Column outside chip)
    ext_devices = [
        ("DDR4 SDRAM", "2GB 32b @ 1.2GHz", 75, "32"),
        ("QSPI Flash", "256MB Boot/Code", 120, "4"),
        ("Ethernet PHY", "10/100/1000 RGMII", 165, "4"),
        ("PCIe Gen2 x1", "5.0 GT/s Slot", 210, "2"),
        ("USB 2.0 PHY", "480 Mbps OTG", 255, "2"),
        ("MIPI CSI-2", "2-Lane Camera", 300, "2"),
        ("HDMI 1.4 Sink", "1080p60 Display", 345, "4"),
        ("CAN Trans.", "2x Industrial CAN", 390, "2"),
        ("UART Drivers", "5x RS-232/485", 435, "2"),
        ("I2C/SPI/GPIO", "Sensor/IO Headers", 480, "32"),
    ]

    for title, sub, y_pos, bwidth in ext_devices:
        c.draw_block(15, y_pos, 95, 34, title, subtitle=sub, font_size=7.2)
        c.draw_manhattan_bus([(110, y_pos + 17), (145, y_pos + 17)], arrow="both", slash=True, bus_width=bwidth)

    # 2. Stacked On-Chip Peripheral Controllers (Left Column inside chip)
    onchip_controllers = [
        ("DDR4 Controller", "32-Entry Sched. [A]", 75, "A"),
        ("BootROM & QSPI", "0x1000_0000 [C]", 120, "C"),
        ("Gigabit MAC", "AXI4-DMA M10", 165, ""),
        ("PCIe Controller", "AXI4-DMA M11", 210, ""),
        ("USB 2.0 OTG", "AXI4-DMA M12", 255, ""),
        ("Video ISP Top", "AXI-Stream Pipeline", 300, ""),
        ("HDMI Serializer", "TMDS 10:1 PHY", 345, ""),
        ("2x CAN 2.0B", "APB Peripheral [D]", 390, "D"),
        ("5x 16550 UARTs", "APB Peripheral [D]", 435, "D"),
        ("GPIO / Timers", "32-bit APB IO [D]", 480, "D"),
    ]

    for title, sub, y_pos, note in onchip_controllers:
        c.draw_block(145, y_pos, 115, 34, title, subtitle=sub, note_ref=note, font_size=7.2)

    # 3. Primary Switched Central Resource (Central AXI4 Crossbar Backbone)
    c.draw_bus_backbone(272, 75, 48, 440, "Primary\nSwitched\nCentral\nResource\n(AXI4 Matrix\n15M x 9S\n64-bit)\n[B]", orientation="vertical")

    for idx, (_, _, y_pos, _) in enumerate(onchip_controllers[:7]):
        c.draw_manhattan_bus([(260, y_pos + 17), (272, y_pos + 17)], arrow="both", slash=(idx == 0), bus_width="64")

    # Secondary Switched Central Resource (APB Bridge for peripherals 7..9)
    c.draw_bus_backbone(335, 390, 32, 124, "APB\nBridge\n[D]", orientation="vertical")
    c.draw_manhattan_bus([(320, 452), (335, 452)], arrow="both", slash=True, bus_width="32")
    
    for _, _, y_pos, _ in onchip_controllers[7:]:
        c.draw_manhattan_bus([(260, y_pos + 17), (335, y_pos + 17)], arrow="both", slash=True, bus_width="32")

    # 4. Megamodule: Heterogeneous Multi-Core Compute Cluster (Right side dashed box)
    c.draw_subsystem_boundary(385, 92, 415, 405, label="Heterogeneous Multi-Core Processing Megamodule (Harts 0..4)", note_ref="C")

    # Connect AXI4 Backbone to Megamodule
    c.draw_manhattan_bus([(320, 145), (385, 145)], arrow="both", slash=True, bus_width="64", label="M0..M9")
    c.draw_manhattan_bus([(320, 255), (385, 255)], arrow="both", slash=True, bus_width="64", label="L2 Snoop")

    # Shared L2 Cache & Security Enclave inside Megamodule
    c.draw_block(400, 115, 220, 30, "Shared L2 Cache Subsystem", subtitle="512KB Standalone IP [Bypassed in Top]", font_size=7.2)
    c.draw_block(630, 115, 155, 30, "Security Enclave", subtitle="AES-256 / DRBG / TRNG / ROM", font_size=7.2)

    # L1 Caches & MMU (Standalone IP demarcation)
    c.draw_block(400, 150, 185, 26, "L1 I/D Caches (32KB)", subtitle="[Standalone IP Library]", font_size=7.0)
    c.draw_block(400, 182, 185, 26, "Sv39 MMU & FPU", subtitle="[Standalone IP Library]", font_size=7.0)

    # PLIC & CLINT Interrupt Controllers
    c.draw_block(595, 150, 190, 58, "PLIC & Interrupt Gateway", subtitle="186 Sources | 10 Execution Contexts\nRTC 5-Hart Timer & CLINT IP", font_size=7.2)

    # CPU Core Sub-Complex (Inner dashed box)
    c.draw_subsystem_boundary(400, 218, 385, 262, label="64-Bit RISC-V Core Execution Complex (`rv_core_top`)")

    c.draw_block(415, 242, 165, 26, "Instruction Fetch & Dispatch", subtitle="32-bit Fetch Buffer / PC Gen", font_size=7.2)
    c.draw_block(590, 242, 180, 26, "Branch Target Predictor", subtitle="BTB & BHT Direction FSM", font_size=7.2)

    c.draw_block(415, 274, 165, 26, "Instruction Decode & Formatter", subtitle="R, I, S, B, U, J Immediate Unit", font_size=7.2)
    c.draw_block(590, 274, 180, 26, "Sv39 MMU & 64-Entry TLB", subtitle="3-Level Page Table Walk", font_size=7.2)

    # Register File (Subdivided Even / Odd)
    c.draw_subdivided_regfile(415, 308, 165, 62, "Register File (Bank A)", "Register File (Bank B)", 
                              "Even: x0, x2, ... x30 (64-bit)", 
                              "Odd: x1, x3, ... x31 (64-bit)")

    # Execution Units (.ALU, .M, .D)
    c.draw_block(590, 308, 85, 62, ".ALU Unit\n64-bit Adder\nBarrel Shifter\nBitwise Logic", font_size=6.8)
    c.draw_block(685, 308, 85, 62, ".MD Unit\nRadix-4 Mult\nWallace Tree\nRestoring Div", font_size=6.8)

    # Bypass & Forwarding Unit
    c.draw_block(415, 380, 355, 24, "3-Level Operand Forwarding & Hazard Resolution Network (`rv_core_top.v`)", font_size=6.8)
    c.draw_block(415, 410, 355, 24, "Memory Stage (AXI4-M Load/Store) & Write-Back Commit", font_size=6.8)
    c.draw_block(415, 440, 355, 24, "CSR Unit (Zicsr), Privilege Mode Control (M/S/U) & Trap Vector", font_size=6.8)

    # 5. Bottom System Management Blocks
    c.draw_block(385, 505, 175, 34, "Clock & PLL Controllers", subtitle="PLL1 (CPU), PLL2 (DDR), PLL3 (Pix)", font_size=7.2)
    c.draw_block(570, 505, 155, 34, "Reset Sync Tree [E]", subtitle="2-FF Deassertion (`rst_sync.v`)", note_ref="E", font_size=7.2)
    c.draw_block(735, 505, 65, 34, "DECERR\nResponder", subtitle="S3..S8 [B]", font_size=6.8)

    c.draw_block(385, 545, 415, 24, "Device Configuration Logic & JTAG IEEE 1149.1 TAP Controller", font_size=7.2)

    # 6. Footnotes (TI Figure 1-2 standard)
    notes = [
        ("A", "DDR4 controller supports 32-bit single-channel 1.2 GHz operation with 32-entry out-of-order page-hit command scheduling."),
        ("B", "AXI4 Crossbar implements non-blocking 5-channel matrix (AW, W, B, AR, R) routing 15 masters to 9 slaves with DECERR decoding."),
        ("C", "Hart 0 boots immediately from 0x1000_0000 BootROM; Harts 1..4 are hardware parked in low-power WFI state awaiting software IPI."),
        ("D", "APB Bridge decouples low-speed industrial peripherals (UART, CAN, RTC, GPIO) onto a synchronous 50 MHz APB domain."),
        ("E", "L2 cache module is validated standalone; monolithic top couples cores directly to crossbar and DDR4 controller.")
    ]
    c.draw_footnotes(35, 600, notes)

    out_path = os.path.join(out_dir, "fig_02_01_top_level_soc.svg")
    c.save(out_path)
    return out_path

def gen_fig_02_02(out_dir):
    c = CadCanvas(820, 520, title="Figure 2-2: Heterogeneous Multi-Core Processing Cluster")

    c.text(25, 22, "SMVDU TITAN-X Microarchitecture", font_size=10, font_weight="bold", text_anchor="start")
    c.text(795, 22, "Hart 0..4 Cluster Topology", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 795, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 2-2. Multi-Core Cluster Interconnect, Interrupt Distribution, and Cache Topology", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # Cluster perimeter
    c.draw_subsystem_boundary(30, 55, 760, 400, label="5-Core Heterogeneous RISC-V Processing Cluster (`titan_x_top.v`)")

    # 5 Cores arranged horizontally
    core_w, core_h = 135, 220
    core_y = 106
    start_x = 45
    spacing = 150

    # Ground truth master assignments from titan_x_top.v:
    # Hart 0: M0 (IF), M4 (Data)
    # Hart 1: M1 (IF), M5 (Data)
    # Hart 2: M2 (IF), M6 (Data)
    # Hart 3: M3 (IF), M7 (Data)
    # Hart 4 Monitor: M8 (IF), M9 (Data)
    cores_info = [
        ("Hart 0 (Core 0)", "RV64IM App Master\nM-Mode / S-Mode\nM0: Fetch | M4: Data\nPLIC[0,1] / RTC[0]"),
        ("Hart 1 (Core 1)", "RV64IM Compute Hart\nDedicated Acceleration\nM1: Fetch | M5: Data\nPLIC[2,3] / RTC[1]"),
        ("Hart 2 (Core 2)", "RV64IM Compute Hart\nDedicated Acceleration\nM2: Fetch | M6: Data\nPLIC[4,5] / RTC[2]"),
        ("Hart 3 (Core 3)", "RV64IM Compute Hart\nDedicated Acceleration\nM3: Fetch | M7: Data\nPLIC[6,7] / RTC[3]"),
        ("Hart 4 (Core 4)", "RV64IMAC Monitor\nReal-Time OS Supervisory\nM8: Fetch | M9: Data\nPLIC[8,9] / RTC[4]"),
    ]

    core_masters = [
        (0, 4),  # Hart 0
        (1, 5),  # Hart 1
        (2, 6),  # Hart 2
        (3, 7),  # Hart 3
        (8, 9),  # Hart 4 Monitor
    ]

    for idx, (title, details) in enumerate(cores_info):
        cx = start_x + idx * spacing
        c.draw_container_box(cx, core_y, core_w, core_h, title, subtitle=details, header_h=56, font_size=7.5)
        
        # Internal core details boxes
        c.draw_block(cx + 8, core_y + 58, core_w - 16, 22, "5-Stage Pipeline Spine\nIF-ID-EX-MEM-WB [Active]", font_size=6.6)
        c.draw_block(cx + 8, core_y + 84, core_w - 16, 22, "Dual AXI4 Master Ports\nimem / dmem [Active]", font_size=6.6)
        c.draw_block(cx + 8, core_y + 110, core_w - 16, 22, "Privilege & CSR Unit\nMSTATUS/MEPC [Active]", font_size=6.6)
        c.draw_block(cx + 8, core_y + 136, core_w - 16, 22, "L1I/D 32KB Caches\n[Standalone IP Library]", font_size=6.6)
        c.draw_block(cx + 8, core_y + 162, core_w - 16, 22, "MMU Sv39 & FPU\n[Standalone IP Library]", font_size=6.6)

        # AXI4 Master buses leaving bottom of each core with exact RTL Master IDs
        im_id, dm_id = core_masters[idx]
        c.draw_manhattan_bus([(cx + 35, core_y + core_h), (cx + 35, 355)], arrow="end", slash=False)
        c.text(cx + 31, 342, f"M{im_id}", font_size=6.5, font_weight="bold", text_anchor="end")
        
        c.draw_manhattan_bus([(cx + 100, core_y + core_h), (cx + 100, 355)], arrow="end", slash=False)
        c.text(cx + 104, 342, f"M{dm_id}", font_size=6.5, font_weight="bold", text_anchor="start")

    # Primary Switched Central Resource (AXI4 Crossbar) Bar
    c.draw_block(45, 355, 740, 36, "Primary Switched Central Resource: 15M x 9S AXI4 Crossbar Fabric (64-Bit Data, 40-Bit Address)", 
                 subtitle="Directly Aggregates Core Master Traffic (M0..M9) | Routes to DDR4 Controller (S0) & BootROM (S2)", font_size=7.5)

    # PLIC & RTC Interrupt distribution bus on top (clears subsystem boundary title at y=69)
    c.draw_bus_backbone(45, 80, 740, 18, "PLIC External Interrupt Bus (10 Contexts: M/S Mode) & RTC Timer IRQ Bus (5 Harts)", orientation="horizontal")
    
    # Interrupt drop lines to each core
    for idx in range(5):
        cx = start_x + idx * spacing + core_w / 2
        c.draw_manhattan_bus([(cx, 98), (cx, core_y)], arrow="end", slash=False)

    # Footnotes
    notes = [
        ("A", "Hart 0 is the primary bootloader master releasing secondary cores (Harts 1..4) from WFI sleep via inter-processor interrupts."),
        ("B", "Core masters M0..M9 directly drive AXI4 crossbar. L1 caches, L2 cache, MMU, and FPU exist as verified standalone IP."),
        ("C", "Total cluster bandwidth into AXI4 fabric exceeds 19.2 GB/s at 100 MHz clock frequency under direct crossbar routing.")
    ]
    c.draw_footnotes(35, 470, notes)

    out_path = os.path.join(out_dir, "fig_02_02_core_cluster.svg")
    c.save(out_path)
    return out_path

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures")
    os.makedirs(out, exist_ok=True)
    gen_fig_02_01(out)
    gen_fig_02_02(out)
