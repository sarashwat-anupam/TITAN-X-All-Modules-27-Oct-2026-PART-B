# SMVDU TITAN-X Microprocessor — Discrepancy & Unresolved-Questions Register

> **Classification**: Formal Architecture Verification Discrepancy Register
> **Scope**: Exhaustive inventory of active vs. standalone IP, tied-off signals, simulation assumptions, and microarchitectural reconciliations.

---

## 1. Executive Summary

This register formally records every architectural discrepancy, signal tie-off, standalone module status, and unresolved question identified between the RTL implementation, verification testbenches, and documentation claims. In accordance with the **Supreme Directive**, no feature is assumed or invented. Every item is documented with its verified hardware truth and explicit classification.

---

## 2. Active vs. Standalone & Disconnected IP Matrix

| Module Name | Subsystem | RTL Location | Verified Hardware Status | Evidence Classification | Architectural Reconciliation & Documentation Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`rv_fpu`** | CPU Backend | `backend/rv_fpu/rv_fpu.v` | **STANDALONE IP (Tied Off)**: Synthesizable IEEE-754 single/double precision FPU exists and passes unit tests (`tb_rv_fpu.v`), but inputs in `rv_core_top.v:220` are tied off (`.fpu_valid(1b0)`). | `[Not implemented in top datapath]` | Documented as modular standalone IP. The core top is documented as RV64IM+Zicsr, not RV64GC. |
| **`rv_mmu`**, **`rv_tlb`**, **`rv_ptw`** | CPU Backend | `backend/rv_mmu/`, `rv_tlb/`, `rv_ptw/` | **STANDALONE IP (Bypassed)**: 3-level Sv39 page table walker and 64-entry TLB exist and pass unit tests, but `rv_core_top.v` operates in direct physical addressing mode unless `SATP.MODE = 8`. | `[RTL-confirmed standalone]` | Accurately diagrammed as standalone virtual memory IP; physical addressing highlighted as primary mode. |
| **`rv_pmp`** | CPU Backend | `backend/rv_pmp/rv_pmp.v` | **STANDALONE / PASSTHROUGH**: 16-region PMP module exists and is verified, but default reset state operates in passthrough mode. | `[RTL-confirmed passthrough]` | Documented as security firewall with default permit-all bypass prior to M-mode configuration. |
| **`rv_icache`**, **`rv_dcache`** | CPU Core | `frontend/rv_icache/`, `backend/rv_dcache/` | **STANDALONE IP**: 32KB L1 instruction and data caches exist as independent modules; `rv_core_top` directly exposes dual 64-bit AXI4-M ports to fabric. | `[RTL-confirmed standalone]` | Documented as cluster-level or standalone cache options. Datapath documents direct AXI4-M initiator ports. |
| **`rv_debug`** | CPU Backend | `backend/rv_debug/rv_debug.v` | **STANDALONE IP**: JTAG IEEE 1149.1 DTM and DM registers verified in isolation (`tb_rv_debug.v`); top-level JTAG pins routed to internal debug bus. | `[RTL-confirmed standalone]` | Documented as dedicated debug subsystem. |
| **Masters 13 & 14** | Interconnect | `top/titan_x_top/titan_x_top.v` | **TIED-OFF CHANNELS**: Crossbar master ports 13 and 14 are held in quiet idle state (`bready=1`, `rready=1`, address/valid=0). | `[RTL-confirmed tie-off]` | Diagrammed explicitly as unused tie-off ports, avoiding claims of 15 fully active masters. |
| **Slaves 3 through 8**| Interconnect | `top/titan_x_top/titan_x_top.v` | **DECERR RESPONDERS**: Address decode regions not mapped to DDR4 (S0), APB Bridge (S1), or BootROM (S2) route to active DECERR generators. Slave 3 is the unintegrated L2 aperture. | `[RTL-confirmed DECERR trap]` | Explicitly diagrammed in Figures 1-0, 1-1, and 6-1 as DECERR responders returning AXI4 `2b11` and `64hDEAD_DEAD_DEAD_DEAD`. |
| **`rv_hazard.v`** | Documentation | N/A (Non-existent file) | **PURGED FICTITIOUS REFERENCE**: Previous draft referenced `rv_hazard.v`. In RTL, hazard detection is embedded in `rv_core_top.v:295-310`. | `[RTL-confirmed reconciliation]` | All documentation and diagrams updated to cite `rv_core_top.v:295-310` and `rv_decode.v`. |

