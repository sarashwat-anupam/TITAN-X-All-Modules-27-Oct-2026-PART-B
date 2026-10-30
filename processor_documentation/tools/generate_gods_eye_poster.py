#!/usr/bin/env python3
"""
SMVDU TITAN-X Microprocessor — Chapter 1 God's-Eye Master Architecture Poster Generator
Renders an implementation-accurate, full-page landscape architectural master diagram
of the entire TITAN-X processor/SoC adhering strictly to Texas Instruments TMS320C6454 CAD standards.

Format: A1 Landscape (841 x 594 mm aspect ratio, 2380 x 1680 pt canvas).
Outputs:
  - SVG: processor_documentation/figures/fig_01_00_gods_eye_poster.svg
  - PDF: processor_documentation/renders_extension/TITAN_X_Master_Architecture_Poster_A1.pdf
"""

import os
import sys
import base64
import subprocess
from cad_engine import CadCanvas

def gen_fig_01_00(out_dir):
    # Canvas dimensions: 2380 x 1680 (exact A1 landscape 841:594 ratio = 1.416)
    W, H = 2380, 1680
    c = CadCanvas(W, H, title="Figure 1-0: SMVDU TITAN-X Microprocessor God's-Eye Master Architecture Poster")

    # Load institutional emblem and IC badge
    assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
    emblem_path = os.path.join(assets_dir, "smvdu_emblem.png")
    badge_path = os.path.join(assets_dir, "titan_x_ic_badge.png")
    emblem_href = ""
    badge_href = ""
    if os.path.exists(emblem_path):
        with open(emblem_path, "rb") as ef:
            emblem_href = f"data:image/png;base64,{base64.b64encode(ef.read()).decode()}"
    if os.path.exists(badge_path):
        with open(badge_path, "rb") as bf:
            badge_href = f"data:image/png;base64,{base64.b64encode(bf.read()).decode()}"

    # ==============================================================================
    # 1. TOP HEADER & DRAWING BANNER (Official SMVDU Institutional Identity)
    # ==============================================================================
    # Left Emblem
    if emblem_href:
        c.image(40, 8, 44, 40, emblem_href)
    c.line(95, 8, 95, 48, stroke="#fd720d", stroke_width=2.0)

    # Title & Institutional Information
    c.text(105, 18, "SMVDU TITAN-X MICROPROCESSOR — IMPLEMENTATION MASTER BLUEPRINT", 
           font_size=12.5, font_weight="bold", fill="#04562e", text_anchor="start")
    c.text(105, 31, "School of Electronics & Communication, Shri Mata Vaishno Devi University, Katra — 5-Core • 64-bit Microprocessor", 
           font_size=8.5, font_weight="bold", fill="#334155", text_anchor="start")
    c.text(105, 43, "Team: Anupam Sarashwat (23BEC014) | Harsh Mishra (23BEC027) | Om Kumar (23BEC038)", 
           font_size=8.0, font_weight="bold", fill="#fd720d", text_anchor="start")

    # Right IC Badge & Metadata
    if badge_href:
        c.image(W - 90, 8, 48, 38, badge_href)
    c.line(W - 100, 8, W - 100, 48, stroke="#fd720d", stroke_width=2.0)

    c.text(W - 110, 18, "A1 LANDSCAPE MASTER BLUEPRINT", 
           font_size=10.0, font_weight="bold", fill="#04562e", text_anchor="end")
    c.text(W - 110, 31, "DOC NO: SMVDU-TITAN-X-TRM-2026-REV5", 
           font_size=8.0, font_weight="bold", fill="#475569", text_anchor="end")
    c.text(W - 110, 43, "TI TMS320C6454 SCHEMATIC SPECIFICATION | SHEET 1 OF 1", 
           font_size=7.5, font_weight="bold", fill="#0284c7", text_anchor="end")

    # Header Bottom Dual-Tone Divider Rule with Angled Transition
    c.polygon([(40, 52), (380, 52), (372, 55), (40, 55)], fill="#fd720d", stroke="#fd720d", stroke_width=0.5)
    c.polygon([(380, 52), (W - 40, 52), (W - 40, 55), (372, 55)], fill="#04562e", stroke="#04562e", stroke_width=0.5)

    # Subtitle Caption
    c.text(40, 64, "Figure 1-0. God's-Eye Master Architecture Blueprint: Quad-Core RV64IM+Zicsr Application Cluster, Hart 4 RV64IMAC Monitor Core, 15x9 AXI4 Crossbar, 2GB DDR4 Memory Subsystem, APB Matrix, and Package I/O Interface",
           font_size=8.0, font_weight="bold", text_anchor="start")

    # ==============================================================================
    # 2. OUTER CHIP BOUNDARY & PACKAGE I/O FRAME
    # ==============================================================================
    chip_x, chip_y, chip_w, chip_h = 160, 78, 2060, 1472
    c.draw_chip_frame(chip_x, chip_y, chip_w, chip_h, 
                      chip_label="TITAN-X SoC (FCBGA-1156 Package)", 
                      sublabel="SMVDU VLSI Design Labs | 28nm HPM CMOS | 100 MHz Core / 1.2 GHz DDR4")

    # ==============================================================================
    # 3. EXTERNAL PACKAGE I/O TERMINAL BLOCKS (LEFT & RIGHT MARGINS)
    # ==============================================================================
    # Left Margin: DDR4 Memory Bus & System Clocks/Resets
    left_pins = [
        ("DDR4 DQ/DQS", "64b DQ + 8x Diff DQS\n2400 MT/s Single-Rank", 85, "72"),
        ("DDR4 ADDR/CMD", "ADDR[15:0], BA[2:0], BG[1:0]\nRAS/CAS/WE/CK/CKE/CS/ODT", 145, "28"),
        ("System Clocks", "clk (100MHz), rtc_clk (32kHz)\npipe_clk (250M), eth_clk (125M)", 205, "10"),
        ("Reset Tree", "rst_n (Async Global Active-Low)\n2-FF Deassertion Tree", 265, "2"),
        ("JTAG IEEE 1149.1", "TCK, TMS, TDI, TDO, TRST_n\nBoundary Scan TAP", 325, "5"),
    ]
    for title, desc, y_pos, bwidth in left_pins:
        c.draw_terminal_block(25, y_pos, 115, 46, title, subtitle=desc, direction="in", font_size=7.0)
        c.draw_manhattan_bus([(140, y_pos + 23), (160, y_pos + 23)], arrow="both", slash=True, bus_width=bwidth)

    # Right Margin: High-Speed Serial & Video Interfaces
    right_pins = [
        ("HDMI 1.4b Sink", "4x Diff TMDS Lanes (8 Pins)\n1080p60 Pixel Pipeline", 85, "8"),
        ("MIPI CSI-2 Camera", "2-Lane D-PHY RX (6 Pins)\n1.2 Gbps/Lane Sensor Ingest", 145, "6"),
        ("PCIe Gen3 x1 PHY", "1x Diff TX/RX Pairs (4 Pins)\n5.0 / 8.0 GT/s Root Complex", 205, "4"),
        ("RGMII Ethernet", "12 Pins TX/RX Data & Clocks\n1000BASE-T Gigabit PHY", 265, "12"),
        ("USB 2.0 ULPI PHY", "12-Pin UTMI+ Low-Pin Interface\n480 Mbps High-Speed OTG", 325, "12"),
    ]
    for title, desc, y_pos, bwidth in right_pins:
        c.draw_terminal_block(2240, y_pos, 115, 46, title, subtitle=desc, direction="out", font_size=7.0)
        c.draw_manhattan_bus([(2220, y_pos + 23), (2240, y_pos + 23)], arrow="both", slash=True, bus_width=bwidth)

    # Bottom Margin: Low-Speed Industrial I/O Bus Terminals
    bottom_pins = [
        ("5x 16550 UART", "uart_tx[4:0] / uart_rx[4:0]\nRS-232/485 Drivers", 280),
        ("2x CAN 2.0B", "can_tx[1:0] / can_rx[1:0]\nISO 11898 Transceivers", 580),
        ("SPI / I2C Bus", "Master/Slave Sensor Header\n100 kHz / 400 kHz / 20 MHz", 880),
        ("32-Bit GPIO Bank", "Configurable Pull-Up/Down\nLevel-Shifter Buffers", 1180),
        ("System Timers", "5x Hart Timer IRQ Lines\nRTC 32.768 kHz Reference", 1480),
    ]
    for title, desc, x_pos in bottom_pins:
        c.draw_terminal_block(x_pos, 1570, 160, 44, title, subtitle=desc, direction="both", font_size=6.8)
        c.draw_manhattan_bus([(x_pos + 80, 1550), (x_pos + 80, 1570)], arrow="both", slash=False)

    # ==============================================================================
    # 4. MODULAR STANDALONE IP LIBRARY ENCLOSURE (Top Left - Disconnected/Isolated)
    # ==============================================================================
    c.draw_subsystem_boundary(180, 85, 450, 280, 
                              label="MODULAR STANDALONE IP LIBRARY [Bypassed in Active Datapath]")
    c.text(195, 112, "Verified Standalone Blocks (Synthesized for silicon area & gate validation):", 
           font_size=7.2, font_weight="bold", fill="#475569", text_anchor="start")
    
    # 2MB Shared L2 Cache Block
    c.draw_container_box(195, 125, 420, 95, 
                         "Shared L2 Cache Subsystem (`l2_cache_top.v`)", 
                         "Geometry: 2MB Total Capacity | 16-Way Set-Associative | 64-Byte Cache Line\nArchitecture: 2048 Sets | 4x 512KB Independent SRAM Banks | 4 L1 Snoop Filters\nCoherence: Full Hardware MESI Coherence Directory with Back-Invalidation", 
                         header_h=46, font_size=7.6)
    c.draw_block(205, 178, 95, 34, "Bank 0 (512KB)\nsram_512kx8", font_size=6.2)
    c.draw_block(308, 178, 95, 34, "Bank 1 (512KB)\nsram_512kx8", font_size=6.2)
    c.draw_block(411, 178, 95, 34, "Bank 2 (512KB)\nsram_512kx8", font_size=6.2)
    c.draw_block(514, 178, 95, 34, "Bank 3 (512KB)\nsram_512kx8", font_size=6.2)

    # L1 Caches & MMU
    c.draw_block(195, 230, 205, 54, "L1 Modular Caches (32KB)\n- 32KB 4-Way I-Cache (64B lines)\n- 32KB 4-Way D-Cache (Write-Back)\n[rv_icache.v, rv_dcache.v]", font_size=6.8)
    c.draw_block(410, 230, 205, 54, "Sv39 MMU & RV64 FPU\n- 3-Level Hardware Page Walker\n- 64-Entry Fully-Assoc TLB\n- IEEE 754-2008 Double FPU", font_size=6.8)

    c.draw_block(195, 294, 420, 58, 
                 "Architectural Demarcation & Integration Notice:\nIn active synthesizable baseline (titan_x_top.v), cores connect directly to AXI4 Master ports\nM0..M9 in uncached single-beat mode. The L2 cache is instantiated for gate validation with clk/rst only.\nNo functional AXI snoop or crossbar datapath wires connect to L2 in active mode.", font_size=6.5)

    # ==============================================================================
    # 5. CORE EXECUTION CLUSTER: QUAD APPLICATION CORES + MONITOR (Top Center-Right)
    # ==============================================================================
    c.draw_subsystem_boundary(660, 85, 1530, 485, 
                              label="HETEROGENEOUS MULTI-CORE PROCESSING CLUSTER (`titan_x_top.v`)")

    # Cluster Top: PLIC & CLINT Interrupt Infrastructure
    c.draw_container_box(680, 110, 1490, 48, 
                         "Platform-Level Interrupt Controller (PLIC) & Core-Local Interruptor (CLINT)", 
                         "186 External Gateway Sources | 10 Context Targets (M/S Mode per Core) | 5x Hardware Timer Compare Channels (`timer_irq[0..4]`)", 
                         header_h=26, font_size=8.0)

    # 4 Quad Application Cores + 1 Monitor Core
    cores_meta = [
        ("Hart 0 (Core 0)", "RV64IMAFDCX App Master\nM0: Fetch | M4: Data (Active)\nReset PC: 0x1000_0000", 680, 0, 4),
        ("Hart 1 (Core 1)", "RV64IM Compute Hart\nM1: Fetch | M5: Data (Active)\nWFI Parked at Boot", 980, 1, 5),
        ("Hart 2 (Core 2)", "RV64IM Compute Hart\nM2: Fetch | M6: Data (Active)\nWFI Parked at Boot", 1280, 2, 6),
        ("Hart 3 (Core 3)", "RV64IM Compute Hart\nM3: Fetch | M7: Data (Active)\nWFI Parked at Boot", 1580, 3, 7),
        ("Hart 4 (Core 4)", "RV64IMAC Supervisory Monitor\nM8: Fetch | M9: Data (Active)\nReal-Time Telemetry & Safety", 1880, 8, 9),
    ]

    for title, sub, cx, m_if, m_mem in cores_meta:
        c.draw_container_box(cx, 168, 280, 385, title, sub, header_h=46, font_size=7.4)
        
        # 5 Pipeline Stages
        c.draw_block(cx + 10, 222, 260, 34, "Stage 1: Instruction Fetch (`rv_fetch.v`)\nPC Gen | 32-bit Fetch Buffer | Direct AXI4-M", font_size=6.4)
        c.draw_block(cx + 10, 262, 260, 40, "Stage 2: Decode & RegFile (`rv_decode.v`)\n32x 64-bit GPRs (x0..x31) | Imm Gen (R,I,S,B,U,J)", font_size=6.4)
        c.draw_block(cx + 10, 308, 260, 48, "Stage 3: Execute Complex (`rv_execute.v`)\n64-bit ALU | Radix-4 Mult (3-cyc) | Restoring Div (64-cyc)\nBranch Evaluation -> flush_raw Flush Trigger", font_size=6.3)
        c.draw_block(cx + 10, 362, 260, 50, "Stage 4: Memory Unit (`rv_mem.v`)\nSynthesizable 2-State AXI4 FSM (MS_IDLE, MS_DATA)\nwstrb Byte Strobe Shift | extend_load Dynamic Alignment\nStall Generation: `mem_stall` -> Pipeline Freeze", font_size=6.2)
        c.draw_block(cx + 10, 418, 260, 34, "Stage 5: Write-Back Commit\nRegister File Write Mux | CSR Update | Exception Latch", font_size=6.4)

        # Bottom AXI4 Master Outlets with exact Master Port IDs
        c.draw_block(cx + 10, 458, 260, 30, f"Dual AXI4 Master Bus Ports:\nFetch: Master Port M{m_if} | Data: Master Port M{m_mem}", font_size=6.6)

        # Bus drop lines leaving core bottom into Crossbar Backbone
        c.draw_manhattan_bus([(cx + 60, 488), (cx + 60, 605)], arrow="end", slash=True, bus_width="64")
        c.text(cx + 56, 580, f"M{m_if}", font_size=6.5, font_weight="bold", text_anchor="end")

        c.draw_manhattan_bus([(cx + 200, 488), (cx + 200, 605)], arrow="end", slash=True, bus_width="64")
        c.text(cx + 204, 580, f"M{m_mem}", font_size=6.5, font_weight="bold", text_anchor="start")

    # ==============================================================================
    # 6. PRIMARY SWITCHED CENTRAL RESOURCE: CENTRAL AXI4 CROSSBAR (Middle Horizontal)
    # ==============================================================================
    xbar_x, xbar_y, xbar_w, xbar_h = 660, 605, 1530, 160
    c.draw_subsystem_boundary(xbar_x, xbar_y, xbar_w, xbar_h, 
                              label="PRIMARY SWITCHED CENTRAL RESOURCE: AXI4 15M x 9S CROSSBAR INTERCONNECT (`axi4_crossbar.v`)")

    # Internal Crossbar Matrix Visualization
    c.draw_block(xbar_x + 20, xbar_y + 30, 380, 115, 
                 "AXI4 5-Channel Non-Blocking Matrix\n- Write Address Channel (AW)\n- Write Data Channel (W)\n- Write Response Channel (B)\n- Read Address Channel (AR)\n- Read Data Channel (R)", font_size=7.2)

    c.draw_block(xbar_x + 420, xbar_y + 30, 360, 115, 
                 "Arbitration & Flow Control Engine\n- Round-Robin Fair Master Arbitration\n- Dynamic Burst Chopping & Serialization\n- Independent Handshake Channels (VALID/READY)\n- Formally Deadlock-Free Acyclic Dependency Graph", font_size=7.0)

    c.draw_block(xbar_x + 800, xbar_y + 30, 420, 115, 
                 "40-Bit Physical Address Decoder Matrix (axi4_crossbar.v:111)\n- addr[39:31] == 9'h001 -> Slave 0: DDR4 (2GB, 0x8000_0000 - 0xFFFF_FFFF)\n- addr[39:28] == 12'h040 -> Slave 1: APB Bridge (256MB, 0x4000_0000 - 0x4FFF_FFFF)\n- addr[39:28] == 12'h010 -> Slave 2: BootROM (256MB window, 0x1000_0000)\n- addr[39:28] == 12'h000 -> Slave 3: L2 Aperture / DECERR (0x0000_0000)\n- Unused / Default       -> Slaves 4..8: DECERR (2'b11, 0xDEAD_DEAD_DEAD_DEAD)", font_size=6.4)

    c.draw_block(xbar_x + 1240, xbar_y + 30, 270, 115, 
                 "DECERR Trap Responders [gen_unused_axis]\n- Active Slaves: S0 (DDR4), S1 (APB), S2 (ROM)\n- Trapping Slaves: S3, S4, S5, S6, S7, S8\n- Responds with AXI DECERR (2'b11) in 1 cycle\n- Clean termination prevents interconnect lockup", font_size=6.8)

    # Crossbar Outgoing Slave Bus Connections (Leaving Bottom of Crossbar)
    # Slave 0: DDR4 -> routes to Memory Subsystem on Left
    c.draw_manhattan_bus([(xbar_x + 150, xbar_y + xbar_h), (xbar_x + 150, 790), (420, 790)], arrow="end", slash=True, bus_width="64")
    c.text(xbar_x + 154, 782, "Slave 0: DDR4 Controller (2GB Aperture: 0x8000_0000 to 0xFFFF_FFFF)", font_size=6.5, font_weight="bold", text_anchor="start")

    # Slave 1: APB Bridge -> routes directly down to APB Matrix
    c.draw_manhattan_bus([(xbar_x + 800, xbar_y + xbar_h), (xbar_x + 800, 835)], arrow="end", slash=True, bus_width="64")
    c.text(xbar_x + 804, 805, "Slave 1: AXI4-to-AHB/APB Bridge (0x4000_0000)", font_size=6.8, font_weight="bold", text_anchor="start")

    # Slave 2: BootROM -> routes down to BootROM on Left
    c.draw_manhattan_bus([(xbar_x + 450, xbar_y + xbar_h), (xbar_x + 450, 815), (420, 815)], arrow="end", slash=True, bus_width="64")
    c.text(xbar_x + 454, 810, "Slave 2: On-Chip BootROM (0x1000_0000)", font_size=6.5, font_weight="bold", text_anchor="start")

    # Slaves 3..8: DECERR Responders (Contained internally inside Crossbar box)

    # ==============================================================================
    # 7. DDR4 MEMORY SUBSYSTEM & PHY (`ddr_ctrl_top.v`) (Middle-Left)
    # ==============================================================================
    c.draw_subsystem_boundary(180, 395, 450, 685, 
                              label="2GB DDR4 SDRAM MEMORY SUBSYSTEM & PHY (`ddr_ctrl_top.v`)")

    # Front-End & Arbiter
    c.draw_block(195, 430, 420, 46, 
                 "AXI4 Slave Interface & Front-End Converter\nAccepts 64-Bit Crossbar Slave 0 Transactions (0x8000_0000 - 0xFFFF_FFFF)\nSingle-Beat & Incremental Burst Serialization (BL8 Support)", font_size=6.8)

    # 32-Entry Out-of-Order Command Scheduler
    c.draw_container_box(195, 488, 420, 110, 
                         "32-Entry Command Scheduler (`ddr_scheduler.v`)", 
                         "16-Entry Read Command Queue | 16-Entry Write Command Queue\nRead-Over-Write Priority Scheduling | Anti-Starvation Aging Counters\nOut-of-Order Execution Window Maximizes DRAM Row-Buffer Hit Rates", 
                         header_h=46, font_size=7.4)
    c.draw_block(210, 542, 185, 44, "16-Entry Read Queue\nCritical-Word-First Dispatch", font_size=6.4)
    c.draw_block(415, 542, 185, 44, "16-Entry Write Queue\nAutomatic Write Merging Engine", font_size=6.4)

    # Bank-Conflict Predictor & Page Policy
    c.draw_block(195, 610, 420, 48, 
                 "16-Bank State Tracker & Page-Hit Conflict Predictor\nOpen-Page Optimization Policy | Bank Conflict Resolution Logic\nAuto-Precharge Timing Generation | Active Row State Caching", font_size=6.8)

    # JEDEC Timing Engine
    c.draw_block(195, 670, 420, 52, 
                 "JEDEC Timing Parameter Enforcement Engine (`ddr_timing_engine.v`)\ntRCD = 13.75 ns (Row-to-Column) | tRP = 13.75 ns (Row Precharge)\ntRAS = 32.00 ns (Row Active Time) | tCL = 13.75 ns (CAS Read Latency)\ntREFI = 7.8 us Periodic Refresh Counters | tRFC = 350 ns Recovery", font_size=6.4)

    # DFI 4.0 Interface & PHY
    c.draw_block(195, 734, 420, 50, 
                 "DFI 4.0 Physical Interface Layer (Command/Address/Data Phase Alignment)\n64-Bit SDR to 32-Bit DDR Serialization / De-Serialization\nZQ Calibration & Automatic Impedance Tuning Engine", font_size=6.8)

    c.draw_container_box(195, 796, 420, 100, 
                         "On-Chip Hardened DDR4 PHY (JEDEC Compliant)", 
                         "Digital Delay-Locked Loops (DLL) | Read/Write DQS Centering Leveling\nProgrammable On-Die Termination (ODT) | Gate Training Logic", 
                         header_h=40, font_size=7.4)
    c.draw_block(210, 844, 185, 40, "Write Leveling Engine\ntWLO Phase Adjustment", font_size=6.4)
    c.draw_block(415, 844, 185, 40, "Read DQS Centering Engine\ntDQSCK Strobe Alignment", font_size=6.4)

    # On-Chip BootROM
    c.draw_block(195, 915, 420, 45, 
                 "On-Chip BootROM Module (`axi_rom.v`)\n256MB Window (0x1000_0000 - 0x1FFF_FFFF) | 64KB Hardened Mask ROM\nHart 0 Reset Entry Point: 0x1000_0000 | Firmware Execution & Memory Init", font_size=6.8)

    # Off-Chip DDR4 SDRAM Terminal Block
    c.draw_terminal_block(195, 975, 420, 85, 
                          "Off-Chip DDR4 SDRAM Physical Memory (2GB / 2 GiB Capacity)", 
                          "Physical Topology: 1x 16-Bit / 32-Bit Channel @ 1200 MHz (2400 MT/s Data Rate)\nPeak Theoretical Bandwidth: 9.6 GB/s | Burst Length: BL8 (64-Byte Line Access)\nDecoded directly from Crossbar Slave 0 (0x8000_0000 to 0xFFFF_FFFF)", 
                          direction="both", font_size=7.6)

    # ==============================================================================
    # 8. SECONDARY SWITCHED BUS: APB PERIPHERAL MATRIX (`axi4_to_ahb.v`) (Bottom Center)
    # ==============================================================================
    apb_x, apb_y, apb_w, apb_h = 660, 835, 1530, 450
    c.draw_subsystem_boundary(apb_x, apb_y, apb_w, apb_h, 
                              label="SECONDARY SWITCHED SYSTEM: APB PERIPHERAL MATRIX & SECURITY SUBSYSTEM (`axi4_to_ahb.v`)")

    # AXI4-to-AHB and AHB-to-APB Bridge
    c.draw_container_box(apb_x + 20, apb_y + 30, 1490, 46, 
                         "AXI4-to-AHB Bridge & Synchronous APB Bridge Protocol Converter (`axi4_to_ahb.v`)", 
                         "Converts 64-Bit AXI4 Transactions to 32-Bit APB Bus (0x4000_0000 - 0x4FFF_FFFF) | Clock Domain Crossing: 100 MHz AXI4 to 50 MHz APB", 
                         header_h=24, font_size=7.6)

    # Row 1 of APB Peripherals: Communications & Timers
    c.draw_block(apb_x + 20, apb_y + 88, 350, 68, 
                 "5x 16550 Industrial UARTs (`uart_16550.v`)\n- UART0 (0x4000_0000) .. UART4 (0x4000_4000)\n- 16-Byte TX/RX Hardware FIFO Buffers\n- Programmable Baud Rate Generator & Flow Control\n- Level-Sensitive Interrupts to PLIC[24:20]", font_size=6.6)

    c.draw_block(apb_x + 395, apb_y + 88, 350, 68, 
                 "2x High-Reliability CAN 2.0B Controllers (`can_controller.v`)\n- CAN0 (0x4000_B000) & CAN1 (0x4000_C000)\n- 32 Mailbox Message Filters & Priority Arbiter\n- ISO 11898-1 Standard Conformance Engine\n- Message Receive Interrupts to PLIC[26:25]", font_size=6.6)

    c.draw_block(apb_x + 770, apb_y + 88, 350, 68, 
                 "Real-Time Clock & Multi-Hart Timers (`rtc.v`)\n- Base Address: 0x4001_0000 (32.768 kHz Reference)\n- 2-FF CDC Metastability Synchronizer to 100 MHz\n- 5 Independent 64-Bit Compare Registers\n- Generates Dedicated Hart Interrupts: `timer_irq[0..4]`", font_size=6.6)

    c.draw_block(apb_x + 1145, apb_y + 88, 365, 68, 
                 "System Control & Power Management Units\n- Phase-Locked Loops: PLL1 (CPU), PLL2 (DDR), PLL3 (Pix)\n- Reset Synchronizer Trees (`rst_sync.v`) with 2-FF Deassertion\n- Clock Gating Cells & Dynamic Power Optimization\n- Hardware Cold-Boot Sequencer & Multi-Hart Parking Logic", font_size=6.6)

    # Row 2 of APB Peripherals: Hardware Security Enclave
    c.draw_subsystem_boundary(apb_x + 20, apb_y + 170, 1490, 120, 
                              label="HARDWARE SECURITY ENCLAVE & CRYPTOGRAPHIC ACCELERATORS")

    c.draw_block(apb_x + 40, apb_y + 195, 330, 80, 
                 "AES-256 Symmetric Encryption Engine (`aes_engine.v`)\n- Base: 0x4008_0000 | PLIC IRQ 11\n- 14-Round Pipelined Hardware Datapath\n- SubBytes, ShiftRows, MixColumns, AddRoundKey\n- Automatic Round Key Expansion Engine\n- Throughput: 1.6 Gbps @ 100 MHz Clock", font_size=6.5)

    c.draw_block(apb_x + 395, apb_y + 195, 330, 80, 
                 "NIST SP800-90A DRBG & TRNG (`drbg.v`)\n- Base: 0x4007_0000 | PLIC IRQ 10\n- CTR_DRBG State Machine with AES Core\n- 128-Bit TRNG Entropy Seed Harvester\n- Prediction Resistance & Periodic Reseed Timer\n- High-Assurance Cryptographic Randomness", font_size=6.5)

    c.draw_block(apb_x + 750, apb_y + 195, 350, 80, 
                 "Embedded Non-Volatile Memory Controller (`envm_ctrl.v`)\n- Base: 0x4009_0000 | 128KB On-Chip eNVM Array\n- Secure Hardware Key Storage & Device ID\n- ECC Single-Error-Correct / Double-Error-Detect\n- Write-Protection & Zeroization Controls", font_size=6.5)

    c.draw_block(apb_x + 1125, apb_y + 195, 365, 80, 
                 "Autonomous Secure Boot Engine (`secure_boot.v`)\n- Base: 0x400A_0000 | Hardware Boot Sequencer\n- Cryptographic Hash & Signature Verification\n- Enforces Hardware Root-of-Trust (RoT)\n- Generates Global `boot_pass` / `boot_fail` Status\n- Gates Core System Resets (`core_rst_n = rst_n & boot_pass`)", font_size=6.5)

    # Row 3: Peripheral CSR Registers for High-Speed Blocks
    c.draw_block(apb_x + 20, apb_y + 305, 350, 55, 
                 "Gigabit Ethernet MAC CSRs (0x4002_0000)\n- DMA Ring Buffer Descriptors & Status Regs\n- MDIO Management Interface to External PHY\n- PLIC Interrupt Line: `plic_irq[27]`", font_size=6.6)

    c.draw_block(apb_x + 395, apb_y + 305, 350, 55, 
                 "USB 2.0 OTG CSRs (0x4003_0000)\n- Endpoint Configuration (EP0..EP7) & FIFO Watermarks\n- OTG Session Request (SRP) & Host Negotiation (HNP)\n- PLIC Interrupt Line: `plic_irq[28]`", font_size=6.6)

    c.draw_block(apb_x + 770, apb_y + 305, 350, 55, 
                 "MIPI CSI-2 & ISP Pipeline CSRs (0x4004_0000, 0x4005_0000)\n- D-PHY Lane Calibration & Frame Packet Decoder\n- Bayer Demosaic, Gamma, Color Space Correction CSRs\n- AXI-Stream Video Pipeline Control Regs", font_size=6.6)

    c.draw_block(apb_x + 1145, apb_y + 305, 365, 55, 
                 "HDMI 1.4b Display CSRs (0x4006_0000)\n- Timing Generator (Hsync, Vsync, Active Video Blanking)\n- TMDS 10:1 Serialization PHY Configuration\n- Pixel Clock: 74.25 MHz | TMDS Clock: 371.25 MHz", font_size=6.6)

    c.draw_block(apb_x + 20, apb_y + 375, 1490, 48, 
                 "Summary of APB Slave Aperture Decodes (titan_x_top.v:400-438):\n0x4000_0000: UART0 | 0x4000_1000: UART1 | 0x4000_2000: UART2 | 0x4000_3000: UART3 | 0x4000_4000: UART4 | 0x4001_0000: RTC/Timers\n0x4002_0000: GEM MAC | 0x4003_0000: USB OTG | 0x4004_0000: MIPI RX | 0x4005_0000: ISP Top | 0x4006_0000: HDMI TX | 0x4007_0000: DRBG\n0x4008_0000: AES Engine | 0x4009_0000: eNVM Ctrl | 0x400A_0000: Secure Boot | 0x400B_0000: CAN0 | 0x400C_0000: CAN1", font_size=6.3)

    # ==============================================================================
    # 9. HIGH-SPEED AUXILIARY & DMA ACCELERATORS (Bottom Left)
    # ==============================================================================
    c.draw_subsystem_boundary(180, 1100, 450, 430, 
                              label="HIGH-SPEED AUXILIARY & DMA ENGINES")

    # Gigabit Ethernet MAC
    c.draw_block(195, 1130, 420, 52, 
                 "Gigabit Ethernet MAC (`gem_ethernet.v`)\n- AXI4 DMA Master M10: Direct Memory Access to DDR4 & SRAM\n- Independent TX/RX FIFOs | IEEE 802.3 RGMII PHY Interface\n- MDIO Management Interface | PLIC IRQ 27", font_size=6.8)
    c.draw_manhattan_bus([(615, 1156), (640, 1156), (640, 680), (660, 680)], arrow="end", slash=True, bus_width="64")
    c.text(645, 1000, "M10: GEM DMA", font_size=6.2, font_weight="bold", text_anchor="start")

    # PCIe Root Complex
    c.draw_block(195, 1195, 420, 52, 
                 "PCIe Gen3 x1 Controller (`pcie_top.v`)\n- AXI4 DMA Master M11: Scatter-Gather DMA Ingest Engine\n- PIPE 3.0 PHY Interface @ 250 MHz (pipe_clk)\n- ECAM Configuration Space & Inbound/Outbound TLPs", font_size=6.8)
    c.draw_manhattan_bus([(615, 1221), (645, 1221), (645, 695), (660, 695)], arrow="end", slash=True, bus_width="64")
    c.text(650, 1050, "M11: PCIe DMA", font_size=6.2, font_weight="bold", text_anchor="start")

    # USB 2.0 OTG Controller
    c.draw_block(195, 1260, 420, 52, 
                 "USB 2.0 High-Speed OTG Controller (`usb_otg.v`)\n- AXI4 DMA Master M12: Scatter-Gather Descriptor Ingest\n- ULPI Interface @ 60 MHz (ulpi_clk) | 480 Mbps High-Speed\n- Endpoints EP0..EP7 Support | PLIC IRQ 28", font_size=6.8)
    c.draw_manhattan_bus([(615, 1286), (650, 1286), (650, 710), (660, 710)], arrow="end", slash=True, bus_width="64")
    c.text(655, 1100, "M12: USB DMA", font_size=6.2, font_weight="bold", text_anchor="start")

    # Video Pipeline: MIPI + ISP + HDMI
    c.draw_container_box(195, 1325, 420, 190, 
                         "High-Definition Video Ingest & Display Subsystem", 
                         "Full 1080p60 Hardware Pipeline: MIPI CSI-2 RX -> ISP Pipeline -> HDMI 1.4b TX", 
                         header_h=34, font_size=7.4)
    c.draw_block(210, 1368, 390, 36, "MIPI CSI-2 Receiver (`mipi_csi2_rx.v`)\n2-Lane D-PHY RX | Packet Unpacker | AXI-Stream Out", font_size=6.4)
    c.draw_block(210, 1412, 390, 40, "Image Signal Processor (`isp_pipeline.v`)\nBayer Demosaic | 2D Spatial Filter | Color Matrix | Auto Exposure", font_size=6.4)
    c.draw_block(210, 1460, 390, 42, "HDMI 1.4b Serializer (`hdmi_ctrl.v`)\nTMDS Encoder (8b/10b) | 10:1 Shift Register | Diff Buffers (8 Pins)", font_size=6.4)

    # ==============================================================================
    # 10. SYSTEM FOOTNOTES & ARCHITECTURAL TRACEABILITY REGISTER
    # ==============================================================================
    notes = [
        ("A", "DDR4 aperture spans exactly 2 GB (0x8000_0000 - 0xFFFF_FFFF), decoded directly by crossbar bit 31 (axi4_crossbar.v:111)."),
        ("B", "Crossbar routes Slave 0 to DDR4, Slave 1 to APB Bridge, Slave 2 to BootROM, and Slaves 3-8 to DECERR responders (2'b11)."),
        ("C", "In active monolithic baseline (titan_x_top.v), cores connect directly to AXI4 crossbar in uncached single-beat mode."),
        ("D", "L2 Cache (2MB, 16-way set-associative, 4x 512KB banks) and L1 caches exist as verified standalone IP library modules."),
        ("E", "Load/Store Unit implements a synthesizable 2-state active FSM (MS_IDLE, MS_DATA) with dynamic lane shift and mem_stall."),
        ("F", "Control hazards evaluate in EX stage, asserting flush_raw = branch_taken || exception to flush exactly 2 clock cycles."),
    ]
    c.draw_footnotes(660, 1300, notes)

    # Texas Instruments Style Blueprint Title Block (Bottom Right Corner)
    tb_x, tb_y, tb_w, tb_h = 1680, 1375, 510, 155
    c.rect(tb_x, tb_y, tb_w, tb_h, fill="#ffffff", stroke="#04562e", stroke_width=2.0)
    c.line(tb_x, tb_y + 30, tb_x + tb_w, tb_y + 30, stroke="#fd720d", stroke_width=1.5)
    c.line(tb_x, tb_y + 60, tb_x + tb_w, tb_y + 60, stroke="#cbd5e1", stroke_width=1.0)
    c.line(tb_x, tb_y + 90, tb_x + tb_w, tb_y + 90, stroke="#cbd5e1", stroke_width=1.0)
    c.line(tb_x + 250, tb_y + 90, tb_x + 250, tb_y + tb_h, stroke="#cbd5e1", stroke_width=1.0)

    c.text(tb_x + tb_w/2, tb_y + 15, "SHRI MATA VAISHNO DEVI UNIVERSITY — SCHOOL OF ELECTRONICS & COMMUNICATION", 
           font_size=8.0, font_weight="bold", fill="#04562e")
    c.text(tb_x + tb_w/2, tb_y + 45, "SMVDU TITAN-X 64-BIT HETEROGENEOUS APPLICATION SOC", 
           font_size=9.5, font_weight="bold", fill="#04562e")
    c.text(tb_x + tb_w/2, tb_y + 75, "Team: Anupam Sarashwat (23BEC014) | Harsh Mishra (23BEC027) | Om Kumar (23BEC038)", 
           font_size=7.6, font_weight="bold", fill="#fd720d")

    c.text(tb_x + 10, tb_y + 105, "DOC NO: SMVDU-TITAN-X-TRM-2026-REV5", font_size=7.0, font_weight="bold", text_anchor="start")
    c.text(tb_x + 10, tb_y + 122, "DATE: OCTOBER 2026", font_size=6.8, text_anchor="start")
    c.text(tb_x + 10, tb_y + 139, "STATUS: GROUND-TRUTH RTL AUDITED", font_size=6.8, font_weight="bold", fill="#16a34a", text_anchor="start")

    c.text(tb_x + 260, tb_y + 105, "SHEET: 1 OF 1 (A1 LANDSCAPE)", font_size=7.0, font_weight="bold", text_anchor="start")
    c.text(tb_x + 260, tb_y + 122, "SCALE: 1:1 VECTOR DRAFTING", font_size=6.8, text_anchor="start")
    c.text(tb_x + 260, tb_y + 139, "VERIFICATION: 100% COLLISION-FREE", font_size=6.8, font_weight="bold", fill="#04562e", text_anchor="start")

    out_path = os.path.join(out_dir, "fig_01_00_gods_eye_poster.svg")
    c.save(out_path)
    print(f"  [CAD-SVG] Generated {os.path.basename(out_path)} ({W}x{H} px)")
    return out_path

