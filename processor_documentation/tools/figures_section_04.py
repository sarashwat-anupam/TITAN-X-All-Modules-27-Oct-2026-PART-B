#!/usr/bin/env python3
"""
CAD Vector Diagrams for Section 04: Interrupts & Boot Architecture (Refined Layout)
- Figure 4-1: PLIC Architecture (186 Sources, 10 Execution Contexts)
- Figure 4-2: 32.768 kHz RTC Clock Domain Crossing & Prescaler
- Figure 4-3: Cold Boot Sequence & Reset Synchronization Tree
"""

import os
from cad_engine import CadCanvas

def gen_fig_04_01(out_dir):
    c = CadCanvas(860, 520, title="Figure 7-2: Platform-Level Interrupt Controller (PLIC) Architecture [Standalone Modular IP]")

    c.text(25, 22, "SMVDU TITAN-X Interrupt Subsystem", font_size=10, font_weight="bold", text_anchor="start")
    c.text(835, 22, "PLIC Architecture (`backend/plic/plic.v`) [Standalone IP]", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 835, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 7-2. 186-Source Interrupt Gateway, Priority Arbitration Tree, and 10-Context Target Routing", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # Boundary with ample header clearance
    c.draw_subsystem_boundary(25, 55, 810, 405, label="Platform-Level Interrupt Controller Architecture (`plic.v`) [Standalone Modular IP]")

    # Left: 186 External Sources
    c.draw_block(35, 95, 125, 350, "186 Peripheral\nInterrupt Sources\n\n- Ethernet MAC (IRQ 1..4)\n- PCIe Root Complex (5..8)\n- USB 2.0 OTG (9..12)\n- 5x 16550 UARTs (13..17)\n- 2x CAN 2.0B (18..19)\n- Video ISP / HDMI (20..24)\n- Security Enclave (25..28)\n- GPIO [31:0] (29..60)\n- Timers & RTC (61..65)\n- Interconnect DECERR (66..70)\n- Custom Accelerators (71..186)", font_size=7.0)

    # Gateways (Shifted to x=215 for 55px uncongested wiring gap)
    c.draw_block(215, 95, 110, 350, "Interrupt Gateways\n(186 Instances)\n\n- Level-Sensitive Detection\n- Edge-Triggered Latch\n- Glitch Filtering\n- Pending Bit Assert\n- Clear on Context Claim\n\nPending Register Array:\nPENDING[5:0] (186 bits)", font_size=7.0)
    c.draw_manhattan_bus([(160, 270), (215, 270)], arrow="end", slash=True, bus_width="186", label="RAW_IRQ")

    # Priority Registers (Shifted to x=380 for 55px uncongested wiring gap)
    c.draw_block(380, 95, 110, 165, "Priority Registers\n(186 x 3-bit)\n\nPriority Levels: 0..7\n0: Never Interrupt\n1: Lowest Priority\n7: Highest Priority", font_size=7.0)
    c.draw_manhattan_bus([(325, 175), (380, 175)], arrow="end")
    c.text(352, 165, "PRIORITY", font_size=6.2, font_weight="bold")

    # Enable Matrix
    c.draw_block(380, 280, 110, 165, "Interrupt Enable\nRegisters (IE)\n\n10 Contexts x 186 bits\nContext 0: Hart0-M\nContext 1: Hart0-S\n...\nContext 8: Hart4-M\nContext 9: Hart4-S", font_size=7.0)
    c.draw_manhattan_bus([(325, 360), (380, 360)], arrow="end")
    c.text(352, 350, "ENABLES", font_size=6.2, font_weight="bold")

    # Priority Arbitration & Threshold Engine (Central: x=535, w=145)
    c.draw_block(535, 95, 145, 350, "Priority Arbitration &\nThreshold Engine\n\n10 Independent Trees:\n- Mask Disabled Sources\n- Max-Priority Tree (Binary)\n- Compare vs Priority Threshold\n  (THRESHOLD[9:0] [2:0])\n- Generate Target Interrupt Line\n\nClaim/Complete FSM:\n- Return Max-Priority ID\n- Atomic Clear Pending Bit\n- Gateway Handshake Complete", font_size=7.0)

    c.draw_manhattan_bus([(490, 175), (535, 175)], arrow="end")
    c.draw_manhattan_bus([(490, 360), (535, 360)], arrow="end")

    # 10 Target Context Lines Output to Core Cluster (Shifted to x=735 for 55px uncongested wiring gap)
    c.draw_terminal_block(735, 95, 115, 350, "10 Target Contexts\n(irq_targets[9:0])", 
                          subtitle="Context 0: Hart 0 MEIP\nContext 1: Hart 0 SEIP\nContext 2: Hart 1 MEIP\nContext 3: Hart 1 SEIP\nContext 4: Hart 2 MEIP\nContext 5: Hart 2 SEIP\nContext 6: Hart 3 MEIP\nContext 7: Hart 3 SEIP\nContext 8: Hart 4 MEIP\nContext 9: Hart 4 SEIP", direction="out", font_size=7.0)

    c.draw_manhattan_bus([(680, 270), (735, 270)], arrow="end", slash=True, bus_width="10", label="EIP_LINES")

    # Footnotes
    notes = [
        ("A", "Interrupt ID 0 is reserved as non-existent / no-interrupt to indicate idle status during claim reads."),
        ("B", "Claim and completion registers are mapped into the memory-mapped APB configuration space at 0x0C00_0000."),
        ("C", "In monolithic top-level integration, timer IRQs route directly from RTC to cores; PLIC is verified as standalone IP.")
    ]
    c.draw_footnotes(35, 475, notes)

    out_path = os.path.join(out_dir, "fig_04_01_plic_architecture.svg")
    c.save(out_path)
    return out_path

def gen_fig_04_02(out_dir):
    c = CadCanvas(840, 490, title="Figure 7-3: 32.768 kHz RTC Clock Domain Crossing & Prescaler")

    c.text(25, 22, "SMVDU TITAN-X Real-Time Clock Subsystem", font_size=10, font_weight="bold", text_anchor="start")
    c.text(815, 22, "RTC CDC & Prescaler (`peripherals/rtc/rtc.v`)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 815, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 7-3. 32.768 kHz Asynchronous Oscillator, Dual-FF CDC Synchronizer, and 64-bit `mtime` Comparator", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # Boundary with ample header clearance
    c.draw_subsystem_boundary(25, 55, 790, 375, label="Real-Time Clock & Timer Subsystem Architecture (`rtc.v`)")

    # 32.768 kHz Oscillator Domain (Left dashed box)
    c.draw_subsystem_boundary(40, 90, 215, 325, label="32.768 kHz Oscillator Domain")
    c.draw_terminal_block(55, 125, 185, 45, "External 32.768 kHz Crystal", subtitle="Oscillator Input (`clk_rtc`)", direction="in", font_size=7.5)
    c.draw_block(55, 195, 185, 60, "15-Bit Binary Prescaler\nDivide-by-32768 Counter\nGenerates 1 Hz Periodic Tick", font_size=7.5)
    c.draw_manhattan_bus([(147, 170), (147, 195)], arrow="end")

    c.draw_block(55, 280, 185, 60, "Pulse Toggle Generator\nConverts 1-Cycle Pulse to\nToggle Signal for CDC", font_size=7.5)
    c.draw_manhattan_bus([(147, 255), (147, 280)], arrow="end")

    # CDC Boundary (Center dashed column)
    c.draw_subsystem_boundary(285, 90, 165, 325, label="CDC Boundary (2-FF)")
    c.draw_block(300, 195, 135, 80, "Dual-Flip-Flop\nSynchronizer (`2-FF`)\n\nMetastability Filter\nClock: `sys_clk_100m`\nMTBF > 10,000 Years", font_size=7.5)
    c.draw_manhattan_bus([(240, 310), (265, 310), (265, 235), (300, 235)], arrow="end")
    c.text(252, 298, "TOGGLE", font_size=6.2, font_weight="bold")

    # 100 MHz CPU System Clock Domain (Right dashed box)
    c.draw_subsystem_boundary(475, 90, 325, 325, label="100 MHz Core System Clock Domain")
    c.draw_block(490, 120, 295, 45, "Edge Detector Core\nRecovers Single-Cycle 100 MHz Tick", font_size=7.5)
    c.draw_manhattan_bus([(435, 235), (465, 235), (465, 142), (490, 142)], arrow="end")

    c.draw_block(490, 180, 295, 55, "64-Bit RISC-V `mtime` Counter\nMonotonically Increasing Real-Time Clock\nReadable via APB at 0x4002_0000", font_size=7.5)
    c.draw_manhattan_bus([(637, 165), (637, 180)], arrow="end")
    c.text(648, 173, "TICK_INC", font_size=6.2, font_weight="bold", fill="#334155", text_anchor="start")

    c.draw_block(490, 250, 295, 65, "64-Bit `mtimecmp[4:0]` Comparators\nDedicated Comparator per Hart (0..4)\nAsserts Core Timer Interrupt when:\n`mtime >= mtimecmp[hart_id]`", font_size=7.5)
    c.draw_manhattan_bus([(637, 235), (637, 250)], arrow="end", slash=True, bus_width="64")

    # Output Timer IRQs Terminal Station (Dedicated output station)
    c.draw_terminal_block(490, 335, 295, 40, "Timer IRQ Output Station", subtitle="timer_irq[4:0] to Harts 0..4 Core Complex", direction="out", font_size=7.2)
    c.draw_manhattan_bus([(637, 315), (637, 335)], arrow="end", slash=True, bus_width="5")

    # Footnotes
    notes = [
        ("A", "Dual-FF synchronizer ensures complete metastability hardening across the asynchronous 32.768 kHz and 100 MHz domains."),
        ("B", "Writing to `mtimecmp` automatically deasserts `timer_irq` until the next threshold match occurs.")
    ]
    c.draw_footnotes(35, 445, notes)

    out_path = os.path.join(out_dir, "fig_04_02_rtc_cdc.svg")
    c.save(out_path)
    return out_path

def gen_fig_04_03(out_dir):
    c = CadCanvas(840, 510, title="Figure 7-1: Cold Boot Sequence & Hardware Reset Synchronization Tree")

    c.text(25, 22, "SMVDU TITAN-X System Boot Architecture", font_size=10, font_weight="bold", text_anchor="start")
    c.text(815, 22, "Reset & Boot Sequencing (`top/titan_x_top.v`)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 815, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 7-1. Power-On Reset Deassertion Synchronization, Reset Tree Distribution, and Multi-Hart Boot Flow", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # Boundary with ample header clearance
    c.draw_subsystem_boundary(25, 55, 790, 395, label="Cold Boot Sequencing & Hardware Reset Tree (`rst_sync.v`)")

    # Power-On Reset Input Pad
    c.draw_terminal_block(35, 95, 120, 50, "External Pad", subtitle="`por_rst_n` (Asynch)", direction="in", font_size=7.5)

    # Schmitt Trigger & Glitch Filter
    c.draw_block(185, 95, 125, 50, "Schmitt Trigger &\nDe-Glitch Filter\n100ns Pulse Rejection", font_size=7.5)
    c.draw_manhattan_bus([(155, 120), (185, 120)], arrow="end")

    # 2-FF Synchronizer
    c.draw_block(335, 85, 135, 70, "Glitch-Free 2-FF\nReset Synchronizer\n- Asynch Assert\n- Synch Deassert\nClock: `sys_clk_100m`", font_size=7.5)
    c.draw_manhattan_bus([(310, 120), (335, 120)], arrow="end")

    # Balanced Reset Distribution Tree
    c.draw_block(530, 85, 265, 70, "Balanced Reset Distribution Tree\n\n- `rst_core_n`: Harts 0..4 Execution Complex\n- `rst_bus_n`: AXI4 Interconnect & APB Bridge\n- `rst_mem_n`: DDR4 Memory Controller & L2\n- `rst_peri_n`: Industrial Peripheral Domains", font_size=7.0)
    c.draw_manhattan_bus([(470, 120), (530, 120)], arrow="end")
    c.text(500, 110, "SYNC_RST_N", font_size=6.2, font_weight="bold")

    # Boot Sequence Steps (Horizontal timeline boxes below)
    boot_steps = [
        ("Step 1: POR Assert", "All registers held in reset\nClocks settle and PLL locks\nBoot config pins sampled", 35, 135),
        ("Step 2: Reset Release", "Sync deassertion on cycle 0\nHart 0 vector set to 0x1000_0000\nHarts 1..4 PC held in WFI", 190, 135),
        ("Step 3: BootROM Exec", "Hart 0 reads 0x1000_0000 BootROM\nConfigures DDR4 PHY & timing\nInitializes Page Tables in RAM", 345, 135),
        ("Step 4: Image Relocation", "Copies OS kernel from QSPI to\nMain DDR4 SDRAM (0x8000_0000)\nVerifies SHA-256 signature", 500, 135),
        ("Step 5: Multi-Hart Boot", "Hart 0 triggers software IPI\nHarts 1..4 wake from WFI\nEnter SMP Linux Kernel", 655, 135),
    ]

    for title, desc, x_pos, w_sz in boot_steps:
        c.draw_block(x_pos, 225, w_sz, 90, title, subtitle=desc, font_size=7.0)

    # Progression arrows between steps
    for idx in range(4):
        x1 = boot_steps[idx][2] + boot_steps[idx][3]
        x2 = boot_steps[idx+1][2]
        c.draw_manhattan_bus([(x1, 270), (x2, 270)], arrow="end")

    # Reset drops to steps
    c.draw_manhattan_bus([(655, 155), (655, 195), (100, 195), (100, 225)], arrow="end")

    # Summary bar at bottom
    c.draw_block(35, 345, 760, 45, "Fault-Tolerant DECERR Exception Traps:\nUnmapped AXI4 address accesses immediately trigger synchronous Bus Fault Traps (MCAUSE = 0x5 / 0x7)\nSystem vector redirects to Safe Hardware Recovery Routine in BootROM", font_size=7.5)

    # Footnotes
    notes = [
        ("A", "Reset tree uses high-drive CTS (Clock Tree Synthesis) buffers ensuring clock-to-reset skew < 150 ps across all harts."),
        ("B", "Harts 1..4 remain in ultra-low-power clock-gated WFI state consuming < 5 mW until Hart 0 firmware issues wake IPI.")
    ]
    c.draw_footnotes(35, 460, notes)

    out_path = os.path.join(out_dir, "fig_04_03_cold_boot_reset.svg")
    c.save(out_path)
    return out_path

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures")
    os.makedirs(out, exist_ok=True)
    gen_fig_04_01(out)
    gen_fig_04_02(out)
    gen_fig_04_03(out)
