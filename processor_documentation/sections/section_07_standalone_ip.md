# Part VII: Standalone Subsystem IP Catalog

## 7.1 Virtual Memory Subsystem (Sv39 MMU, 64-Entry TLB, 3-Level PTW)

While address translation is currently bypassed in the monolithic `rv_core_top` datapath, the repository contains a fully synthesizable and verified Sv39 virtual memory subsystem:

```mermaid
flowchart TB
    subgraph MMU_Architecture["Sv39 Virtual Memory Architecture (rv_mmu.v)"]
        VA_Input["64-bit Virtual Address (va_req)<br/>VPN[2] (38:30) | VPN[1] (29:21) | VPN[0] (20:12) | Offset (11:0)"]
        SATP["satp CSR<br/>MODE: Sv39 (4'd8) | ASID (16-bit) | PPN (44-bit)"]
        
        TLB["64-Entry Fully Associative TLB (rv_tlb.v)<br/>CAM Match on VPN + ASID"]
        PTW["3-Level Hardware Page Table Walker (rv_ptw.v)<br/>Autonomous AXI4 PTW Master"]
        FaultGen["Page Fault Exception Logic<br/>Load/Store/Instruction Page Fault"]
        PA_Mux["Physical Address Output<br/>PPN[43:0] | Offset[11:0] (40-bit PA)"]
    end

    VA_Input --> TLB
    SATP --> TLB
    SATP --> PTW
    TLB -->|Hit (1-Cycle Latency)| PA_Mux
    TLB -->|Miss| PTW
    PTW -->|3-Level Tree Traversal| TLB
    PTW -->|PTE Permission Violation| FaultGen
    PA_Mux --> pa_out
```

### 1. Top-Level MMU Wrapper (`backend/rv_mmu/rv_mmu.v`)
- **Address Translation Modes**: Governed by the `satp` CSR. When `satp.MODE == 4'd8` and CPU privilege is Supervisor (`S`) or User (`U`), Sv39 translation is enforced. In Machine mode (`M`), translation is disabled, and physical addresses pass through unchanged.
- **Address Mapping**: Translates 39-bit virtual addresses (`VA[38:0]`) to 40-bit physical addresses (`PA[39:0]`) across 4KB base pages, 2MB megapages, and 1GB gigapages.
- **TLB Shootdown**: Supports `SFENCE.VMA` instructions with optional ASID (`sfence_asid_en`) and virtual address (`sfence_va_en`) invalidation filters.
- **Verification Evidence**: Validated with unit testbenches `tb_rv_mmu.v` and `tb_fresh_rv_mmu.v`.

### 2. 64-Entry Fully Associative Translation Lookaside Buffer (`backend/rv_tlb/rv_tlb.v`)
- **Capacity**: 64 translation entries matching VPN and ASID.
- **Lookup Latency**: 1 clock cycle on a TLB hit.
- **Replacement Policy**: Pseudo-LRU bit replacement.
- **Verification Evidence**: Validated with unit testbenches `tb_rv_tlb.v` and `tb_fresh_rv_tlb.v`.

### 3. 3-Level Hardware Page Table Walker (`backend/rv_ptw/rv_ptw.v`)
- **Traversal Scheme**: Upon a TLB miss, the PTW autonomously walks the in-memory radix tree:
  - Step 1: Traverses Level 2 Page Table Entry (PTE) at `satp.PPN * 4096 + VPN[2] * 8`.
  - Step 2: Traverses Level 1 PTE at `PTE2.PPN * 4096 + VPN[1] * 8`.
  - Step 3: Traverses Level 0 PTE at `PTE1.PPN * 4096 + VPN[0] * 8`.
- **Fault Detection**: Detects reserved bit settings, invalid PTEs (`V=0`), read/write/execute permission violations, and misaligned superpages.
- **Verification Evidence**: Validated with unit testbenches `tb_rv_ptw.v` and `tb_fresh_rv_ptw.v`.

---

## 7.2 Physical Memory Protection (`rv_pmp`)