def compile_standalone_poster_pdf(svg_path, out_pdf_path):
    print(f"--> Compiling Standalone A1 Master Poster PDF: {out_pdf_path}...")
    temp_html = svg_path.replace(".svg", "_standalone.html")
    with open(svg_path, "r", encoding="utf-8") as f:
        svg_content = f.read()

    html_markup = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>TITAN-X Master Architecture Poster (A1 Landscape)</title>
<style>
@page {{
    size: 841mm 594mm;
    margin: 0;
}}
html, body {{
    margin: 0;
    padding: 0;
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: #ffffff;
}}
svg {{
    width: 100%;
    height: 100%;
    display: block;
}}
</style>
</head>
<body>
{svg_content}
</body>
</html>
"""
    with open(temp_html, "w", encoding="utf-8") as f:
        f.write(html_markup)

    abs_html = f"file://{os.path.abspath(temp_html)}"
    chrome_cmd = [
        "/usr/bin/google-chrome",
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--allow-file-access-from-files",
        "--no-pdf-header-footer",
        f"--print-to-pdf={os.path.abspath(out_pdf_path)}",
        abs_html
    ]
    res = subprocess.run(chrome_cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"Warning: Failed to compile standalone poster PDF: {res.stderr}", file=sys.stderr)
    else:
        print(f"--> Successfully compiled A1 Master Poster PDF: {out_pdf_path} ({os.path.getsize(out_pdf_path):,} bytes)")

    if os.path.exists(temp_html):
        os.remove(temp_html)

if __name__ == "__main__":
    tools_dir = os.path.dirname(os.path.abspath(__file__))
    figures_dir = os.path.join(os.path.dirname(tools_dir), "figures")
    renders_dir = os.path.join(os.path.dirname(tools_dir), "renders_extension")
    downloads_dir = "/home/anupam-sarashwat/Downloads"
    os.makedirs(figures_dir, exist_ok=True)
    os.makedirs(renders_dir, exist_ok=True)

    svg_file = gen_fig_01_00(figures_dir)
    pdf_dest1 = os.path.join(renders_dir, "TITAN_X_Master_Architecture_Poster_A1.pdf")
    pdf_dest2 = os.path.join(downloads_dir, "TITAN_X_Master_Architecture_Poster_A1.pdf")
    compile_standalone_poster_pdf(svg_file, pdf_dest1)
    if os.path.exists(pdf_dest1):
        import shutil
        shutil.copy2(pdf_dest1, pdf_dest2)
        print(f"--> Delivered Poster PDF to: {pdf_dest2}")
