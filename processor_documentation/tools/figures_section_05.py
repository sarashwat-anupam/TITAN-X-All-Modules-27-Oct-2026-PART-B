#!/usr/bin/env python3
"""
CAD Vector Diagrams for Section 05: Memory Subsystem & Interconnect (Refined Layout)
- Figure 5-1: 15-Master x 9-Slave Non-Blocking AXI4 Interconnect Fabric
- Figure 5-2: DDR4 Memory Controller & 32-Entry Command Scheduler Subsystem
- Figure 5-3: 512KB 4-Way Shared L2 Cache Subsystem
"""

import os
from cad_engine import CadCanvas

def gen_fig_05_01(out_dir):
    c = CadCanvas(860, 560, title="Figure 6-1: 15-Master x 9-Slave AXI4 Crossbar Architecture")

    c.text(25, 22, "SMVDU TITAN-X Interconnect Fabric", font_size=10, font_weight="bold", text_anchor="start")
    c.text(835, 22, "15x9 Non-Blocking AXI4 Crossbar (`interconnect/axi4_crossbar.v`)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 835, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 6-1. Crossbar Matrix Architecture, 5-Channel Routing Matrix, and Slave Arbitration Topology", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # Outer Boundary with ample clearance
    c.draw_subsystem_boundary(25, 55, 810, 445, label="15-Master x 9-Slave AXI4 Interconnect Fabric (`axi4_crossbar.v`)")

    # 15 Master Initiators (Top row) with 35px clearance below title
    c.draw_subsystem_boundary(35, 80, 790, 75, label="15 AXI4 Bus Masters (Initiators) [64-bit Data, 40-bit Address]")
    
    # Ground truth master groups matching titan_x_top.v
    master_groups = [
        ("Harts 0..3 IF\n(M0..M3)", 45, 125),
        ("Harts 0..3 Data\n(M4..M7)", 180, 125),
        ("Hart 4 Monitor\n(M8 IF, M9 D)", 315, 135),
        ("DMA Initiators\n(GbE M10, PCIe M11, USB M12)", 460, 205),
        ("Tied Off Masters\n(M13, M14: 64'h0)", 675, 140),
    ]

    for title, mx, mw in master_groups:
        c.draw_block(mx, 108, mw, 38, title, font_size=6.8)

    # 5 Independent AXI4 Channels (Horizontal Channel Layer in center)
    c.draw_bus_backbone(35, 185, 790, 45, "5 Independent AXI4 Channels: AW (Write Addr) | W (Write Data) | B (Write Resp) | AR (Read Addr) | R (Read Data)", orientation="horizontal")

    # Connecting lines from Masters into Channel Layer
    c.draw_manhattan_bus([(107, 146), (107, 185)], arrow="end", slash=True, bus_width="4x64")
    c.draw_manhattan_bus([(242, 146), (242, 185)], arrow="both", slash=True, bus_width="4x64")
    c.draw_manhattan_bus([(382, 146), (382, 185)], arrow="both", slash=True, bus_width="2x64")
    c.draw_manhattan_bus([(562, 146), (562, 185)], arrow="both", slash=True, bus_width="3x64")
    c.draw_manhattan_bus([(745, 146), (745, 185)], arrow="none", label="TIED_0")

    # Crossbar Routing & Arbitration Core
    c.draw_block(35, 255, 790, 68, "Non-Blocking Full-Crossbar Switch Routing & Arbitration Engine\n"
                                   "- 9 Parallel Round-Robin Arbiters (1 Arbiter per Slave Port: Zero Starvation Guarantee)\n"
                                   "- 40-Bit Address Decoding with Base/Mask Configuration Registers\n"
                                   "- Queue-Based Transaction Outstanding Request Tracking (Up to 16 Outstanding Bursts per Master)", 
                 font_size=7.2)

    c.draw_manhattan_bus([(430, 230), (430, 255)], arrow="end")

    # 9 Slaves (Bottom Row) with 35px clearance below title
    c.draw_subsystem_boundary(35, 365, 790, 110, label="9 AXI4 Bus Slaves (Targets) [Slaves 0..8]")

    slaves = [
        ("Slave 0: DDR4 SDRAM\n0x8000_0000..0xFFFF_FFFF\n(2GB Main Memory)", 45, 180),
        ("Slave 1: APB Bridge\n0x4000_0000..0x4FFF_FFFF\n(Peripherals & Crypto)", 235, 180),
        ("Slave 2: On-Chip BootROM\n0x1000_0000..0x1FFF_FFFF\n(256MB QSPI / Boot Code)", 425, 180),
        ("Slaves 3..8: DECERR Responders\nUnmapped Memory Addresses\n(Returns 2'b11 DECERR & 0xDEAD)", 615, 200),
    ]

    for title, sx, sw in slaves:
        c.draw_block(sx, 390, sw, 65, title, font_size=6.8)

    # Connections from Routing Engine into Slaves (Slashes positioned in open 42px corridor at y=344)
    c.draw_manhattan_bus([(135, 323), (135, 390)], arrow="both", slash=True, bus_width="64", custom_slash_pos=(135, 344))
    c.draw_manhattan_bus([(325, 323), (325, 390)], arrow="both", slash=True, bus_width="32", custom_slash_pos=(325, 344))
    c.draw_manhattan_bus([(515, 323), (515, 390)], arrow="both", slash=True, bus_width="32", custom_slash_pos=(515, 344))
    c.draw_manhattan_bus([(715, 323), (715, 390)], arrow="end")
    c.text(725, 344, "DECERR Trap", font_size=6.8, font_weight="bold", text_anchor="start")

    notes = [
        ("A", "The non-blocking matrix architecture supports concurrent data transfers between disjoint master/slave pairs at up to 19.2 GB/s."),
        ("B", "Access to unmapped address space (Slaves 3..8) triggers hardware DECERR generation (2'b11) and returns 64'hDEAD_DEAD_DEAD_DEAD.")
    ]
    c.draw_footnotes(35, 510, notes)

    out_path = os.path.join(out_dir, "fig_05_01_axi4_crossbar.svg")
    c.save(out_path)
    return out_path

def gen_fig_05_02(out_dir):
    c = CadCanvas(840, 510, title="Figure 6-3: DDR4 Memory Controller & Command Scheduler Subsystem")

    c.text(25, 22, "SMVDU TITAN-X Memory Subsystem", font_size=10, font_weight="bold", text_anchor="start")
    c.text(815, 22, "DDR4 Subsystem Architecture (`memory/ddr4/ddr_ctrl_top.v`)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 815, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 6-3. 32-Entry Command Scheduler, Bank-Conflict Predictor, and DFI 4.0 Physical Interface", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # Boundary with 35px clearance below title
    c.draw_subsystem_boundary(25, 55, 790, 395, label="DDR4 Controller & PHY Subsystem (`ddr_ctrl_top.v`, `ddr_scheduler.v`)")

    # AXI4 Slave Front-End (Width 150)
    c.draw_block(40, 95, 150, 115, "AXI4 Slave Front-End\n- AW/W/B & AR/R Converters\n- Burst Splitter (WRAP/INCR)\n- Address Decoder:\n  Bank [2:0], Bank Group [1:0]\n  Row [16:0], Column [9:0]", font_size=6.8)

    # 32-Entry Command Queue (Shifted to x=240 for 50px uncongested wiring gap)
    c.draw_block(240, 95, 160, 115, "32-Entry Command Queue\n(`ddr_scheduler.v`)\n- Read Queue (16 Entries)\n- Write Queue (16 Entries)\n- Aging & Anti-Starvation\n- Read-Over-Write Priority", font_size=6.8)
    c.draw_manhattan_bus([(190, 152), (240, 152)], arrow="end")
    c.text(215, 142, "NATIVE_CMD", font_size=6.2, font_weight="bold")

    # Bank State & Page-Hit Scheduler
    c.draw_block(440, 95, 160, 115, "Bank-Conflict &\nPage-Hit Scheduler\n- 16 Active Bank Trackers\n- Open-Page Policy Optimization\n- Page-Hit Hit/Miss Predictor\n- Auto-Precharge Engine", font_size=6.8)
    c.draw_manhattan_bus([(400, 152), (440, 152)], arrow="end")

    # JEDEC Timing Engine
    c.draw_block(635, 95, 170, 115, "JEDEC Timing Engine\nEnforces Hardware Delays:\n- tRCD = 13.75 ns\n- tRP = 13.75 ns\n- tRAS = 32.0 ns\n- tCL = 13.75 ns (14 cyc)\n- tREFI Refresh (7.8 us)", font_size=6.8)
    c.draw_manhattan_bus([(600, 152), (635, 152)], arrow="end")

    # DFI 4.0 Interface Layer
    c.draw_block(40, 240, 765, 55, "DFI 4.0 Physical Interface (PHY Control Layer)\n- DFI Control Bus (Command, Address, Clock Enable)\n- DFI Write Data Bus (64-bit SDR to 32-bit DDR Serialization)\n- DFI Read Data Bus (De-serialization & DQS Strobe Alignment)\n- ZQ Calibration & Impedance Tuning Engine", font_size=7.2)

    c.draw_manhattan_bus([(720, 210), (720, 240)], arrow="end", label="COMMANDS")

    # DDR4 PHY & Off-Chip DRAM (Wide 55px corridor)
    c.draw_block(40, 325, 350, 65, "On-Chip DDR4 Hardened PHY\n- Delay Locked Loops (DLL)\n- Read/Write Leveling Logic\n- On-Die Termination (ODT) Control", font_size=7.2)
    c.draw_manhattan_bus([(215, 295), (215, 325)], arrow="both", label="DFI_DATA")

    c.draw_terminal_block(445, 325, 360, 65, "Off-Chip DDR4 SDRAM (2GB, x32)", 
                          subtitle="Operating Frequency: 1200 MHz (2400 MT/s)\nBurst Length: BL8 (32 Bytes per Burst)\nPeak Theoretical Bandwidth: 9.6 GB/s", direction="out", font_size=7.2)
    c.draw_manhattan_bus([(390, 357), (445, 357)], arrow="both", slash=True, bus_width="32", label="DDR4_BUS")

    notes = [
        ("A", "The 32-entry out-of-order scheduler re-orders DRAM commands to maximize row-buffer hit rates up to 88%."),
        ("B", "Auto-refresh counters periodically preempt pending accesses to satisfy standard JEDEC 64 ms refresh cycles.")
    ]
    c.draw_footnotes(35, 460, notes)

    out_path = os.path.join(out_dir, "fig_05_02_ddr4_controller.svg")
    c.save(out_path)
    return out_path

def gen_fig_05_03(out_dir):
    c = CadCanvas(840, 500, title="Figure 5-3: 2MB 16-Way Shared L2 Cache Subsystem [Standalone Modular IP]")

    c.text(25, 22, "SMVDU TITAN-X Cache Hierarchy", font_size=10, font_weight="bold", text_anchor="start")
    c.text(815, 22, "L2 Cache Architecture (`memory/l2_cache_top/l2_cache_top.v`) [Standalone IP]", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 815, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 5-3. 2MB 16-Way Set-Associative L2 Cache (4x 512KB Banks), MESI Coherence, and Line Buffers [Standalone IP]", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # Boundary with ample header clearance
    c.draw_subsystem_boundary(25, 55, 790, 385, label="2MB Shared L2 Cache Subsystem (`l2_cache_top.v`: 2048 Sets x 16 Ways x 4 Banks) [Standalone Modular IP]")

    # Core Cluster Request Ingest Station (Left edge terminal block)
    c.draw_terminal_block(35, 95, 140, 115, "Core Ingest Station", 
                          subtitle="Harts 0..4 L1 Misses\n64-bit AXI4 AR/AW Requests\nM0..M9 Core Traffic", direction="in", font_size=7.0)

    # 4-Port Request Arbiter
    c.draw_block(205, 95, 150, 115, "Cross-Core Request Arbiter\n- Round-Robin Fair Arbiter\n- Request Serialization\n- Hazard Address Check\n- Non-Blocking MSHRs", font_size=6.8)
    c.draw_manhattan_bus([(175, 152), (205, 152)], arrow="end", slash=True, bus_width="64")

    # Coherence & MESI Engine
    c.draw_block(385, 95, 185, 115, "MESI Coherence Controller\n- Modified (M), Exclusive (E)\n  Shared (S), Invalid (I)\n- L1 Snoop Broadcast FSM\n- Inclusive Directory State", font_size=6.8)
    c.draw_manhattan_bus([(355, 152), (385, 152)], arrow="end")

    # Tag & Data Arrays
    c.draw_block(600, 95, 205, 55, "16-Way Tag Directory Array\n2048 Sets x 16 Ways (32,768 Lines)\n64-bit Physical Tag Match", font_size=6.8)
    c.draw_block(600, 155, 205, 55, "SRAM Data Array (2MB Total)\n4 Banks x 512KB SRAM Macro\n64-Byte Cache Line Access", font_size=6.8)
    c.draw_manhattan_bus([(570, 122), (600, 122)], arrow="end")
    c.draw_manhattan_bus([(570, 182), (600, 182)], arrow="end")

    # Line Fill & Eviction Buffers
    c.draw_block(205, 245, 365, 65, "Line Fill Buffers & Dirty Eviction Write-Back Queue\n- 8-Entry Outstanding Miss Status Holding Registers (MSHR)\n- Critical Word First Dispatch to CPU Cores\n- Automatic DDR4 Write-Back of Dirty Victim Lines", font_size=7.0)
    c.draw_manhattan_bus([(477, 210), (477, 245)], arrow="end")

    # DDR4 Memory Interface Output Terminal Block
    c.draw_terminal_block(600, 245, 205, 65, "AXI4 Master to DDR4", 
                          subtitle="Connects to Crossbar S0\n64-Byte Burst Transactions\nMain Memory Refill", direction="out", font_size=7.0)
    c.draw_manhattan_bus([(570, 277), (600, 277)], arrow="end", slash=True, bus_width="64")

    # L1 Invalidation & Snoop Bus Output Terminal Block
    c.draw_terminal_block(205, 340, 365, 45, "L1 Cache Invalidation & Snoop Broadcast", 
                          subtitle="Back-Invalidation Bus to Harts 0..4 L1 Instruction and Data Caches", direction="out", font_size=7.0)
    c.draw_manhattan_bus([(387, 310), (387, 340)], arrow="end")

    notes = [
        ("A", "L2 cache geometry: 2MB total capacity, 16 ways, 2048 sets, 64-byte lines distributed across 4x 512KB SRAM banks."),
        ("B", "Inclusive directory ensures all lines resident in L1 instruction or data caches are tracked in L2 for hardware snooping."),
        ("C", "In monolithic top-level integration (`titan_x_top.v`), cores connect directly to crossbar; L2 cache is instantiated for gate validation.")
    ]
    c.draw_footnotes(35, 450, notes)

    out_path = os.path.join(out_dir, "fig_05_03_l2_cache.svg")
    c.save(out_path)
    return out_path

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures")
    os.makedirs(out, exist_ok=True)
    gen_fig_05_01(out)
    gen_fig_05_02(out)
    gen_fig_05_03(out)