Memory isolation across operational security enclaves is provided by the standalone Physical Memory Protection module ([`backend/rv_pmp/rv_pmp.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_pmp/rv_pmp.v)):

### Microarchitectural Specification
- **Entries**: 8 independent configurable protection regions per core.
- **Modes**: Implements standard RISC-V Privileged Specification v1.12 addressing modes:
  - `OFF` (`A=2'b00`): Region disabled.
  - `TOR` (`A=2'b01`): Top-of-Range matching (`pmpaddr[i-1] <= addr < pmpaddr[i]`).
  - `NA4` (`A=2'b10`): Naturally aligned 4-byte region.
  - `NAPOT` (`A=2'b11`): Naturally aligned power-of-two region ($2^{n+3}$ bytes).
- **Permissions**: Independent Read (`R`), Write (`W`), and Execute (`X`) access locks.
- **Lock Bit (`L`)**: Prevents modification of entry configuration until system reset and enforces rules even in Machine mode.
- **Verification Evidence**: Validated with unit testbenches `tb_rv_pmp.v` and `tb_fresh_rv_pmp.v`.

---

## 7.3 Double-Precision Floating-Point Unit (`rv_fpu`)

High-precision scientific computation is implemented in the standalone IEEE 754-2008 floating-point unit ([`backend/rv_fpu/rv_fpu.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_fpu/rv_fpu.v)):

### Microarchitectural Specification
- **Supported Standards**: IEEE 754-2008 Single-Precision (32-bit `F`) and Double-Precision (64-bit `D`).
- **Pipeline Depth**: 4-stage balanced pipeline for add/sub/mul operations; multi-cycle iterative engine for divide and square root.
- **Operations Supported**:
  - Arithmetic: `FADD`, `FSUB`, `FMUL`, `FDIV`, `FSQRT`.
  - Fused Multiply-Add: `FMADD`, `FMSUB`, `FNMADD`, `FNMSUB` ($r = \pm (a 	imes b) \pm c$).
  - Conversions: Float-to-Float (`FCVT.S.D`, `FCVT.D.S`), Float-to-Integer (`FCVT.W.D`, `FCVT.L.D`), and Integer-to-Float (`FCVT.D.W`, `FCVT.D.L`).
  - Comparisons: `FEQ`, `FLT`, `FLE`, `FMIN`, `FMAX`.
  - Sign Injection & Movement: `FSGNJ`, `FSGNJN`, `FSGNJX`, `FMV.X.D`, `FMV.D.X`.
- **Rounding Modes**: Round to Nearest / Even (`RNE`), Round to Zero (`RTZ`), Round Down (`RDN`), Round Up (`RUP`), Round to Maximum Magnitude (`RMM`), and Dynamic (`DYN` via `frm` CSR).
- **Exception Telemetry**: Accurately flags Invalid Operation (`NV`), Division by Zero (`DZ`), Overflow (`OF`), Underflow (`UF`), and Inexact (`NX`).
- **Verification Evidence**: Validated with self-checking directed testbench `tb_rv_fpu.v` and regression suite `tb_fresh_rv_fpu.v`.

---

## 7.4 Branch Prediction Unit (`rv_bpu`)

Advanced dynamic branch prediction is encapsulated in the tournament branch predictor ([`frontend/rv_bpu/rv_bpu.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/frontend/rv_bpu/rv_bpu.v)):

### Microarchitectural Specification
- **Tournament Predictor Structure**:
  - Local History Table: 2,048 entries of 2-bit saturating counters indexed by `PC[11:1]`.
  - Global History Register (GHR): 12-bit shift register capturing global branch direction history.
  - Gshare Predictor: 4,096 entries of 2-bit saturating counters indexed by `PC[12:1] ^ GHR`.
  - Meta-Predictor: 4,096 entries of 2-bit counters dynamically choosing between Local and Gshare predictions.
- **Branch Target Buffer (BTB)**: 512-entry direct-mapped target cache storing target branch PCs.
- **Lookup Latency**: 1 clock cycle (registered output synchronized with fetch stage).
- **Verification Evidence**: Validated with unit testbenches `tb_rv_bpu.v` and `tb_fresh_rv_bpu.v`.

---

## 7.5 Core-Local Interruptor (`clint`)

The Core-Local Interruptor ([`backend/clint/clint.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/clint/clint.v)) provides standard RISC-V inter-processor interrupts (IPI) and timekeeping:

### Microarchitectural Specification
- **Harts Supported**: 5 execution threads (4 application harts + 1 monitor hart).
- **Registers**:
  - Software Interrupt Pending (`msip[0..4]`): 32-bit registers mapped at `0x0000 - 0x0013`. Writing bit 0 asserts an inter-processor interrupt to the targeted hart.
  - Timer Comparator (`mtimecmp[0..4]`): 64-bit comparators mapped at `0x4000 - 0x4027`.
  - Real-Time Counter (`mtime`): 64-bit free-running counter mapped at `0xBFF8 - 0xBFFF`.
- **Interrupt Strobes**: Asserts `msip` (Software Interrupt) and `mtip` (Timer Interrupt) when `mtime >= mtimecmp`.
- **Verification Evidence**: Validated with unit testbenches `tb_clint.v` and `tb_fresh_clint.v`.

---

## 7.6 Video DMA & Autonomous Storage Controllers

### 1. Video DMA Controller (`video/vdma/vdma.v`)
- **Role**: Bridges streaming pixel data between video peripherals and system DDR4 memory.
- **Channels**:
  - Stream-to-Memory-Mapped (S2MM): Captures AXI-Stream pixels from `isp_pipeline` and buffers frames to DDR4 via AXI4 Master port (M13).
  - Memory-Mapped-to-Stream (MM2S): Reads framebuffers from DDR4 and streams RGB pixels to `hdmi_ctrl`.
- **Buffering**: Implements hardware triple-buffering with circular pointer management to prevent tearing.
- **Verification Evidence**: Validated with unit testbench `tb_vdma.v`.

### 2. MultiMediaCard / eMMC Storage Controller (`storage/mmc_controller/mmc_controller.v`)
- **Role**: High-capacity block storage interface for eMMC 5.1 and SD cards.
- **Host Interface**: 32-bit APB control registers with dedicated internal Scatter-Gather DMA engine (reserved for crossbar Master 14).
- **Signaling**: 1-bit, 4-bit, and 8-bit bus widths up to 52 MHz clock rates.
- **Verification Evidence**: Validated with unit testbench `tb_mmc_controller.v`.

### 3. Quad-SPI Flash Controller (`storage/qspi_controller/qspi_controller.v`)
- **Role**: High-speed interface to external NOR flash memories for boot firmware and execution-in-place (XIP).
- **Modes**: Standard SPI (1-bit), Dual-SPI (2-bit), and Quad-SPI (4-bit) operation.
- **Verification Evidence**: Validated with unit testbench `tb_qspi_controller.v`.

---

## 7.7 Repository Integration Roadmap for Standalone IP

The following table provides the clear engineering blueprint for integrating these 25 verified standalone modules into the monolithic SoC top-level in subsequent revisions:

| Standalone IP Module | Target Integration Location | Integration Steps & Netlist Changes Required |
| :--- | :--- | :--- |
| **`rv_fpu.v`** | Inside `rv_core_top.v` (EX Stage) | Un-ground `fpu_result`, `fpu_valid`, `fpu_done` in `rv_execute.v`. Wire FP register file and decode FP opcodes (`0x07`, `0x27`, `0x53`). |
| **`rv_icache.v`** | Between `rv_fetch.v` and AXI4 `imem` | Insert `rv_icache` between fetch PC generator and crossbar Master port. Expand crossbar transfers to 64-byte burst reloads (`arlen=7`). |
| **`rv_dcache.v`** | Between `rv_mem.v` and AXI4 `dmem` | Insert `rv_dcache` between memory stage and crossbar Master port. Wire dirty line writeback channel. |
| **`l2_cache_top.v`** | Crossbar Slave 3 & DDR4 Master | Connect Slave 3 AXI ports to `l2_cache_top.s_*`. Remove Slave 3 from DECERR responder loop. Route L2 master port `m_*` to DDR4 controller. |
| **`rv_mmu.v` / `rv_tlb.v`**| Inside `rv_core_top.v` | Insert MMU between address generation in Execute/Fetch and cache/bus interfaces. Wire `satp` CSR and PTW bus master. |
| **`rv_bpu.v`** | Inside `rv_fetch.v` | Connect `fetch_pc` to BPU query port; connect `pred_target` to `rv_fetch` PC multiplexer; route branch resolution from Execute to BPU update. |
| **`clint.v`** | APB Fabric at `0x400D_0000` | Instantiate in `titan_x_top.v` APB address decoder; wire `msip[4:0]` to core `sw_irq[4:0]`; un-ground `sw_irq`. |
| **`vdma.v`** | Crossbar Master 13 & Video Fabric | Connect VDMA master port to crossbar Master 13; connect `s_axis_s2mm` to ISP output `m_axis_tdata`; connect `m_axis_mm2s` to HDMI input `s_axis_tdata`. |
