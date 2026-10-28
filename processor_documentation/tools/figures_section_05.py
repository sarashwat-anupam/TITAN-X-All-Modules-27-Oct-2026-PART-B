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
    c = CadCanvas(840, 540, title="Figure 5-1: 15-Master x 9-Slave AXI4 Crossbar Architecture")

    c.text(25, 22, "SMVDU TITAN-X Interconnect Fabric", font_size=10, font_weight="bold", text_anchor="start")
    c.text(815, 22, "15x9 Non-Blocking AXI4 Crossbar (`interconnect/axi4_crossbar.v`)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 815, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 5-1. Crossbar Matrix Architecture, 5-Channel Routing Matrix, and Slave Arbitration Topology", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # Boundary
    c.draw_subsystem_boundary(30, 50, 780, 425, label="15-Master x 9-Slave AXI4 Interconnect Fabric (`axi4_crossbar.v`)")

    # 15 Master Initiators (Top row)
    c.draw_subsystem_boundary(45, 75, 750, 68, label="15 AXI4 Bus Masters (Initiators) [64-bit Data, 40-bit Address]")
    
    master_groups = [
        ("Harts 0..4 Instruction Fetch (M0..M4)", 55, 195),
        ("Harts 0..4 Data Load/Store (M5..M9)", 260, 195),
        ("DMA Initiators (GbE M10, PCIe M11, USB M12)", 465, 195),
        ("Crypto (M13..14)", 670, 115),
    ]

    for title, mx, mw in master_groups:
        c.draw_block(mx, 96, mw, 36, title, font_size=6.8)

    # 5 Independent AXI4 Channels (Horizontal Channel Layer in center)
    c.draw_bus_backbone(45, 175, 750, 45, "5 Independent AXI4 Channels: AW (Write Addr) | W (Write Data) | B (Write Resp) | AR (Read Addr) | R (Read Data)", orientation="horizontal")

    # Connecting lines from Masters into Channel Layer
    c.draw_manhattan_bus([(152, 132), (152, 175)], arrow="end", slash=True, bus_width="5x64")
    c.draw_manhattan_bus([(357, 132), (357, 175)], arrow="both", slash=True, bus_width="5x64")
    c.draw_manhattan_bus([(562, 132), (562, 175)], arrow="both", slash=True, bus_width="3x64")
    c.draw_manhattan_bus([(727, 132), (727, 175)], arrow="both", slash=True, bus_width="2x64")

    # Crossbar Routing & Arbitration Core
    c.draw_block(45, 245, 750, 65, "Non-Blocking Full-Crossbar Switch Routing & Arbitration Engine\n"
                                   "- 9 Parallel Round-Robin Arbiters (1 Arbiter per Slave Port: Zero Starvation Guarantee)\n"
                                   "- 40-Bit Address Decoding with Base/Mask Configuration Registers\n"
                                   "- Queue-Based Transaction Outstanding Request Tracking (Up to 16 Outstanding Bursts per Master)", 
                 font_size=7.2)

    c.draw_manhattan_bus([(420, 220), (420, 245)], arrow="end")

    # 9 Slaves (Bottom Row)
    c.draw_subsystem_boundary(45, 335, 750, 95, label="9 AXI4 Bus Slaves (Targets)")

    slaves = [
        ("Slave 0: DDR4 SDRAM\n0x8000_0000..0xFFFF_FFFF\n(2GB Main Memory)", 55, 170),
        ("Slave 1: APB Peripheral Bridge\n0x4000_0000..0x4FFF_FFFF\n(UART, CAN, RTC, GPIO)", 235, 170),
        ("Slave 2: On-Chip BootROM\n0x1000_0000..0x1FFF_FFFF\n(256MB QSPI / Boot Code)", 415, 160),
        ("Slaves 3..8: DECERR Decoders\nUnmapped Memory Addresses\n(Returns 2'b11 DECERR & 0xDEAD)", 585, 200),
    ]

    for title, sx, sw in slaves:
        c.draw_block(sx, 355, sw, 60, title, font_size=6.8)

    # Connections from Routing Engine into Slaves
    c.draw_manhattan_bus([(140, 310), (140, 355)], arrow="both", slash=True, bus_width="64")
    c.draw_manhattan_bus([(320, 310), (320, 355)], arrow="both", slash=True, bus_width="32")
    c.draw_manhattan_bus([(495, 310), (495, 355)], arrow="both", slash=True, bus_width="32")
    c.draw_manhattan_bus([(685, 310), (685, 355)], arrow="end")
    c.text(692, 324, "DECERR Trap", font_size=6.8, font_weight="bold", text_anchor="start")

    notes = [
        ("A", "The non-blocking matrix architecture supports concurrent data transfers between disjoint master/slave pairs at up to 19.2 GB/s."),
        ("B", "Access to unmapped address space triggers hardware DECERR generation and routes bus error traps to the initiating core.")
    ]
    c.draw_footnotes(35, 490, notes)

    out_path = os.path.join(out_dir, "fig_05_01_axi4_crossbar.svg")
    c.save(out_path)
    return out_path

def gen_fig_05_02(out_dir):
    c = CadCanvas(820, 500, title="Figure 5-2: DDR4 Memory Controller & Command Scheduler Subsystem")

    c.text(25, 22, "SMVDU TITAN-X Memory Subsystem", font_size=10, font_weight="bold", text_anchor="start")
    c.text(795, 22, "DDR4 Subsystem Architecture (`memory/ddr4/ddr_ctrl_top.v`)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 795, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 5-2. 32-Entry Command Scheduler, Bank-Conflict Predictor, and DFI 4.0 Physical Interface", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    c.draw_subsystem_boundary(30, 55, 760, 380, label="DDR4 Controller & PHY Subsystem (`ddr_ctrl_top.v`, `ddr_scheduler.v`)")

    # AXI4 Slave Front-End
    c.draw_block(45, 80, 150, 110, "AXI4 Slave Front-End\n- AW/W/B & AR/R Converters\n- Burst Splitter (WRAP/INCR)\n- Address Decoder:\n  Bank [2:0], Bank Group [1:0]\n  Row [16:0], Column [9:0]", font_size=6.8)

    # 32-Entry Command Queue
    c.draw_block(225, 80, 160, 110, "32-Entry Command Queue\n(`ddr_scheduler.v`)\n- Read Queue (16 Entries)\n- Write Queue (16 Entries)\n- Aging & Anti-Starvation\n- Read-Over-Write Priority", font_size=6.8)
    c.draw_manhattan_bus([(195, 135), (225, 135)], arrow="end")
    c.text(210, 126, "NATIVE_CMD", font_size=6.2, font_weight="bold")

    # Bank State & Page-Hit Scheduler
    c.draw_block(415, 80, 165, 110, "Bank-Conflict &\nPage-Hit Scheduler\n- 16 Active Bank Trackers\n- Open-Page Policy Optimization\n- Page-Hit Hit/Miss Predictor\n- Auto-Precharge Engine", font_size=6.8)
    c.draw_manhattan_bus([(385, 135), (415, 135)], arrow="end")

    # JEDEC Timing Engine
    c.draw_block(610, 80, 165, 110, "JEDEC Timing Engine\nEnforces Hardware Delays:\n- tRCD = 13.75 ns\n- tRP = 13.75 ns\n- tRAS = 32.0 ns\n- tCL = 13.75 ns (14 cyc)\n- tREFI Refresh (7.8 us)", font_size=6.8)
    c.draw_manhattan_bus([(580, 135), (610, 135)], arrow="end")

    # DFI 4.0 Interface Layer
    c.draw_block(45, 230, 730, 55, "DFI 4.0 Physical Interface (PHY Control Layer)\n- DFI Control Bus (Command, Address, Clock Enable)\n- DFI Write Data Bus (64-bit SDR to 32-bit DDR Serialization)\n- DFI Read Data Bus (De-serialization & DQS Strobe Alignment)\n- ZQ Calibration & Impedance Tuning Engine", font_size=7.2)

    c.draw_manhattan_bus([(692, 190), (692, 230)], arrow="end", label="COMMANDS")

    # DDR4 PHY & Off-Chip DRAM
    c.draw_block(45, 320, 345, 60, "On-Chip DDR4 Hardened PHY\n- Delay Locked Loops (DLL)\n- Read/Write Leveling Logic\n- On-Die Termination (ODT) Control", font_size=7.2)
    c.draw_manhattan_bus([(217, 285), (217, 320)], arrow="both", label="DFI_DATA")

    c.draw_block(430, 320, 345, 60, "Off-Chip DDR4 SDRAM (2GB, x32)\nOperating Frequency: 1200 MHz (2400 MT/s)\nBurst Length: BL8 (32 Bytes per Burst)\nPeak Theoretical Bandwidth: 9.6 GB/s", font_size=7.2)
    c.draw_manhattan_bus([(390, 350), (430, 350)], arrow="both", slash=True, bus_width="32", label="DDR4_BUS")

    notes = [
        ("A", "The 32-entry out-of-order scheduler re-orders DRAM commands to maximize row-buffer hit rates up to 88%."),
        ("B", "Auto-refresh counters periodically preempt pending accesses to satisfy standard JEDEC 64 ms refresh cycles.")
    ]
    c.draw_footnotes(35, 450, notes)

    out_path = os.path.join(out_dir, "fig_05_02_ddr4_controller.svg")
    c.save(out_path)
    return out_path

def gen_fig_05_03(out_dir):
    c = CadCanvas(820, 490, title="Figure 5-3: 512KB 4-Way Shared L2 Cache Subsystem")

    c.text(25, 22, "SMVDU TITAN-X Cache Hierarchy", font_size=10, font_weight="bold", text_anchor="start")
    c.text(795, 22, "L2 Cache Architecture (`memory/l2_cache/l2_cache.v`)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 795, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 5-3. 512KB 4-Way Set-Associative L2 Cache, MESI Coherence Engine, and Line Buffers", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    c.draw_subsystem_boundary(30, 55, 760, 370, label="Shared L2 Cache Subsystem Architecture (`l2_cache.v`)")

    # Core Requests on top
    c.draw_block(45, 80, 220, 50, "Core Cluster Request Port\n(M0..M9 Aggregated Traffic)\n- Addr [39:0], Data [63:0]\n- Read / Write / Atomic (AMO)", font_size=7.2)

    # 4-Way Set-Associative RAM Array
    c.draw_subsystem_boundary(300, 80, 470, 180, label="512KB SRAM Array (4 Ways x 128KB | 64-Byte Line Size)")

    ways = [
        ("Way 0 (128KB)", "Tag Array | Data Array", 315, 100),
        ("Way 1 (128KB)", "Tag Array | Data Array", 425, 100),
        ("Way 2 (128KB)", "Tag Array | Data Array", 535, 100),
        ("Way 3 (128KB)", "Tag Array | Data Array", 645, 100),
    ]

    for title, sub, wx, ww in ways:
        c.draw_block(wx, 110, ww, 90, title, subtitle=sub, font_size=6.8)

    c.draw_manhattan_bus([(265, 105), (300, 105)], arrow="end", slash=True, bus_width="40", label="INDEX/TAG")

    # 4-Way Comparator & Hit Logic
    c.draw_block(315, 215, 440, 35, "4-Way Tag Parallel Comparator & Hit/Miss Detection Logic (Pseudo-LRU Replacement)", font_size=7.2)
    c.draw_manhattan_bus([(535, 200), (535, 215)], arrow="end")

    # MESI Coherence Controller
    c.draw_block(45, 150, 220, 110, "MESI Coherence Controller\n- Modified (M)\n- Exclusive (E)\n- Shared (S)\n- Invalid (I)\n- L1 Cache Snooping Bus\n- Invalidation Multicast FSM", font_size=6.8)

    # Non-Blocking Line Buffers
    c.draw_block(45, 285, 220, 85, "Non-Blocking Line Buffers\n- 4-Entry Miss Status Holding (MSHR)\n- 64-Byte Line Fill Buffer\n- 64-Byte Write-Back Dirty Buffer", font_size=6.8)

    # AXI4 Master Interface to Main Memory
    c.draw_block(300, 285, 470, 85, "AXI4 Master Interface to DDR4 Controller (Port S0)\n- 64-Byte Burst Transactions (ARLEN = 7, 8 beats x 64 bits)\n- Read Line Fill Handshake\n- Write-Back Dirty Eviction Channel\n- DECERR Intercept & Trap Notification", font_size=7.2)

    c.draw_manhattan_bus([(265, 327), (300, 327)], arrow="both", slash=True, bus_width="64")
    c.draw_manhattan_bus([(535, 250), (535, 285)], arrow="end")
    c.text(542, 268, "MISS_FILL / EVICT", font_size=6.2, font_weight="bold", text_anchor="start")

    notes = [
        ("A", "L2 cache hit latency is 4 clock cycles; cache misses resolve in 38 cycles under idle DDR4 memory channel conditions."),
        ("B", "Pseudo-LRU tree algorithm achieves within 1.2% miss-rate parity of full True-LRU with 75% reduced gate area.")
    ]
    c.draw_footnotes(35, 440, notes)

    out_path = os.path.join(out_dir, "fig_05_03_l2_cache.svg")
    c.save(out_path)
    return out_path

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures")
    os.makedirs(out, exist_ok=True)
    gen_fig_05_01(out)
    gen_fig_05_02(out)
    gen_fig_05_03(out)
