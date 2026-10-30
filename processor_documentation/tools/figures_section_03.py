#!/usr/bin/env python3
"""
CAD Vector Diagrams for Section 03: Core Pipeline & Datapath (Refined Layout)
- Figure 3-1: 5-Stage In-Order Pipeline Organization
- Figure 3-2: Instruction Fetch Pipeline & Branch Prediction
- Figure 3-3: Instruction Decode & Dual-Bank Register File
- Figure 3-4: 64-bit Integer ALU & Execution Datapath (TI TMS320C6454 Fig 2-1 Standard)
- Figure 3-5: Radix-4 Multiplier & Restoring Divider Datapath
- Figure 3-6: 3-Level Operand Forwarding & Hazard Resolution Network
"""

import os
from cad_engine import CadCanvas

def gen_fig_03_01(out_dir):
    c = CadCanvas(860, 530, title="Figure 5-1: 5-Stage In-Order Pipeline Organization")

    c.text(25, 22, "SMVDU TITAN-X Application Core", font_size=10, font_weight="bold", text_anchor="start")
    c.text(835, 22, "Classic RISC 5-Stage In-Order Microarchitecture", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 835, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 5-1. Five-Stage Pipeline Organization with Synchronous Inter-Stage Registers and Bypass Paths", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # 5 Stages Boundaries
    stages = [
        ("Instruction Fetch (IF)", 40, 135),
        ("Instruction Decode (ID)", 210, 135),
        ("Execute (EX)", 380, 140),
        ("Memory Access (MEM)", 550, 135),
        ("Write-Back (WB)", 715, 110),
    ]

    for title, sx, sw in stages:
        c.draw_subsystem_boundary(sx, 55, sw, 305, label=title)

    # Inter-Stage Pipeline Registers
    preg_w, preg_h, preg_y = 20, 280, 70
    pregs = [("IF/ID", 182), ("ID/EX", 352), ("EX/MEM", 524), ("MEM/WB", 690)]

    for label, px in pregs:
        c.draw_block(px, preg_y, preg_w, preg_h, "", fill="#f1f5f9", stroke_width=1.5)
        for i, char in enumerate(label):
            c.text(px + preg_w/2, preg_y + 110 + i * 14, char, font_size=7.5, font_weight="bold")

    # IF Stage components
    c.draw_block(50, 95, 115, 36, "Program Counter\n(PC Register)", subtitle="64-bit Reset 0x1000", font_size=7.2)
    c.draw_block(50, 145, 115, 36, "PC + 4 Adder\nSequential Flow", font_size=7.2)
    c.draw_block(50, 195, 115, 45, "AXI4 Instruction\nFetch Interface\n(M0..M4: AR/R)", font_size=7.2)
    c.draw_block(50, 255, 115, 35, "Branch Target Buffer\n(BTB / BHT Predictor)", font_size=6.8)

    # ID Stage components
    c.draw_block(220, 95, 115, 40, "Instruction Register\n32-bit Latch", subtitle="Decode Formatter", font_size=7.2)
    c.draw_block(220, 150, 115, 75, "Register File (x0..x31)\n32 x 64-bit Integer\nDual Read Ports\nSingle Write Port", font_size=6.8)
    c.draw_block(220, 240, 115, 35, "Immediate Generator\nI, S, B, U, J Types", font_size=6.8)
    c.draw_block(220, 285, 115, 35, "Control Word FSM\nALUOp / Mem / Branch", font_size=6.8)

    # EX Stage components
    c.draw_trapezoid_mux(390, 100, 25, 45, orientation="horizontal", label="A")
    c.draw_trapezoid_mux(390, 160, 25, 45, orientation="horizontal", label="B")
    c.draw_block(430, 90, 80, 65, "64-bit ALU\nADD, SUB, SLL\nSRL, SRA, LOG\nSLT, SLTU", font_size=6.8)
    c.draw_block(430, 170, 80, 50, "Radix-4 Mult\n& Restoring Div\n(M-Extension)", font_size=6.8)
    c.draw_block(390, 235, 120, 35, "Branch Condition\nEvaluator (BEQ/BNE/BLT)", font_size=6.8)
    c.draw_block(390, 285, 120, 35, "PMA / PMP Checker\nAddress Validator", font_size=6.8)

    # MEM Stage components
    c.draw_block(560, 95, 115, 65, "Data Memory Unit\nAXI4 Master (M5..M9)\nLoad/Store Controller\nByte, Half, Word, Double", font_size=6.8)
    c.draw_block(560, 180, 115, 45, "Sv39 Virtual MMU\n64-Entry TLB / PTW\nPhysical Addr Gen", font_size=6.8)
    c.draw_block(560, 245, 115, 45, "Exception Detector\nLoad/Store Misalign\nPage Faults", font_size=6.8)

    # WB Stage components
    c.draw_trapezoid_mux(725, 105, 25, 60, orientation="horizontal", label="WB")
    c.draw_block(760, 100, 55, 70, "Write\nBack\nCommit\n(Rd, Data)", font_size=6.8)
    c.draw_block(725, 190, 90, 45, "CSR Register File\n(Zicsr M/S Modes)\nInterrupt Commit", font_size=6.8)

    # Forwarding & Hazard Unit (Ground truth from rv_core_top.v lines 295-310)
    c.draw_block(210, 375, 470, 42, "Hazard Detection & 3-Level Operand Forwarding Network (`rv_core_top.v:295-310`)", 
                 subtitle="Load-Use Interlock Logic | Branch Mispredict Flush | EX->EX, MEM->EX, WB->EX Bypass Multiplexers", font_size=7.5)

    # Connecting Buses
    c.draw_manhattan_bus([(165, 112), (182, 112)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(202, 112), (220, 112)], arrow="end", slash=True, bus_width="32")
    c.draw_manhattan_bus([(335, 120), (352, 120)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(335, 165), (352, 165)], arrow="end", slash=True, bus_width="64")
    
    # ID/EX to MUX A and B inputs (Clean 18px segments)
    c.draw_manhattan_bus([(372, 122), (390, 122)], arrow="end")
    c.draw_manhattan_bus([(372, 182), (390, 182)], arrow="end")

    # ALU and Mult to EX/MEM
    c.draw_manhattan_bus([(510, 122), (524, 122)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(544, 122), (560, 122)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(675, 122), (690, 122)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(710, 122), (725, 122)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(750, 135), (760, 135)], arrow="end", slash=True, bus_width="64")

    # Write-back loop to Register File
    c.draw_manhattan_bus([(785, 170), (785, 435), (150, 435), (150, 185), (220, 185)], 
                         arrow="end", slash=True, bus_width="64", label="WB Data & Rd Address", slash_idx=1)

    # Hazard & Forwarding control links (Clear of PMA block)
    c.draw_manhattan_bus([(402, 375), (402, 205)], arrow="end")
    c.draw_manhattan_bus([(402, 205), (402, 145)], arrow="end")
    c.text(420, 345, "Fwd Select", font_size=6.5, font_weight="bold")
    
    # Branch outcome feeds into Hazard unit
    c.draw_manhattan_bus([(450, 270), (450, 375)], arrow="end", label="Branch Outcome", custom_label_pos=(480, 345))
    
    # Stall and Flush signals to pipeline registers
    c.draw_manhattan_bus([(362, 375), (362, 350)], arrow="end", label="ID/EX Flush")
    c.draw_manhattan_bus([(192, 375), (192, 350)], arrow="end", label="IF/ID Flush")

    notes = [
        ("A", "The pipeline resolves branch outcomes in the EX stage, asserting synchronous flush to IF/ID and ID/EX on mispredicts."),
        ("B", "Load-use data hazards introduce a mandatory 1-cycle pipeline bubble enforced by `rv_core_top.v` interlock logic."),
        ("C", "Full 3-level operand forwarding eliminates stalls for all consecutive ALU-to-ALU instructions.")
    ]
    c.draw_footnotes(35, 470, notes)

    out_path = os.path.join(out_dir, "fig_03_01_pipeline_5stage.svg")
    c.save(out_path)
    return out_path

def gen_fig_03_02(out_dir):
    c = CadCanvas(840, 500, title="Figure 4-1: Instruction Fetch Pipeline & Branch Prediction")

    c.text(25, 22, "SMVDU TITAN-X Application Core", font_size=10, font_weight="bold", text_anchor="start")
    c.text(815, 22, "Instruction Fetch Unit (`rv_fetch.v`)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 815, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 4-1. Instruction Fetch Pipeline, PC Redirection Matrix, and AXI4-AR Channel Interface (Texas Instruments Standard)", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # Boundary with ample 40px clearance below title
    c.draw_subsystem_boundary(30, 55, 780, 385, label="Instruction Fetch Subsystem Architecture (`rv_fetch.v`)")

    # Standardized Terminal Block for PC Redirection Inputs (Clear, uncluttered)
    c.draw_terminal_block(38, 170, 52, 95, "PC Target\nIngest", subtitle="EX Branch\nMTVEC Trap\nJAL/JALR", direction="in", font_size=6.5)

    # PC Mux (Placed at x=105, y=165)
    c.draw_trapezoid_mux(105, 165, 35, 105, orientation="horizontal", label="PC\nMUX")
    c.draw_manhattan_bus([(90, 200), (105, 200)], arrow="none")
    c.draw_manhattan_bus([(90, 235), (105, 235)], arrow="none")

    # Sequential Adder (Placed at y=95 for 40px clearance from header)
    c.draw_block(165, 95, 105, 45, "Sequential Adder\n(+4 Bytes)", subtitle="64-Bit Adder", font_size=7.2)
    
    # Sequential Adder output feeding into PC MUX
    c.draw_manhattan_bus([(165, 115), (95, 115), (95, 180), (105, 180)], arrow="end")
    c.text(90, 107, "PC+4", font_size=6.2, font_weight="bold", text_anchor="end")

    # PC Register (Placed at x=165, y=190)
    c.draw_block(165, 190, 105, 55, "PC Register\n(64-bit)\nReset: 0x1000_0000", font_size=7.2)
    c.draw_manhattan_bus([(140, 217), (165, 217)], arrow="end", slash=True, bus_width="64")

    # PC Register Output Distribution Bus (Backbone at x=285)
    c.draw_manhattan_bus([(270, 217), (285, 217)], arrow="none", slash=True, bus_width="64")
    
    # Feedback to Sequential Adder
    c.draw_manhattan_bus([(285, 217), (285, 120), (270, 120)], arrow="end")

    # Branch Target Buffer & Branch History Table (Placed at y=95 and y=175)
    c.draw_block(315, 95, 160, 65, "Branch Target Buffer (BTB)\n64-Entry Direct Mapped\nTag, Target PC, Valid Bit", font_size=7.0)
    c.draw_block(315, 175, 160, 55, "Branch History Table (BHT)\n2-Bit Saturating Counters\nDynamic Direction FSM", font_size=7.0)

    # Connections from PC distribution backbone into BTB & BHT
    c.draw_manhattan_bus([(285, 135), (315, 135)], arrow="end")
    c.draw_manhattan_bus([(285, 202), (315, 202)], arrow="end")

    # BTB prediction output feeding back into PC Mux
    c.draw_manhattan_bus([(395, 95), (395, 75), (122, 75), (122, 165)], arrow="end", label="BTB Target")

    # AXI4 Instruction Master Interface (Routes cleanly BELOW BHT at y=245 — ZERO intersections!)
    c.draw_block(505, 130, 155, 115, "AXI4 Instruction Fetch Master\nInterface Unit (`rv_fetch.v`)\n- ARADDR [39:0] Address Gen\n- ARLEN = 0 (Single Beat 32b)\n- ARVALID / ARREADY Handshake\n- RDATA [31:0] Latch & Parity", font_size=6.8)
    c.draw_manhattan_bus([(285, 217), (285, 245), (490, 245), (490, 185), (505, 185)], 
                         arrow="end", slash=True, bus_width="40", label="ARADDR", slash_idx=1, custom_label_pos=(390, 255))

    # Off-chip AXI4 Channel Output/Input Stubs (Zero intrusion into fetch master block!)
    c.draw_manhattan_bus([(660, 155), (700, 155)], arrow="end", slash=True, bus_width="40")
    c.text(705, 155, "ARADDR[39:0]", font_size=7.2, text_anchor="start")

    c.draw_manhattan_bus([(660, 185), (700, 185)], arrow="end")
    c.text(705, 185, "ARVALID / ARREADY", font_size=7.2, text_anchor="start")

    c.draw_manhattan_bus([(700, 215), (660, 215)], arrow="end", slash=True, bus_width="32")
    c.text(705, 215, "RDATA[31:0] / RVALID", font_size=7.2, text_anchor="start")

    # Instruction Alignment Buffer
    c.draw_block(505, 275, 155, 60, "Instruction Alignment\n& 32-bit Fetch Buffer\nValid, Misaligned Fault", font_size=7.2)
    c.draw_manhattan_bus([(582, 245), (582, 275)], arrow="end", slash=True, bus_width="32")

    # Output to IF/ID Pipeline Register
    c.draw_terminal_block(690, 275, 80, 60, "IF/ID Reg\n(Instr[31:0]\nPC[63:0])", direction="out", font_size=7.0)
    c.draw_manhattan_bus([(660, 305), (690, 305)], arrow="end", slash=True, bus_width="32")

    notes = [
        ("A", "The fetch unit enforces 32-bit aligned accesses; unaligned instruction fetch traps trigger `MCAUSE = 0x0`."),
        ("B", "BTB hits redirect the PC in the next clock cycle with 0-bubble penalty when correctly predicted taken.")
    ]
    c.draw_footnotes(35, 455, notes)

    out_path = os.path.join(out_dir, "fig_03_02_fetch_pipeline.svg")
    c.save(out_path)
    return out_path

def gen_fig_03_03(out_dir):
    c = CadCanvas(840, 510, title="Figure 4-2: Instruction Decode & Dual-Bank Register File")

    c.text(25, 22, "SMVDU TITAN-X Application Core", font_size=10, font_weight="bold", text_anchor="start")
    c.text(815, 22, "Instruction Decode & RegFile (`rv_decode.v`)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 815, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 4-2. Instruction Decode, Dual-Bank Integer Register File, and Immediate Extraction (Texas Instruments Standard)", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # Subsystem Boundary
    c.draw_subsystem_boundary(30, 55, 780, 395, label="Instruction Decode & Register File Architecture (`rv_decode.v`)")

    # Instruction Latch (from IF/ID)
    c.draw_block(45, 95, 125, 55, "Instruction Latch\nINSTR [31:0]\n(from IF/ID)", font_size=7.2)

    # Immediate Extractor Block
    c.draw_block(45, 165, 125, 65, "Immediate Generator\n- I-Type (Imm[11:0])\n- S-Type (Store)\n- B-Type (Branch)\n- U/J-Type (LUI/JAL)", font_size=6.8)
    c.draw_manhattan_bus([(107, 150), (107, 165)], arrow="end", slash=True, bus_width="32")

    # WB Stage Feedback Ingest Station (Dedicated Terminal Block - NO floating lines!)
    c.draw_terminal_block(45, 245, 125, 65, "WB Stage Ingest", subtitle="RD Addr [4:0]\nWB Data [63:0]", direction="in", font_size=7.0)

    # Subdivided Register File (TI Figure 2-1 Style)
    c.draw_subdivided_regfile(215, 80, 205, 140, 
                              "Register File Bank A (Even Regs)", 
                              "Register File Bank B (Odd Regs)",
                              "Even: x0, x2, x4, ... x30\nDual Read Port A (64-bit)", 
                              "Odd: x1, x3, x5, ... x31\nDual Read Port B (64-bit)")

    # RS1 and RS2 Address Lines into RegFile
    c.draw_manhattan_bus([(170, 110), (215, 110)], arrow="end", slash=True, bus_width="5", label="RS1[4:0]")
    c.draw_manhattan_bus([(170, 135), (215, 135)], arrow="end", slash=True, bus_width="5", label="RS2[4:0]")

    # Write Port RD & WB Data from Ingest Station into RegFile
    c.draw_manhattan_bus([(170, 260), (310, 260), (310, 220)], arrow="end", slash=True, bus_width="5", label="RD[4:0]")
    c.draw_manhattan_bus([(170, 290), (345, 290), (345, 220)], arrow="end", slash=True, bus_width="64", label="WB Data[63:0]")

    # Control Word Decoder (Placed at y=240 so operand buses above are completely clear!)
    c.draw_block(465, 240, 160, 105, "Control Word Decoder (`rv_decode.v`)\n"
                                     "- ALU Control [4:0] & ALUSrc\n"
                                     "- Branch Type [2:0] & Jump\n"
                                     "- MemRead / MemWrite Enable\n"
                                     "- RegWrite Enable & Dest RD\n"
                                     "- Privilege Mode Check", font_size=6.8)

    # OPCODE bus routes in open corridor between Latch and RegFile directly into Decoder (ZERO boundary clashes!)
    c.draw_manhattan_bus([(170, 120), (190, 120), (190, 315), (465, 315)], 
                         arrow="end", slash=True, bus_width="7", label="OPCODE[6:0]", custom_label_pos=(320, 325))

    # Hazard Detection & Stall Unit (Grounded to rv_decode.v and rv_core_top.v)
    c.draw_block(465, 360, 160, 65, "Hazard & Stall Logic (`rv_decode.v`)\n"
                                     "- Load-Use Hazard Interlock\n"
                                     "- RAW Register Dependency Detect\n"
                                     "- Multi-Cycle Execution Freeze", font_size=6.8)

    # Outputs to ID/EX Pipeline Register (At x=675)
    c.draw_block(675, 80, 115, 345, "ID/EX Pipeline Register\n\nRS1 Data [63:0]\nRS2 Data [63:0]\nImmediate [63:0]\nPC [63:0]\nRD Addr [4:0]\nControl Vector [24:0]", fill="#f1f5f9", font_size=6.8)
    
    # UNCONGESTED OPERAND ROUTING CHANNELS
    c.draw_manhattan_bus([(420, 110), (675, 110)], arrow="end", slash=True, bus_width="64", label="RS1_DATA")
    c.draw_manhattan_bus([(420, 160), (675, 160)], arrow="end", slash=True, bus_width="64", label="RS2_DATA")
    
    # IMM_DATA routes cleanly below RegFile (y=220) and above Decoder (y=240) — ZERO block slicing!
    c.draw_manhattan_bus([(170, 195), (195, 195), (195, 226), (675, 226)], 
                         arrow="end", slash=True, bus_width="64", label="IMM_DATA", custom_slash_pos=(540, 226))

    # Control vector from decoder into ID/EX (Disjoint vertical positions!)
    c.draw_manhattan_bus([(625, 275), (675, 275)], arrow="end", slash=True, bus_width="25", label="CTRL_VEC")
    
    # Stall signal from hazard logic
    c.draw_manhattan_bus([(625, 390), (675, 390)], arrow="end", label="STALL")

    notes = [
        ("A", "Register x0 is hardwired to 64'h0; writes to x0 are discarded without raising exceptions."),
        ("B", "Register file supports asynchronous dual-port read and synchronous single-port write with internal bypass.")
    ]
    c.draw_footnotes(35, 465, notes)

    out_path = os.path.join(out_dir, "fig_03_03_decode_regfile.svg")
    c.save(out_path)
    return out_path

def gen_fig_03_04(out_dir):
    c = CadCanvas(860, 560, title="Figure 4-3: 64-bit Integer ALU & Execution Datapath")

    c.text(25, 22, "SMVDU TITAN-X Application Core", font_size=10, font_weight="bold", text_anchor="start")
    c.text(835, 22, "Execution Datapath (TI TMS320C6454 Fig 2-1 Standard)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 835, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 4-3. 64-Bit Integer ALU Datapath, Trapezoidal Operand Selectors, and Sub-Execution Units (Texas Instruments Standard)", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # Outer Execution Stage Boundary
    c.draw_subsystem_boundary(25, 55, 810, 435, label="Execute Stage Architecture (`rv_execute.v`, `rv_alu.v`)")

    # Operand A Input Terminal Station (NO floating wires!)
    c.draw_terminal_block(35, 90, 120, 115, "Operand A Ingest", 
                          subtitle="RS1 Data [63:0]\nEX/MEM Bypass [63:0]\nMEM/WB Bypass [63:0]\nCurrent PC [63:0]", direction="in", font_size=6.8)

    # Operand A Trapezoid Multiplexer (Shifted left to x=175 to leave 90px routing corridor)
    c.draw_trapezoid_mux(175, 90, 40, 115, orientation="horizontal", label="MUX\nA")
    inputs_a = [105, 130, 155, 180]
    for y_pos in inputs_a:
        c.draw_manhattan_bus([(155, y_pos), (175, y_pos)], arrow="none")

    # Operand B Input Terminal Station (NO floating wires!)
    c.draw_terminal_block(35, 255, 120, 115, "Operand B Ingest", 
                          subtitle="RS2 Data [63:0]\nEX/MEM Bypass [63:0]\nMEM/WB Bypass [63:0]\nImmediate [63:0]", direction="in", font_size=6.8)

    # Operand B Trapezoid Multiplexer (Shifted left to x=175)
    c.draw_trapezoid_mux(175, 255, 40, 115, orientation="horizontal", label="MUX\nB")
    inputs_b = [270, 295, 320, 345]
    for y_pos in inputs_b:
        c.draw_manhattan_bus([(155, y_pos), (175, y_pos)], arrow="none")

    # Operand Distribution Buses (Wide 90px corridor — ZERO collisions!)
    c.draw_manhattan_bus([(215, 147), (305, 147)], arrow="none", slash=True, bus_width="64", label="OP_A [63:0]")
    c.draw_manhattan_bus([(215, 312), (305, 312)], arrow="none", slash=True, bus_width="64", label="OP_B [63:0]")

    # Four Sub-Execution Units (TI Figure 2-1 Style Stack: .ADD, .SFT, .LOG, .CMP)
    units = [
        (".ADD / .SUB Unit", "64-bit Parallel Prefix Adder\nSigned / Unsigned Addition\nWord Ops (ADDW, SUBW)", 80, 55),
        (".SFT Unit (Shifter)", "64-bit Barrel Shifter\nSLL, SRL, SRA (Logical/Arith)\nWord Shifts (SLLW, SRLW, SRAW)", 150, 55),
        (".LOG Unit (Bitwise)", "Boolean Logic Core\nAND, OR, XOR, ANDN, ORN\nBit Manipulation Extensions", 220, 55),
        (".CMP Unit (Compare)", "Set-Less-Than Evaluator\nSLT (Signed), SLTU (Unsigned)\nBranch Condition Zero/Sign Flags", 290, 55),
    ]

    for title, sub, y_pos, h_sz in units:
        c.draw_block(305, y_pos, 220, h_sz, title, subtitle=sub, font_size=7.2)
        c.draw_manhattan_bus([(270, 147), (270, y_pos + 18), (305, y_pos + 18)], arrow="end")
        c.draw_manhattan_bus([(285, 312), (285, y_pos + 36), (305, y_pos + 36)], arrow="end")

    # Sub-unit output lines routing to Result Trapezoid Multiplexer
    c.draw_trapezoid_mux(575, 110, 45, 190, orientation="horizontal", label="RES\nMUX")
    for idx, (_, _, y_pos, _) in enumerate(units):
        c.draw_manhattan_bus([(525, y_pos + 27), (575, 130 + idx * 45)], arrow="none", slash=False)

    # Result Output to EX/MEM Register
    c.draw_block(685, 160, 135, 95, "EX/MEM\nPipeline Register\n\nALU Result [63:0]\nRS2 Store Data [63:0]\nRD Target [4:0]\nBranch Taken Flag", fill="#f1f5f9", font_size=7.2)
    c.draw_manhattan_bus([(620, 205), (685, 205)], arrow="end", slash=True, bus_width="64", label="ALU_OUT")

    # Load/Store Address Output Terminal Block (Routes ABOVE RES MUX at y=80 — ZERO slicing!)
    c.draw_terminal_block(685, 75, 135, 50, "MEM Addr Station", subtitle="MEM_ADDR [39:0]\nto Data Memory (MEM)", direction="out", font_size=6.8)
    c.draw_manhattan_bus([(525, 95), (550, 95), (550, 80), (685, 80)], arrow="end", slash=True, bus_width="40", label="MEM_ADDR")

    # Branch Condition Block & Output Terminal Station
    c.draw_block(305, 365, 220, 45, "Branch & Zero Condition Logic\n- Zero Flag: `(ALU_OUT == 0)`\n- Sign Flag: `ALU_OUT[63]`\n- Overflow: `V Flag`", font_size=6.8)
    c.draw_terminal_block(685, 365, 135, 45, "Branch Flag Out", subtitle="BRANCH_TAKEN\nto Fetch / PC Mux", direction="out", font_size=6.8)
    c.draw_manhattan_bus([(525, 387), (685, 387)], arrow="end", label="BRANCH_TAKEN", custom_label_pos=(605, 387))

    notes = [
        ("A", "Word operations (ADDW, SUBW, SLLW, SRLW, SRAW) truncate operands to 32 bits and sign-extend the 32-bit result to 64 bits."),
        ("B", "ALU output directly feeds EX/MEM bypass paths (`1x`) and MEM/WB bypass paths (`2x`) with zero stall penalty.")
    ]
    c.draw_footnotes(35, 505, notes)

    out_path = os.path.join(out_dir, "fig_03_04_alu_datapath.svg")
    c.save(out_path)
    return out_path

def gen_fig_03_05(out_dir):
    c = CadCanvas(840, 500, title="Figure 5-2: Radix-4 Multiplier & Restoring Divider Datapath")

    c.text(25, 22, "SMVDU TITAN-X Application Core", font_size=10, font_weight="bold", text_anchor="start")
    c.text(815, 22, "M-Extension Execution Subsystems", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 815, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 5-2. Radix-4 Booth Multiplier Tree and 64-Cycle Restoring Divider Architecture (Texas Instruments Standard)", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    c.draw_subsystem_boundary(30, 55, 780, 380, label="Multiplication & Division Acceleration Complex (`rv_multiplier.v`, `rv_divider.v`)")

    # Left Half: Radix-4 Multiplier (Ample 35px clearance below title)
    c.draw_subsystem_boundary(45, 85, 345, 335, label="Radix-4 Booth Multiplier (`rv_multiplier.v`)")
    c.draw_terminal_block(55, 115, 145, 40, "Multiplicand (RS1)", subtitle="64-bit Data Latch", direction="in", font_size=7.0)
    c.draw_terminal_block(225, 115, 150, 40, "Multiplier (RS2)", subtitle="64-bit Data Latch", direction="in", font_size=7.0)

    c.draw_block(225, 170, 150, 45, "Radix-4 Booth Recoder\n33 Partial Product Gen\n{-2X, -X, 0, +X, +2X}", font_size=6.8)
    c.draw_manhattan_bus([(300, 155), (300, 170)], arrow="end")

    c.draw_block(55, 230, 320, 55, "Wallace Tree Reduction Array (Carry-Save Form)\n4:2 Compressors & 3:2 Full Adders (4 Reduction Levels)\nProduces 128-bit Sum and Carry Vectors", font_size=6.8)
    c.draw_manhattan_bus([(127, 155), (127, 230)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(300, 215), (300, 230)], arrow="end", slash=True, bus_width="33x64")

    c.draw_block(55, 300, 320, 35, "128-bit Carry-Propagate Final Adder (CPA)", font_size=7.2)
    c.draw_manhattan_bus([(215, 285), (215, 300)], arrow="end", slash=True, bus_width="128")

    c.draw_terminal_block(55, 350, 320, 35, "MUL Result Station", subtitle="MUL / MULH / MULHU / MULHSU [63:0]", direction="out", font_size=7.0)
    c.draw_manhattan_bus([(215, 335), (215, 350)], arrow="end")

    # Right Half: Restoring Divider (Ample 35px clearance below title)
    c.draw_subsystem_boundary(415, 85, 375, 335, label="64-Bit Restoring Divider (`rv_divider.v`)")
    c.draw_terminal_block(430, 115, 155, 40, "Dividend (RS1)", subtitle="64-bit Shift Register", direction="in", font_size=7.0)
    c.draw_terminal_block(615, 115, 160, 40, "Divisor (RS2)", subtitle="64-bit Register Latch", direction="in", font_size=7.0)

    c.draw_block(430, 170, 345, 45, "65-bit Restoring Subtractor Array\n`Remainder = Remainder - Divisor`\nSign Bit Restores Previous Remainder on Negative Result", font_size=6.8)
    c.draw_manhattan_bus([(507, 155), (507, 170)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(695, 155), (695, 170)], arrow="end", slash=True, bus_width="64")

    c.draw_block(430, 230, 190, 50, "64-Cycle Execution FSM\nState: IDLE -> CALC -> DONE\nQuotient Bit Accumulator", font_size=6.8)
    c.draw_block(635, 230, 140, 50, "Division by Zero\n& Overflow Trap Logic\nIEEE 754-Aligned", font_size=6.8)

    c.draw_block(430, 295, 345, 35, "Quotient / Remainder Output Register (DIV, DIVU, REM, REMU)", font_size=7.2)
    c.draw_manhattan_bus([(525, 280), (525, 295)], arrow="end", slash=True, bus_width="64")

    c.draw_terminal_block(430, 345, 345, 35, "DIV Result & Handshake Station", subtitle="DIV, DIVU, REM, REMU & Unstall Strobe", direction="out", font_size=7.0)
    c.draw_manhattan_bus([(602, 330), (602, 345)], arrow="end")

    notes = [
        ("A", "Multiplier latency is 3 cycles fully pipelined with single-cycle throughput for back-to-back multiplies."),
        ("B", "Division is multi-cycle (64 cycles); early termination occurs in cycle 1 on divisor == 0 returning quotient = -1.")
    ]
    c.draw_footnotes(35, 455, notes)

    out_path = os.path.join(out_dir, "fig_03_05_mult_div_datapath.svg")
    c.save(out_path)
    return out_path

def gen_fig_03_06(out_dir):
    c = CadCanvas(840, 500, title="Figure 5-3: 3-Level Operand Forwarding & Hazard Resolution Network")

    c.text(25, 22, "SMVDU TITAN-X Application Core", font_size=10, font_weight="bold", text_anchor="start")
    c.text(815, 22, "Hazard Unit Microarchitecture (`rv_core_top.v:295-310`)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 815, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 5-3. Three-Level Bypass Multiplexing Topology, Load-Use Stall, and Flush Arbitration (Texas Instruments Standard)", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    c.draw_subsystem_boundary(30, 55, 780, 380, label="Hazard Resolution & Forwarding Network (`rv_core_top.v:295-310`, `rv_decode.v`)")

    # Pipeline Stage Registers
    p_stages = [
        ("IF/ID Register", "Instr [31:0], PC", 50, 115),
        ("ID/EX Register", "RS1, RS2, RD, Ctrl", 215, 115),
        ("EX/MEM Register", "ALU Result, RD, Ctrl", 380, 125),
        ("MEM/WB Register", "Mem Data, RD, Ctrl", 555, 125),
    ]

    for title, sub, x_pos, w_sz in p_stages:
        c.draw_block(x_pos, 75, w_sz, 45, title, subtitle=sub, fill="#f8fafc", font_size=7.2)

    # Central Comparator Matrix (Grounded to rv_core_top.v:295-310)
    c.draw_block(215, 160, 365, 95, "Hazard Detection & Forwarding Comparator Matrix (`rv_core_top.v`)\n\n"
                                  "1. EX Hazard: (EX/MEM.RegWrite && (EX/MEM.rd != 0) && (EX/MEM.rd == ID/EX.rs1))\n"
                                  "2. MEM Hazard: (MEM/WB.RegWrite && (MEM/WB.rd != 0) && (MEM/WB.rd == ID/EX.rs1))\n"
                                  "3. Load-Use Stall: (ID/EX.MemRead && ((ID/EX.rd == IF/ID.rs1) || (ID/EX.rd == IF/ID.rs2)))", 
                 font_size=6.8)

    # Connections into Comparator
    c.draw_manhattan_bus([(107, 120), (107, 180), (215, 180)], arrow="end", label="IF/ID.rs1, rs2")
    c.draw_manhattan_bus([(272, 120), (272, 160)], arrow="end", label="ID/EX.rs1, rs2")
    c.draw_manhattan_bus([(442, 120), (442, 160)], arrow="end", label="EX/MEM.rd")
    c.draw_manhattan_bus([(617, 120), (617, 180), (580, 180)], arrow="end", label="MEM/WB.rd")

    # Decision blocks
    c.draw_block(50, 300, 135, 60, "Pipeline Stall FSM\n- Freeze PC Register\n- Freeze IF/ID Register\n- Insert ID/EX Bubble", font_size=7.2)
    c.draw_manhattan_bus([(285, 255), (285, 330), (185, 330)], arrow="end")
    c.text(235, 290, "LOAD_USE_STALL", font_size=6.8, font_weight="bold")

    c.draw_block(225, 300, 165, 60, "Branch Flush Logic\n- Flush IF/ID Register\n- Flush ID/EX Register\n- Update PC Target", font_size=7.2)
    c.draw_manhattan_bus([(345, 255), (345, 300)], arrow="end", label="BRANCH_MISPREDICT")

    c.draw_block(425, 300, 185, 60, "Forwarding Selectors\n- ForwardA [1:0] (RS1 Bypass)\n- ForwardB [1:0] (RS2 Bypass)\n00: RegFile | 10: EX | 01: MEM", font_size=7.2)
    c.draw_manhattan_bus([(485, 255), (485, 300)], arrow="end", label="FWD_A / FWD_B")

    c.draw_block(645, 300, 135, 60, "Execution Stage\nALU Operand Muxes\n(Trapezoid A & B)", fill="#ffffff", font_size=7.2)
    c.draw_manhattan_bus([(610, 330), (645, 330)], arrow="end", slash=True, bus_width="2")

    notes = [
        ("A", "Forwarding comparator accounts for double data hazards by giving priority to the most recent EX/MEM result over MEM/WB."),
        ("B", "During a load-use stall, both PC and IF/ID write enables are deasserted (held), while ID/EX synchronous clear is asserted.")
    ]
    c.draw_footnotes(35, 455, notes)

    out_path = os.path.join(out_dir, "fig_03_06_forwarding_hazard.svg")
    c.save(out_path)
    return out_path

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures")
    os.makedirs(out, exist_ok=True)
    gen_fig_03_01(out)
    gen_fig_03_02(out)
    gen_fig_03_03(out)
    gen_fig_03_04(out)
    gen_fig_03_05(out)
    gen_fig_03_06(out)