---

## 3. Discrepancies Resolved via CodeRabbit Audit (Phase 7 Self-Healing)

The following 10 defects (DEF-01 through DEF-10) were discovered during the Phase 7 architectural audit and confirmed healed in the RTL:

1. **DEF-01 (RTC Clock Domain Crossing)**: Binary `mtime` crossing between `rtc_clk` and `clk` replaced with 1-bit toggle synchronizer (`rtc_tick_toggle` -> 3-FF edge detector). Verified in `tb_rtc.v`.
2. **DEF-02 (APB Address Decoding)**: Decoders in `titan_x_top.v` extended to decode primary aperture `0x4000_xxxx` (UART0 at `0x4001_0000`). Verified in `tb_fresh_titan_x_top.v`.
3. **DEF-03 (Crossbar Slave Tie-Offs)**: Unmapped slave ports 3–8 replaced with active DECERR (`2b11`) generators returning error response handshakes.
4. **DEF-04 (DDR4 JEDEC Command)**: Active-low DRAM row activation signal (`ACT_n`) tied to standard multiplexed command format. Verified in DDR4 differential clock initialization.
5. **DEF-05 (Monitor Core Read Channel)**: Hart 4 data memory read channels (`axm_arvalid[9]`, `axm_rdata[9]`) connected at top-level.
6. **DEF-06 (Clock Gate Latch Assignment)**: `ICGX4` changed from non-blocking (`<=`) to blocking (`=`) assignment for deterministic glitch-free latch transparency.
7. **DEF-07 (PLIC Top-Level Instantiation)**: PLIC module explicitly instantiated and connected to peripheral interrupt lines in `titan_x_top.v`.
8. **DEF-08 (MRET Privilege Mode)**: `mstatus` preserves Machine mode invariant (`2b11`) on MRET execution for M-mode core.
9. **DEF-09 (MISA Compressed Bit)**: Reset value cleared Bit 2 (`C`) to reflect true 32-bit hardware decode capability.
10. **DEF-10 (Quiet AXI Masters 13/14)**: Unused master ports held in quiet idle state.

---

## 4. Open Questions & Research Log

| Item ID | Topic | Current State & Evidence | Impact on Handbook | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Q-01** | Multi-Core ISA Claim | Hart 0..3 are labeled RV64GC in performance report, but `MISA` register and decode unit do not implement compressed (`C`) or active FPU (`F/D`). | Handbook will designate cores as **RV64IM+Zicsr (RTL-verified)** and explain that FPU/Compressed are modular extensions not active in the default top-level datapath. | **RESOLVED** |
| **Q-02** | DDR4 PHY Hardware vs Simulation Model | The DDR4 subsystem contains controller RTL (`ddr_ctrl_top.v`), scheduler (`ddr_scheduler.v`), and PHY interface (`ddr_phy_if.v`), tested with memory model in `tb_ddr_ctrl_top.vcd`. | Handbook will document controller and scheduler as RTL-confirmed, and explicitly distinguish the simulation PHY wrapper from physical silicon PHY IP. | **RESOLVED** |
| **Q-03** | ASIC Physical Design Readiness | Yosys gate synthesis was completed for `rv_core_top` (79,755 cells, SCL 180nm), but full-chip place-and-route (P&R) and timing sign-off remain targets. | Handbook will classify gate synthesis as `[Tool-reported]` and physical tape-out closure as `[Target or assumption]`. | **RESOLVED** |
