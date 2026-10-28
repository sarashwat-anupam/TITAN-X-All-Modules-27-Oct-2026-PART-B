#!/usr/bin/env python3
"""
CAD Vector Diagrams for Section 04: Interrupts & Boot Architecture
- Figure 4-1: PLIC Architecture (186 Sources, 10 Execution Contexts)
- Figure 4-2: 32.768 kHz RTC Clock Domain Crossing & Prescaler
- Figure 4-3: Cold Boot Sequence & Reset Synchronization Tree
"""

import os
from cad_engine import CadCanvas

def gen_fig_04_01(out_dir):
    c = CadCanvas(840, 520, title="Figure 4-1: Platform-Level Interrupt Controller (PLIC) Architecture")

    c.text(25, 22, "SMVDU TITAN-X Interrupt Subsystem", font_size=10, font_weight="bold", text_anchor="start")
    c.text(815, 22, "PLIC Architecture (`backend/plic/plic.v`)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 815, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 4-1. 186-Source Interrupt Gateway, Priority Arbitration Tree, and 10-Context Target Routing", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # Boundary
    c.draw_subsystem_boundary(30, 55, 780, 400, label="Platform-Level Interrupt Controller Architecture (`plic.v`)")

    # Left: 186 External Sources
    c.draw_block(45, 80, 130, 350, "186 Peripheral\nInterrupt Sources\n\n- Ethernet MAC (IRQ 1..4)\n- PCIe Root Complex (5..8)\n- USB 2.0 OTG (9..12)\n- 5x 16550 UARTs (13..17)\n- 2x CAN 2.0B (18..19)\n- Video ISP / HDMI (20..24)\n- Security Enclave (25..28)\n- GPIO [31:0] (29..60)\n- Timers & RTC (61..65)\n- Interconnect DECERR (66..70)\n- Custom Accelerators (71..186)", font_size=7.0)

    # Gateways
    c.draw_block(210, 80, 110, 350, "Interrupt Gateways\n(186 Instances)\n\n- Level-Sensitive Detection\n- Edge-Triggered Latch\n- Glitch Filtering\n- Pending Bit Assert\n- Clear on Context Claim\n\nPending Register Array:\nPENDING[5:0] (186 bits)", font_size=7.0)
    c.draw_manhattan_bus([(175, 255), (210, 255)], arrow="end", slash=True, bus_width="186", label="RAW_IRQ[186:1]")

    # Priority Registers
    c.draw_block(355, 80, 115, 170, "Priority Registers\n(186 x 3-bit)\n\nPriority Levels: 0..7\n0: Never Interrupt\n1: Lowest Priority\n7: Highest Priority", font_size=7.0)
    c.draw_manhattan_bus([(320, 165), (355, 165)], arrow="end")
    c.text(337, 155, "PRIORITY", font_size=6.2, font_weight="bold")

    # Enable Matrix
    c.draw_block(355, 260, 115, 170, "Interrupt Enable\nRegisters (IE)\n\n10 Contexts x 186 bits\nContext 0: Hart0-M\nContext 1: Hart0-S\n...\nContext 8: Hart4-M\nContext 9: Hart4-S", font_size=7.0)
    c.draw_manhattan_bus([(320, 345), (355, 345)], arrow="end")
    c.text(337, 335, "ENABLES", font_size=6.2, font_weight="bold")

    # Priority Arbitration & Threshold Engine (Central)
    c.draw_block(505, 80, 145, 350, "Priority Arbitration &\nThreshold Engine\n\n10 Independent Trees:\n- Mask Disabled Sources\n- Max-Priority Tree (Binary)\n- Compare vs Priority Threshold\n  (THRESHOLD[9:0] [2:0])\n- Generate Target Interrupt Line\n\nClaim/Complete FSM:\n- Return Max-Priority ID\n- Atomic Clear Pending Bit\n- Gateway Handshake Complete", font_size=7.0)

    c.draw_manhattan_bus([(470, 165), (505, 165)], arrow="end")
    c.draw_manhattan_bus([(470, 345), (505, 345)], arrow="end")

    # 10 Target Context Lines Output to Core Cluster
    c.draw_block(685, 80, 110, 350, "10 Target Contexts\n(Harts 0..4 M/S Mode)\n\nContext 0: Hart 0 MEIP\nContext 1: Hart 0 SEIP\nContext 2: Hart 1 MEIP\nContext 3: Hart 1 SEIP\nContext 4: Hart 2 MEIP\nContext 5: Hart 2 SEIP\nContext 6: Hart 3 MEIP\nContext 7: Hart 3 SEIP\nContext 8: Hart 4 MEIP\nContext 9: Hart 4 SEIP", font_size=7.0)

    c.draw_manhattan_bus([(650, 255), (685, 255)], arrow="end", slash=True, bus_width="10", label="EIP_LINES[9:0]")

    # Footnotes
    notes = [
        ("A", "Interrupt ID 0 is reserved as non-existent / no-interrupt to indicate idle status during claim reads."),
        ("B", "Claim and completion registers are mapped into the memory-mapped APB configuration space at 0x0C00_0000.")
    ]
    c.draw_footnotes(35, 470, notes)

    out_path = os.path.join(out_dir, "fig_04_01_plic_architecture.svg")
    c.save(out_path)
    return out_path

def gen_fig_04_02(out_dir):
    c = CadCanvas(820, 480, title="Figure 4-2: 32.768 kHz RTC Clock Domain Crossing & Prescaler")

    c.text(25, 22, "SMVDU TITAN-X Real-Time Clock Subsystem", font_size=10, font_weight="bold", text_anchor="start")
    c.text(795, 22, "RTC CDC & Prescaler (`peripherals/rtc/rtc.v`)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 795, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 4-2. 32.768 kHz Asynchronous Oscillator, Dual-FF CDC Synchronizer, and 64-bit `mtime` Comparator", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # Boundary
    c.draw_subsystem_boundary(30, 55, 760, 360, label="Real-Time Clock & Timer Subsystem Architecture (`rtc.v`)")

    # 32.768 kHz Oscillator Domain (Left dashed box)
    c.draw_subsystem_boundary(45, 80, 210, 310, label="32.768 kHz Oscillator Domain")
    c.draw_block(60, 110, 180, 45, "External 32.768 kHz Crystal\nOscillator Input (`clk_rtc`)", font_size=7.5)
    c.draw_block(60, 185, 180, 60, "15-Bit Binary Prescaler\nDivide-by-32768 Counter\nGenerates 1 Hz Periodic Tick", font_size=7.5)
    c.draw_manhattan_bus([(150, 155), (150, 185)], arrow="end")

    c.draw_block(60, 275, 180, 60, "Pulse Toggle Generator\nConverts 1-Cycle Pulse to\nToggle Signal for CDC", font_size=7.5)
    c.draw_manhattan_bus([(150, 245), (150, 275)], arrow="end")

    # CDC Boundary (Center dashed column)
    c.draw_subsystem_boundary(285, 80, 160, 310, label="CDC Boundary (2-FF)")
    c.draw_block(300, 185, 130, 80, "Dual-Flip-Flop\nSynchronizer (`2-FF`)\n\nMetastability Filter\nClock: `sys_clk_100m`\nMTBF > 10,000 Years", font_size=7.5)
    c.draw_manhattan_bus([(240, 305), (270, 305), (270, 225), (300, 225)], arrow="end")
    c.text(260, 296, "TOGGLE", font_size=6.2, font_weight="bold")

    # 100 MHz CPU System Clock Domain (Right dashed box)
    c.draw_subsystem_boundary(475, 80, 300, 310, label="100 MHz Core System Clock Domain")
    c.draw_block(490, 110, 270, 45, "Edge Detector Core\nRecovers Single-Cycle 100 MHz Tick", font_size=7.5)
    c.draw_manhattan_bus([(430, 225), (460, 225), (460, 132), (490, 132)], arrow="end")

    c.draw_block(490, 175, 270, 55, "64-Bit RISC-V `mtime` Counter\nMonotonically Increasing Real-Time Clock\nReadable via APB at 0x4002_0000", font_size=7.5)
    c.draw_manhattan_bus([(625, 155), (625, 175)], arrow="end")
    c.text(625, 167, "TICK_INC", font_size=6.2, font_weight="bold", fill="#334155")

    c.draw_block(490, 250, 270, 65, "64-Bit `mtimecmp[4:0]` Comparators\nDedicated Comparator per Hart (0..4)\nAsserts Core Timer Interrupt when:\n`mtime >= mtimecmp[hart_id]`", font_size=7.5)
    c.draw_manhattan_bus([(625, 230), (625, 250)], arrow="end", slash=True, bus_width="64")

    # Output Timer IRQs to CPU Cores (Clean internal stub)
    c.line(760, 282, 782, 282, stroke="#000000", stroke_width=1.2, marker_end="arrow")
    c.text(771, 274, "timer_irq[4:0]", font_size=6.2, font_weight="bold")

    # APB Interface Block at bottom
    c.draw_block(490, 335, 270, 40, "APB Slave Configuration Interface\nBase Address: 0x4002_0000 (Read/Write Registers)", font_size=7.0)

    # Footnotes
    notes = [
        ("A", "Dual-FF synchronizer ensures complete metastability hardening across the asynchronous 32.768 kHz and 100 MHz domains."),
        ("B", "Writing to `mtimecmp` automatically deasserts `timer_irq` until the next threshold match occurs.")
    ]
    c.draw_footnotes(35, 435, notes)

    out_path = os.path.join(out_dir, "fig_04_02_rtc_cdc.svg")
    c.save(out_path)
    return out_path

def gen_fig_04_03(out_dir):
    c = CadCanvas(820, 500, title="Figure 4-3: Cold Boot Sequence & Hardware Reset Synchronization Tree")

    c.text(25, 22, "SMVDU TITAN-X System Boot Architecture", font_size=10, font_weight="bold", text_anchor="start")
    c.text(795, 22, "Reset & Boot Sequencing (`top/titan_x_top.v`)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 795, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 4-3. Power-On Reset Deassertion Synchronization, Reset Tree Distribution, and Multi-Hart Boot Flow", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # Boundary
    c.draw_subsystem_boundary(30, 55, 760, 380, label="Cold Boot Sequencing & Hardware Reset Tree (`rst_sync.v`)")

    # Power-On Reset Input Pad
    c.draw_block(45, 90, 110, 50, "External Pad\n`por_rst_n`\n(Asynchronous)", font_size=7.5)

    # Schmitt Trigger & Glitch Filter
    c.draw_block(185, 90, 120, 50, "Schmitt Trigger &\nDe-Glitch Filter\n100ns Pulse Rejection", font_size=7.5)
    c.draw_manhattan_bus([(155, 115), (185, 115)], arrow="end")

    # 2-FF Synchronizer
    c.draw_block(335, 80, 140, 70, "Glitch-Free 2-FF\nReset Synchronizer\n- Asynch Assert\n- Synch Deassert\nClock: `sys_clk_100m`", font_size=7.5)
    c.draw_manhattan_bus([(305, 115), (335, 115)], arrow="end")

    # Balanced Reset Distribution Tree
    c.draw_block(510, 80, 260, 70, "Balanced Reset Distribution Tree\n\n- `rst_core_n`: Harts 0..4 Execution Complex\n- `rst_bus_n`: AXI4 Interconnect & APB Bridge\n- `rst_mem_n`: DDR4 Memory Controller & L2\n- `rst_peri_n`: Industrial Peripheral Domains", font_size=7.0)
    c.draw_manhattan_bus([(475, 115), (510, 115)], arrow="end")
    c.text(492, 105, "SYNC_RST_N", font_size=6.2, font_weight="bold")

    # Boot Sequence Steps (Horizontal timeline boxes below)
    boot_steps = [
        ("Step 1: POR Assert", "All registers held in reset\nClocks settle and PLL locks\nBoot config pins sampled", 45, 130),
        ("Step 2: Reset Release", "Sync deassertion on cycle 0\nHart 0 vector set to 0x1000_0000\nHarts 1..4 PC held in WFI", 195, 130),
        ("Step 3: BootROM Exec", "Hart 0 reads 0x1000_0000 BootROM\nConfigures DDR4 PHY & timing\nInitializes Page Tables in RAM", 345, 130),
        ("Step 4: Image Relocation", "Copies OS kernel from QSPI to\nMain DDR4 SDRAM (0x8000_0000)\nVerifies SHA-256 signature", 495, 130),
        ("Step 5: Multi-Hart Boot", "Hart 0 triggers software IPI\nHarts 1..4 wake from WFI\nEnter SMP Linux Kernel", 645, 130),
    ]

    for title, desc, x_pos, w_sz in boot_steps:
        c.draw_block(x_pos, 220, w_sz, 90, title, subtitle=desc, font_size=7.0)

    # Progression arrows between steps
    for idx in range(4):
        x1 = boot_steps[idx][2] + boot_steps[idx][3]
        x2 = boot_steps[idx+1][2]
        c.draw_manhattan_bus([(x1, 265), (x2, 265)], arrow="end")

    # Reset drops to steps
    c.draw_manhattan_bus([(640, 150), (640, 190), (110, 190), (110, 220)], arrow="end")

    # Summary bar at bottom
    c.draw_block(45, 340, 730, 45, "Fault-Tolerant DECERR Exception Traps:\nUnmapped AXI4 address accesses immediately trigger synchronous Bus Fault Traps (MCAUSE = 0x5 / 0x7)\nSystem vector redirects to Safe Hardware Recovery Routine in BootROM", font_size=7.5)

    # Footnotes
    notes = [
        ("A", "Reset tree uses high-drive CTS (Clock Tree Synthesis) buffers ensuring clock-to-reset skew < 150 ps across all harts."),
        ("B", "Harts 1..4 remain in ultra-low-power clock-gated WFI state consuming < 5 mW until Hart 0 firmware issues wake IPI.")
    ]
    c.draw_footnotes(35, 450, notes)

    out_path = os.path.join(out_dir, "fig_04_03_cold_boot_reset.svg")
    c.save(out_path)
    return out_path

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures")
    os.makedirs(out, exist_ok=True)
    gen_fig_04_01(out)
    gen_fig_04_02(out)
    gen_fig_04_03(out)
