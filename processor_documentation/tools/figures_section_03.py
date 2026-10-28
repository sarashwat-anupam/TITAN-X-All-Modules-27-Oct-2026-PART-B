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
    c = CadCanvas(840, 520, title="Figure 3-1: 5-Stage In-Order Pipeline Organization")

    c.text(25, 22, "SMVDU TITAN-X Application Core", font_size=10, font_weight="bold", text_anchor="start")
    c.text(815, 22, "Classic RISC 5-Stage In-Order Microarchitecture", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 815, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 3-1. Five-Stage Pipeline Organization with Synchronous Inter-Stage Registers and Bypass Paths", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # 5 Stages
    stages = [
        ("Instruction Fetch (IF)", 50, 130),
        ("Instruction Decode (ID)", 210, 130),
        ("Execute (EX)", 370, 130),
        ("Memory Access (MEM)", 530, 130),
        ("Write-Back (WB)", 690, 120),
    ]

    for title, sx, sw in stages:
        c.draw_subsystem_boundary(sx, 55, sw, 300, label=title)

    # Pipeline Registers
    preg_w, preg_h, preg_y = 20, 280, 65
    pregs = [("IF/ID", 185), ("ID/EX", 345), ("EX/MEM", 505), ("MEM/WB", 665)]

    for label, px in pregs:
        c.draw_block(px, preg_y, preg_w, preg_h, "", fill="#f1f5f9", stroke_width=1.5)
        for i, char in enumerate(label):
            c.text(px + preg_w/2, preg_y + 110 + i * 14, char, font_size=7.5, font_weight="bold")

    # IF Stage components
    c.draw_block(60, 85, 110, 36, "Program Counter\n(PC Register)", subtitle="64-bit Reset 0x1000", font_size=7.2)
    c.draw_block(60, 140, 110, 36, "PC + 4 Adder\nSequential Flow", font_size=7.2)
    c.draw_block(60, 195, 110, 45, "AXI4 Instruction\nFetch Interface\n(M0..M4: AR/R)", font_size=7.2)
    c.draw_block(60, 260, 110, 35, "Branch Target Buffer\n(BTB / BHT Predictor)", font_size=6.8)

    # ID Stage components
    c.draw_block(220, 85, 110, 40, "Instruction Register\n32-bit Latch", subtitle="Decode Formatter", font_size=7.2)
    c.draw_block(220, 140, 110, 75, "Register File (x0..x31)\n32 x 64-bit Integer\nDual Read Ports\nSingle Write Port", font_size=6.8)
    c.draw_block(220, 230, 110, 35, "Immediate Generator\nI, S, B, U, J Types", font_size=6.8)
    c.draw_block(220, 280, 110, 35, "Control Word FSM\nALUOp / Mem / Branch", font_size=6.8)

    # EX Stage components
    c.draw_trapezoid_mux(380, 100, 25, 45, orientation="horizontal", label="A")
    c.draw_trapezoid_mux(380, 160, 25, 45, orientation="horizontal", label="B")
    c.draw_block(420, 90, 70, 65, "64-bit ALU\nADD, SUB, SLL\nSRL, SRA, LOG\nSLT, SLTU", font_size=6.8)
    c.draw_block(420, 170, 70, 50, "Radix-4 Mult\n& Restoring Div\n(M-Extension)", font_size=6.8)
    c.draw_block(380, 235, 110, 35, "Branch Condition\nEvaluator (BEQ/BNE/BLT)", font_size=6.8)
    c.draw_block(380, 285, 110, 35, "PMA / PMP Checker\nAddress Validator", font_size=6.8)

    # MEM Stage components
    c.draw_block(540, 95, 110, 65, "Data Memory Unit\nAXI4 Master (M5..M9)\nLoad/Store Controller\nByte, Half, Word, Double", font_size=6.8)
    c.draw_block(540, 180, 110, 45, "Sv39 Virtual MMU\n64-Entry TLB / PTW\nPhysical Addr Gen", font_size=6.8)
    c.draw_block(540, 245, 110, 45, "Exception Detector\nLoad/Store Misalign\nPage Faults", font_size=6.8)

    # WB Stage components
    c.draw_trapezoid_mux(705, 110, 25, 60, orientation="horizontal", label="WB")
    c.draw_block(745, 105, 60, 70, "Write-Back\nCommit\nUnit\n(Rd, Data)", font_size=6.8)
    c.draw_block(705, 195, 95, 45, "CSR Register File\n(Zicsr M/S Modes)\nInterrupt Commit", font_size=6.8)

    # Forwarding & Hazard Unit
    c.draw_block(210, 370, 450, 40, "Hazard Detection & 3-Level Operand Forwarding Unit (`rv_hazard.v`)", 
                 subtitle="Load-Use Stall Logic | Branch Flush | EX->EX, MEM->EX, WB->EX Bypass Multiplexers", font_size=7.5)

    # Connecting Buses
    c.draw_manhattan_bus([(170, 103), (185, 103)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(205, 103), (220, 103)], arrow="end", slash=True, bus_width="32")
    c.draw_manhattan_bus([(330, 120), (345, 120)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(330, 160), (345, 160)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(365, 120), (380, 120)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(365, 160), (380, 160)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(490, 120), (505, 120)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(525, 120), (540, 120)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(650, 120), (665, 120)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(685, 120), (705, 120)], arrow="end", slash=True, bus_width="64")

    # Write-back loop
    c.draw_manhattan_bus([(775, 175), (775, 430), (160, 430), (160, 180), (220, 180)], 
                         arrow="end", slash=True, bus_width="64", label="WB Data & Rd Address")

    # Hazard & Forwarding control links
    c.draw_manhattan_bus([(380, 370), (380, 210)], arrow="end", label="Fwd Select")
    c.draw_manhattan_bus([(355, 370), (355, 345)], arrow="end", label="Stall/Flush")
    c.draw_manhattan_bus([(195, 370), (195, 345)], arrow="end", label="IF/ID Flush")

    notes = [
        ("A", "The pipeline resolves branch outcomes in the EX stage, incurring a 2-cycle penalty on mispredicted branches."),
        ("B", "Load-use data hazards introduce a mandatory 1-cycle pipeline bubble enforced by the hazard detection unit."),
        ("C", "Full 3-level operand forwarding eliminates stalls for all consecutive ALU-to-ALU instructions.")
    ]
    c.draw_footnotes(35, 460, notes)

    out_path = os.path.join(out_dir, "fig_03_01_pipeline_5stage.svg")
    c.save(out_path)
    return out_path

def gen_fig_03_02(out_dir):
    c = CadCanvas(800, 480, title="Figure 3-2: Instruction Fetch Pipeline & Branch Prediction")

    c.text(25, 22, "SMVDU TITAN-X Application Core", font_size=10, font_weight="bold", text_anchor="start")
    c.text(775, 22, "Instruction Fetch Unit (`rv_fetch.v`)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 775, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 3-2. Instruction Fetch Pipeline, PC Redirection Matrix, and AXI4-AR Channel Interface", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    c.draw_subsystem_boundary(35, 55, 730, 360, label="Instruction Fetch Subsystem Architecture (`rv_fetch.v`)")

    # PC Mux
    c.draw_trapezoid_mux(55, 120, 35, 110, orientation="horizontal", label="PC\nMUX")

    inputs = [
        ("PC + 4 (Sequential)", 135),
        ("Branch Target (EX)", 160),
        ("JAL / JALR Target", 185),
        ("Trap Vector (MTVEC)", 210),
    ]
    for lbl, y_pos in inputs:
        c.draw_manhattan_bus([(40, y_pos), (55, y_pos)], arrow="none")
        c.text(35, y_pos, lbl, font_size=6.8, text_anchor="end")

    # PC Register
    c.draw_block(120, 150, 95, 50, "PC Register\n(64-bit)\nReset: 0x1000", font_size=7.2)
    c.draw_manhattan_bus([(90, 175), (120, 175)], arrow="end", slash=True, bus_width="64")

    # PC + 4 Adder
    c.draw_block(120, 70, 95, 40, "Sequential Adder\n(+4 Bytes)", font_size=7.2)
    c.draw_manhattan_bus([(167, 150), (167, 110)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(120, 90), (45, 90), (45, 135), (55, 135)], arrow="end", slash=True, bus_width="64")

    # Branch Target Buffer & Branch History Table
    c.draw_block(260, 70, 160, 65, "Branch Target Buffer (BTB)\n64-Entry Direct Mapped\nTag, Target PC, Valid Bit", font_size=7.0)
    c.draw_block(260, 150, 160, 50, "Branch History Table (BHT)\n2-Bit Saturating Counters\nDynamic Direction FSM", font_size=7.0)
    c.draw_manhattan_bus([(215, 175), (260, 175)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(215, 102), (260, 102)], arrow="end", slash=True, bus_width="64")

    # AXI4 Instruction Master Interface
    c.draw_block(465, 120, 155, 110, "AXI4 Instruction Fetch Master\nInterface Unit (`rv_fetch.v`)\n- ARADDR [39:0] Address Gen\n- ARLEN = 0 (Single Beat 32b)\n- ARVALID / ARREADY Handshake\n- RDATA [31:0] Latch & Parity", font_size=6.8)
    c.draw_manhattan_bus([(350, 175), (465, 175)], arrow="end", slash=True, bus_width="40", label="ARADDR")

    # Off-chip AXI4 Channel Output Stubs
    c.draw_pin_stub(620, 150, length=40, direction="right", label="ARADDR[39:0]", bus_width="40")
    c.draw_pin_stub(620, 175, length=40, direction="right", label="ARVALID / ARREADY")
    c.draw_pin_stub(620, 200, length=40, direction="left", label="RDATA[31:0] / RVALID", bus_width="32")

    # Instruction Alignment Buffer
    c.draw_block(465, 260, 155, 60, "Instruction Alignment\n& 32-bit Fetch Buffer\nValid, Misaligned Fault", font_size=7.2)
    c.draw_manhattan_bus([(542, 230), (542, 260)], arrow="end", slash=True, bus_width="32")

    # Output to IF/ID Pipeline Register
    c.draw_block(660, 260, 85, 60, "IF/ID\nPipeline Reg\n(Instr [31:0],\nPC [63:0])", fill="#f1f5f9", font_size=7.2)
    c.draw_manhattan_bus([(620, 290), (660, 290)], arrow="end", slash=True, bus_width="32")

    notes = [
        ("A", "The fetch unit enforces 32-bit aligned accesses; unaligned instruction fetch traps trigger `MCAUSE = 0x0`."),
        ("B", "BTB hits redirect the PC in the next clock cycle with 0-bubble penalty when correctly predicted taken.")
    ]
    c.draw_footnotes(35, 435, notes)

    out_path = os.path.join(out_dir, "fig_03_02_fetch_pipeline.svg")
    c.save(out_path)
    return out_path

def gen_fig_03_03(out_dir):
    c = CadCanvas(820, 500, title="Figure 3-3: Instruction Decode & Dual-Bank Register File")

    c.text(25, 22, "SMVDU TITAN-X Application Core", font_size=10, font_weight="bold", text_anchor="start")
    c.text(795, 22, "Instruction Decode & RegFile (`rv_decode.v`)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 795, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 3-3. Instruction Decode, Dual-Bank Integer Register File, and Immediate Extraction", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    c.draw_subsystem_boundary(30, 55, 760, 380, label="Instruction Decode & Register File Architecture (`rv_decode.v`)")

    # Instruction Latch
    c.draw_block(45, 90, 115, 60, "Instruction Latch\nINSTR [31:0]\n(from IF/ID)", font_size=7.2)

    # Subdivided Register File (TI Figure 2-1 Style)
    c.draw_subdivided_regfile(210, 80, 210, 140, 
                              "Register File Bank A (Even Regs)", 
                              "Register File Bank B (Odd Regs)",
                              "Even: x0, x2, x4, ... x30\nDual Read Port A (64-bit)", 
                              "Odd: x1, x3, x5, ... x31\nDual Read Port B (64-bit)")

    # RS1 and RS2 Address Lines into RegFile
    c.draw_manhattan_bus([(160, 105), (210, 105)], arrow="end", slash=True, bus_width="5", label="RS1[4:0]")
    c.draw_manhattan_bus([(160, 135), (210, 135)], arrow="end", slash=True, bus_width="5", label="RS2[4:0]")

    # Write Port RD
    c.draw_manhattan_bus([(45, 260), (315, 260), (315, 220)], arrow="end", slash=True, bus_width="5", label="RD[4:0]")
    c.draw_manhattan_bus([(45, 290), (345, 290), (345, 220)], arrow="end", slash=True, bus_width="64", label="WB Data[63:0]")

    # Immediate Extractor Block
    c.draw_block(45, 175, 115, 65, "Immediate\nGenerator\n- I-Type (Imm[11:0])\n- S-Type (Store)\n- B-Type (Branch)\n- U/J-Type (LUI/JAL)", font_size=6.8)
    c.draw_manhattan_bus([(102, 150), (102, 175)], arrow="end", slash=True, bus_width="32")

    # Control Decoder Block
    c.draw_block(480, 80, 140, 140, "Control Word\nDecoder (`rv_decode.v`)\n- ALU Control [4:0]\n- Branch Type [2:0]\n- MemRead / MemWrite\n- RegWrite Enable\n- ALUSrcA / ALUSrcB\n- MemToReg Mux Select\n- Privilege Mode Check", font_size=6.8)
    c.draw_manhattan_bus([(160, 95), (185, 95), (185, 65), (550, 65), (550, 80)], arrow="end", slash=True, bus_width="7", label="OPCODE[6:0]")

    # Hazard Detection Block
    c.draw_block(480, 245, 140, 65, "Hazard Detection\nUnit (`rv_hazard.v`)\n- Load-Use Detect\n- Control Hazard Flush\n- Multi-Cycle Stall", font_size=6.8)

    # Outputs to ID/EX Pipeline Register
    c.draw_block(670, 80, 100, 230, "ID/EX Pipeline Register\n\nRS1 Data [63:0]\nRS2 Data [63:0]\nImmediate [63:0]\nPC [63:0]\nRD Addr [4:0]\nControl Vector [24:0]", fill="#f1f5f9", font_size=6.8)
    
    c.draw_manhattan_bus([(420, 115), (670, 115)], arrow="end", slash=True, bus_width="64", label="RS1_DATA")
    c.draw_manhattan_bus([(420, 185), (670, 185)], arrow="end", slash=True, bus_width="64", label="RS2_DATA")
    c.draw_manhattan_bus([(160, 210), (450, 210), (450, 215), (670, 215)], arrow="end", slash=True, bus_width="64", label="IMM_DATA")

    notes = [
        ("A", "Register x0 is hardwired to 64'h0; writes to x0 are discarded without raising exceptions."),
        ("B", "Register file supports asynchronous dual-port read and synchronous single-port write with internal bypass.")
    ]
    c.draw_footnotes(35, 455, notes)

    out_path = os.path.join(out_dir, "fig_03_03_decode_regfile.svg")
    c.save(out_path)
    return out_path

def gen_fig_03_04(out_dir):
    c = CadCanvas(840, 560, title="Figure 3-4: 64-bit Integer ALU & Execution Datapath")

    c.text(25, 22, "SMVDU TITAN-X Application Core", font_size=10, font_weight="bold", text_anchor="start")
    c.text(815, 22, "Execution Datapath (TI TMS320C6454 Fig 2-1 Standard)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 815, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 3-4. 64-Bit Integer ALU Datapath, Trapezoidal Operand Selectors, and Sub-Execution Units", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    # Outer Execution Stage Boundary (Shifted for ample breathing room)
    c.draw_subsystem_boundary(25, 55, 790, 430, label="Execute Stage Architecture (`rv_execute.v`, `rv_alu.v`)")

    # Operand A Trapezoid Multiplexer (Moved to x=175)
    c.draw_trapezoid_mux(175, 90, 45, 120, orientation="horizontal", label="MUX\nA")
    inputs_a = [
        ("RS1 Data [63:0]", 105),
        ("EX/MEM Bypass [63:0]", 130),
        ("MEM/WB Bypass [63:0]", 155),
        ("Current PC [63:0]", 180),
    ]
    for lbl, y_pos in inputs_a:
        c.draw_manhattan_bus([(40, y_pos), (175, y_pos)], arrow="none", slash=False)
        c.text(168, y_pos - 6, lbl, font_size=6.8, text_anchor="end")

    # Operand B Trapezoid Multiplexer (Moved to x=175)
    c.draw_trapezoid_mux(175, 250, 45, 120, orientation="horizontal", label="MUX\nB")
    inputs_b = [
        ("RS2 Data [63:0]", 265),
        ("EX/MEM Bypass [63:0]", 290),
        ("MEM/WB Bypass [63:0]", 315),
        ("Immediate [63:0]", 340),
    ]
    for lbl, y_pos in inputs_b:
        c.draw_manhattan_bus([(40, y_pos), (175, y_pos)], arrow="none", slash=False)
        c.text(168, y_pos - 6, lbl, font_size=6.8, text_anchor="end")

    # Operand Distribution Buses
    c.draw_manhattan_bus([(220, 150), (285, 150)], arrow="none", slash=True, bus_width="64", label="OP_A [63:0]")
    c.draw_manhattan_bus([(220, 310), (285, 310)], arrow="none", slash=True, bus_width="64", label="OP_B [63:0]")

    # Four Sub-Execution Units (TI Figure 2-1 Style Stack: .ADD, .SFT, .LOG, .CMP)
    units = [
        (".ADD / .SUB Unit", "64-bit Parallel Prefix Adder\nSigned / Unsigned Addition\nWord Ops (ADDW, SUBW)", 80, 55),
        (".SFT Unit (Shifter)", "64-bit Barrel Shifter\nSLL, SRL, SRA (Logical/Arith)\nWord Shifts (SLLW, SRLW, SRAW)", 150, 55),
        (".LOG Unit (Bitwise)", "Boolean Logic Core\nAND, OR, XOR, ANDN, ORN\nBit Manipulation Extensions", 220, 55),
        (".CMP Unit (Compare)", "Set-Less-Than Evaluator\nSLT (Signed), SLTU (Unsigned)\nBranch Condition Zero/Sign Flags", 290, 55),
    ]

    for title, sub, y_pos, h_sz in units:
        c.draw_block(285, y_pos, 220, h_sz, title, subtitle=sub, font_size=7.2)
        c.draw_manhattan_bus([(255, 150), (255, y_pos + 18), (285, y_pos + 18)], arrow="end")
        c.draw_manhattan_bus([(270, 310), (270, y_pos + 36), (285, y_pos + 36)], arrow="end")

    # Sub-unit output lines routing to Result Trapezoid Multiplexer
    c.draw_trapezoid_mux(560, 110, 45, 190, orientation="horizontal", label="RES\nMUX")
    for idx, (_, _, y_pos, _) in enumerate(units):
        c.draw_manhattan_bus([(505, y_pos + 27), (560, 130 + idx * 45)], arrow="none", slash=False)

    # Result Output to EX/MEM Register
    c.draw_block(670, 160, 125, 90, "EX/MEM\nPipeline Register\n\nALU Result [63:0]\nRS2 Store Data [63:0]\nRD Target [4:0]\nBranch Taken Flag", fill="#f1f5f9", font_size=7.2)
    c.draw_manhattan_bus([(605, 205), (670, 205)], arrow="end", slash=True, bus_width="64", label="ALU_OUT")

    # Load/Store Address Output Stub
    c.draw_manhattan_bus([(505, 107), (640, 107), (640, 75), (670, 75)], arrow="end", slash=True, bus_width="40", label="MEM_ADDR [39:0]")

    # Branch Condition Block
    c.draw_block(285, 365, 220, 45, "Branch & Zero Condition Logic\n- Zero Flag: `(ALU_OUT == 0)`\n- Sign Flag: `ALU_OUT[63]`\n- Overflow: `V Flag`", font_size=6.8)
    c.draw_manhattan_bus([(505, 387), (670, 387)], arrow="end", label="BRANCH_TAKEN")

    notes = [
        ("A", "Word operations (ADDW, SUBW, SLLW, SRLW, SRAW) truncate operands to 32 bits and sign-extend the 32-bit result to 64 bits."),
        ("B", "ALU output directly feeds EX/MEM bypass paths (`1x`) and MEM/WB bypass paths (`2x`) with zero stall penalty.")
    ]
    c.draw_footnotes(35, 500, notes)

    out_path = os.path.join(out_dir, "fig_03_04_alu_datapath.svg")
    c.save(out_path)
    return out_path

def gen_fig_03_05(out_dir):
    c = CadCanvas(820, 500, title="Figure 3-5: Radix-4 Multiplier & Restoring Divider Datapath")

    c.text(25, 22, "SMVDU TITAN-X Application Core", font_size=10, font_weight="bold", text_anchor="start")
    c.text(795, 22, "M-Extension Execution Subsystems", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 795, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 3-5. Radix-4 Booth Multiplier Tree and 64-Cycle Restoring Divider Architecture", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    c.draw_subsystem_boundary(30, 55, 760, 380, label="Multiplication & Division Acceleration Complex (`rv_multiplier.v`, `rv_divider.v`)")

    # Left Half: Radix-4 Multiplier
    c.draw_subsystem_boundary(45, 80, 340, 300, label="Radix-4 Booth Multiplier (`rv_multiplier.v`)")
    c.draw_block(60, 105, 140, 40, "Multiplicand (RS1)\n64-bit Data Latch", font_size=7.2)
    c.draw_block(220, 105, 145, 40, "Multiplier (RS2)\n64-bit Data Latch", font_size=7.2)

    c.draw_block(220, 160, 145, 45, "Radix-4 Booth Recoder\n33 Partial Product Gen\n{-2X, -X, 0, +X, +2X}", font_size=6.8)
    c.draw_manhattan_bus([(292, 145), (292, 160)], arrow="end")

    c.draw_block(60, 220, 305, 55, "Wallace Tree Reduction Array (Carry-Save Form)\n4:2 Compressors & 3:2 Full Adders (4 Reduction Levels)\nProduces 128-bit Sum and Carry Vectors", font_size=6.8)
    c.draw_manhattan_bus([(130, 145), (130, 220)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(292, 205), (292, 220)], arrow="end", slash=True, bus_width="33x64")

    c.draw_block(60, 290, 305, 35, "128-bit Carry-Propagate Final Adder (CPA)", font_size=7.2)
    c.draw_manhattan_bus([(212, 275), (212, 290)], arrow="end", slash=True, bus_width="128")

    c.draw_trapezoid_mux(140, 335, 35, 30, orientation="horizontal", label="H/L")
    c.draw_manhattan_bus([(212, 325), (212, 350), (175, 350)], arrow="none")
    c.text(250, 350, "MUL / MULH / MULHU [63:0]", font_size=6.8, font_weight="bold")

    # Right Half: Restoring Divider
    c.draw_subsystem_boundary(415, 80, 355, 300, label="64-Bit Restoring Divider (`rv_divider.v`)")
    c.draw_block(430, 105, 150, 40, "Dividend (RS1)\n64-bit Shift Register", font_size=7.2)
    c.draw_block(605, 105, 150, 40, "Divisor (RS2)\n64-bit Register Latch", font_size=7.2)

    c.draw_block(430, 165, 325, 45, "65-bit Restoring Subtractor Array\n`Remainder = Remainder - Divisor`\nSign Bit Restores Previous Remainder on Negative Result", font_size=6.8)
    c.draw_manhattan_bus([(505, 145), (505, 165)], arrow="end", slash=True, bus_width="64")
    c.draw_manhattan_bus([(680, 145), (680, 165)], arrow="end", slash=True, bus_width="64")

    c.draw_block(430, 230, 180, 50, "64-Cycle Execution FSM\nState: IDLE -> CALC -> DONE\nQuotient Bit Accumulator", font_size=6.8)
    c.draw_block(630, 230, 125, 50, "Division by Zero\n& Overflow Trap Logic\nIEEE 754-Aligned", font_size=6.8)

    c.draw_block(430, 300, 325, 35, "Quotient / Remainder Output Register (DIV, DIVU, REM, REMU)", font_size=7.2)
    c.draw_manhattan_bus([(520, 280), (520, 300)], arrow="end", slash=True, bus_width="64")

    c.draw_block(430, 345, 325, 24, "DIV Ready Handshake: Signals Pipeline Unstall after 64 Cycles", font_size=6.8)

    notes = [
        ("A", "Multiplier latency is 3 cycles fully pipelined with single-cycle throughput for back-to-back multiplies."),
        ("B", "Division is multi-cycle (64 cycles); early termination occurs in cycle 1 on divisor == 0 returning quotient = -1.")
    ]
    c.draw_footnotes(35, 450, notes)

    out_path = os.path.join(out_dir, "fig_03_05_mult_div_datapath.svg")
    c.save(out_path)
    return out_path

def gen_fig_03_06(out_dir):
    c = CadCanvas(820, 500, title="Figure 3-6: 3-Level Operand Forwarding & Hazard Resolution Network")

    c.text(25, 22, "SMVDU TITAN-X Application Core", font_size=10, font_weight="bold", text_anchor="start")
    c.text(795, 22, "Hazard Unit Microarchitecture (`rv_hazard.v`)", font_size=9, font_weight="bold", text_anchor="end")
    c.line(25, 30, 795, 30, stroke_width=1.0)
    c.text(25, 44, "Figure 3-6. Three-Level Bypass Multiplexing Topology, Load-Use Stall, and Flush Arbitration", 
           font_size=8.0, font_weight="bold", text_anchor="start")

    c.draw_subsystem_boundary(30, 55, 760, 380, label="Hazard Resolution & Forwarding Network (`rv_hazard.v`)")

    # Pipeline Stage Registers
    p_stages = [
        ("IF/ID Register", "Instr [31:0], PC", 50, 110),
        ("ID/EX Register", "RS1, RS2, RD, Ctrl", 210, 110),
        ("EX/MEM Register", "ALU Result, RD, Ctrl", 370, 120),
        ("MEM/WB Register", "Mem Data, RD, Ctrl", 540, 120),
    ]

    for title, sub, x_pos, w_sz in p_stages:
        c.draw_block(x_pos, 75, w_sz, 45, title, subtitle=sub, fill="#f8fafc", font_size=7.2)

    # Central Comparator Matrix
    c.draw_block(210, 160, 360, 95, "Hazard Detection & Forwarding Comparator Matrix (`rv_hazard.v`)\n\n"
                                  "1. EX Hazard: (EX/MEM.RegWrite && (EX/MEM.rd != 0) && (EX/MEM.rd == ID/EX.rs1))\n"
                                  "2. MEM Hazard: (MEM/WB.RegWrite && (MEM/WB.rd != 0) && (MEM/WB.rd == ID/EX.rs1))\n"
                                  "3. Load-Use Stall: (ID/EX.MemRead && ((ID/EX.rd == IF/ID.rs1) || (ID/EX.rd == IF/ID.rs2)))", 
                 font_size=6.8)

    # Connections into Comparator
    c.draw_manhattan_bus([(105, 120), (105, 180), (210, 180)], arrow="end", label="IF/ID.rs1, rs2")
    c.draw_manhattan_bus([(265, 120), (265, 160)], arrow="end", label="ID/EX.rs1, rs2")
    c.draw_manhattan_bus([(430, 120), (430, 160)], arrow="end", label="EX/MEM.rd")
    c.draw_manhattan_bus([(600, 120), (600, 180), (570, 180)], arrow="end", label="MEM/WB.rd")

    # Decision blocks
    c.draw_block(50, 300, 130, 60, "Pipeline Stall FSM\n- Freeze PC Register\n- Freeze IF/ID Register\n- Insert ID/EX Bubble", font_size=7.2)
    c.draw_manhattan_bus([(280, 255), (280, 330), (180, 330)], arrow="end")
    c.text(230, 290, "LOAD_USE_STALL", font_size=6.8, font_weight="bold")

    c.draw_block(220, 300, 160, 60, "Branch Flush Logic\n- Flush IF/ID Register\n- Flush ID/EX Register\n- Update PC Target", font_size=7.2)
    c.draw_manhattan_bus([(340, 255), (340, 300)], arrow="end", label="BRANCH_MISPREDICT")

    c.draw_block(420, 300, 180, 60, "Forwarding Selectors\n- ForwardA [1:0] (RS1 Bypass)\n- ForwardB [1:0] (RS2 Bypass)\n00: RegFile | 10: EX | 01: MEM", font_size=7.2)
    c.draw_manhattan_bus([(480, 255), (480, 300)], arrow="end", label="FWD_A / FWD_B")

    c.draw_block(640, 300, 130, 60, "Execution Stage\nALU Operand Muxes\n(Trapezoid A & B)", fill="#ffffff", font_size=7.2)
    c.draw_manhattan_bus([(600, 330), (640, 330)], arrow="end", slash=True, bus_width="2")

    notes = [
        ("A", "Forwarding comparator accounts for double data hazards by giving priority to the most recent EX/MEM result over MEM/WB."),
        ("B", "During a load-use stall, both PC and IF/ID write enables are deasserted (held), while ID/EX synchronous clear is asserted.")
    ]
    c.draw_footnotes(35, 450, notes)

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
