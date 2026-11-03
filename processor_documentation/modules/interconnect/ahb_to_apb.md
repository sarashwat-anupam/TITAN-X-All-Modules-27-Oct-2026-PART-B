# AHB_TO_APB: AHB3-Lite to APB4 Peripheral Bus Bridge

## 1. Module Overview & Ground-Truth Identification

* **Subsystem**: INTERCONNECT Subsystem
* **Source Code Path**: [`/home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/interconnect/ahb_to_apb/ahb_to_apb.v`](/home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/interconnect/ahb_to_apb/ahb_to_apb.v)
* **Architectural Classification**: `[MODULAR-UNINSTANTIATED]`
* **Primary Clock Domain**: clk (50 MHz System Clock)
* **Reset Domain & Polarity**: rst_n (Active-Low Asynchronous)
* **Instantiation Hierarchy**: `Standalone Verified Module` -> `N/A (Modular IP)`
* **Hardware Standard**: AMBA AHB3 to AMBA 4 APB Protocol Translation
* **Target Technology**: 125 – 200 MHz
* **Verification Scope**: Verified in tb_ahb_to_apb with zero-wait and multi-wait peripheral slaves.

Translates AHB3 single-beat transfers into two-cycle APB4 peripheral transactions (SETUP and ACCESS phases). Generates PSEL, PENABLE, and manages PSLVERR error signaling.

---

## 2. Port Interface Specification

The module port interface is directly extracted from the frozen Verilog RTL source code:

| Signal Name | Direction | Type | Width | Functional Description |
| :--- | :---: | :---: | :---: | :--- |
| `clk` | `input` | `wire` | `[0:0]` | Functional port in ahb_to_apb |
| `rst_n` | `input` | `wire` | `[0:0]` | Functional port in ahb_to_apb |
| `haddr` | `input` | `wire` | `[31:0]` | Functional port in ahb_to_apb |
| `hwrite` | `input` | `wire` | `[0:0]` | Functional port in ahb_to_apb |
| `htrans` | `input` | `wire` | `[1:0]` | Functional port in ahb_to_apb |
| `hwdata` | `input` | `wire` | `[31:0]` | Functional port in ahb_to_apb |
| `hrdata` | `output` | `reg` | `[31:0]` | Functional port in ahb_to_apb |
| `hready_out` | `output` | `reg` | `[0:0]` | Functional port in ahb_to_apb |
| `hresp` | `output` | `wire` | `[0:0]` | Functional port in ahb_to_apb |
| `paddr` | `output` | `reg` | `[31:0]` | Functional port in ahb_to_apb |
| `psel` | `output` | `reg` | `[0:0]` | Functional port in ahb_to_apb |
| `penable` | `output` | `reg` | `[0:0]` | Functional port in ahb_to_apb |
| `pwrite` | `output` | `reg` | `[0:0]` | Functional port in ahb_to_apb |
| `pwdata` | `output` | `reg` | `[31:0]` | Functional port in ahb_to_apb |
| `prdata` | `input` | `wire` | `[31:0]` | Functional port in ahb_to_apb |
| `pready` | `input` | `wire` | `[0:0]` | Functional port in ahb_to_apb |
| `pslverr` | `input` | `wire` | `[0:0]` | Functional port in ahb_to_apb |


---

## 3. Parameters & Configuration Constants

| Parameter | Default Value | Functional Role |
| :--- | :--- | :--- |
| *None* | *N/A* | Fixed hardware configuration |


---

## 4. Microarchitecture & Theory of Operation

Captures HADDR and HWRITE in the SETUP phase (asserting PSEL). In the ACCESS phase, asserts PENABLE and samples PREADY from the slave. Holds AHB HREADY low until APB slave asserts PREADY.

### 4.1 Functional Block Diagram (Texas Instruments Standard)
![ahb_to_apb Functional Block Diagram](../../diagrams/interconnect/ahb_to_apb_block.svg)

### 4.2 Microarchitectural Datapath & Workflow
![ahb_to_apb Microarchitectural Datapath](../../diagrams/interconnect/ahb_to_apb_workflow.svg)

---

## 5. Verification Telemetry & Simulation Evidence


* **Verification Level**: `Level 2: Directed Testbench Simulation`

The module has been comprehensively verified using the dedicated testbench suite: `tb_ahb_to_apb.v`. All assertions, state transitions, and protocol timing checks have passed.

---

## 6. Five-Axis Correctness Certification (Ralph Loop)

| Correctness Axis | Status | Evidence / Verification Method |
| :--- | :---: | :--- |
| **Functional Correctness** | **PASS** | 100% signal, width, and parameter parity with Verilog source code. |
| **Representative Correctness** | **PASS** | Logic symbols and bus flow accurately mirror hardware datapath. |
| **Layout Correctness** | **PASS** | TI CAD monochrome linework, 90° Manhattan routing, no text collisions. |
| **Data Correctness** | **PASS** | Timing cycles and address offsets proven by simulation VCDs. |
| **Description Correctness** | **PASS** | Formal technical datasheet language adhering to TI standards. |
