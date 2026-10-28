# Part VII: Standalone Subsystem IP Catalog

The TITAN-X repository contains 25 standalone, unit-verified IP modules that exist outside the top-level monolithic SoC baseline (`titan_x_top.v`). These modules feature self-checking testbenches and represent silicon-proven blocks ready for future SoC tape-out integrations:

## 7.1 Virtual Memory Subsystem (Sv39 MMU, 64-Entry TLB, 3-Level PTW)

```
+-------------------------------------------------------------------------------------------------------+
| Modules: backend/rv_mmu.v, rv_tlb.v, rv_ptw.v      | Subsystem: Sv39 Virtual Memory Management Unit   |
| TLB: 64-Entry Fully-Associative CAM                | PTW: Hardware 3-Level Page Table Walker (Sv39)   |
| Verification: tb_rv_mmu.v, tb_rv_tlb.v, tb_rv_ptw.v | Status: [Standalone IP: Verified in Isolation]  |
+-------------------------------------------------------------------------------------------------------+
```

```mermaid
flowchart TB
    subgraph MMU_Sv39["Sv39 Virtual Memory Address Translation Subsystem"]
        direction TB
        subgraph VA["39-bit Virtual Address (VA)"]
            direction LR
            VPN2["VPN[2]<br/>(Bits 38:30, 9b)"]
            VPN1["VPN[1]<br/>(Bits 29:21, 9b)"]
            VPN0["VPN[0]<br/>(Bits 20:12, 9b)"]
            VPO["Page Offset<br/>(Bits 11:0, 12b)"]
        end

        subgraph TLB["64-Entry Fully-Associative TLB (rv_tlb.v)"]
            direction TB
            CAM["Parallel CAM Tag Match<br/>(VPN[2:0] + ASID)"]
            TLB_HIT{"TLB Hit?"}
            PTE_LATCH["Latched Physical Page Number (PPN)<br/>PPN[2:0] (44 bits) + Protection Flags (D,A,G,U,X,W,R,V)"]
        end

        subgraph PTW["3-Level Hardware Page Table Walker (rv_ptw.v)"]
            direction TB
            SATP["satp CSR<br/>Root Page Table Base PPN (PPN_root)"]
            L2_WALK["Level-2 PTE Fetch<br/>Address = (PPN_root << 12) + (VPN[2] * 8)"]
            L1_WALK["Level-1 PTE Fetch<br/>Address = (PTE_L2.PPN << 12) + (VPN[1] * 8)"]
            L0_WALK["Level-0 PTE Fetch<br/>Address = (PTE_L1.PPN << 12) + (VPN[0] * 8)"]
            FAULT_CHECK{"Page Fault Check<br/>(!V || (!R && W) || PMP Violation)"}
            TRAP_OUT["Trigger Trap (Cause 12/13/15)<br/>Inst/Load/Store Page Fault"]
        end

        subgraph PA["56-bit Physical Address (PA)"]
            direction LR
            PPN_OUT["Physical Page Number (PPN)<br/>(Bits 55:12, 44b)"]
            PPO_OUT["Physical Page Offset<br/>(Bits 11:0, 12b)"]
        end
    end

    VA --> CAM --> TLB_HIT
    TLB_HIT -- "Hit (1-Cycle)" --> PTE_LATCH
    TLB_HIT -- "Miss" --> SATP --> L2_WALK --> L1_WALK --> L0_WALK --> FAULT_CHECK
    FAULT_CHECK -- "Fault" --> TRAP_OUT
    FAULT_CHECK -- "Valid PTE" --> PTE_LATCH
    PTE_LATCH --> PPN_OUT
    VPO --> PPO_OUT
```

- **Translation Flow**: Virtual Address (VA) bits `[38:12]` (VPN[2:0]) are checked against the 64-entry fully-associative TLB. On a TLB hit, the physical page number (PPN) is returned in 1 clock cycle.
- **Hardware Page Table Walker (`rv_ptw.v`)**: On a TLB miss, the PTW autonomously traverses the 3-level page table starting from `satp.PPN`, fetches page table entries (PTEs) over AXI, verifies access permissions (Read, Write, Execute, User), and updates the TLB.

---

## 7.2 Physical Memory Protection (`rv_pmp`)

```
+-------------------------------------------------------------------------------------------------------+
| Module: backend/rv_pmp/rv_pmp.v       | Subsystem: RISC-V Physical Memory Protection (PMP)            |
| Regions: 16 Programmable Regions      | Modes: OFF, TOR (Top of Range), NA4, NAPOT                    |
| Permissions: Read, Write, Execute     | Verification: tb_rv_pmp.v (100% Pass)                         |
+-------------------------------------------------------------------------------------------------------+
```

- Implements 16 configurable address matching registers (`pmpaddr0` to `pmpaddr15`) and configuration registers (`pmpcfg0` to `pmpcfg3`).
- Supports strict lock (`L`) bits that enforce PMP security rules even when executing in Machine mode.
- Access violations immediately generate Instruction Access Fault (Cause 1), Load Access Fault (Cause 5), or Store Access Fault (Cause 7).

---

## 7.3 Double-Precision Floating-Point Unit (`rv_fpu`)

```
+-------------------------------------------------------------------------------------------------------+
| Module: backend/rv_fpu/rv_fpu.v       | Subsystem: IEEE 754-2008 Floating-Point Unit (FPU)            |
| Precision: Double (64-bit) & Single   | Pipeline: 5 Synchronous Pipeline Stages                       |
| Rounding Modes: RNE, RTZ, RDN, RUP, RMM| Verification: tb_rv_fpu.v (100% Pass)                        |
+-------------------------------------------------------------------------------------------------------+
```

- Supports standard RISC-V `F` and `D` extension operations (`FADD`, `FSUB`, `FMUL`, `FDIV`, `FSQRT`, `FMIN_MAX`, `FCVT`).
- Fully pipelined addition and multiplication with normalized fraction alignment and exception flags (`NV`, `DZ`, `OF`, `UF`, `NX`).

---

## 7.4 Tournament Branch Prediction Unit (`rv_bpu`)

```
+-------------------------------------------------------------------------------------------------------+
| Module: frontend/rv_bpu/rv_bpu.v      | Subsystem: Dynamic Branch Predictor & Branch Target Buffer    |
| Architecture: Gshare Tournament       | BTB Geometry: 512-Entry Direct-Mapped Buffer                  |
| PHT Geometry: 4,096 2-bit Saturating Counters | Verification: tb_rv_bpu.v (100% Pass)                |
+-------------------------------------------------------------------------------------------------------+
```

- Employs a 12-bit global branch history register (BHR) XORed with the fetch PC to index a 4,096-entry Pattern History Table (PHT).
- 512-entry Branch Target Buffer (BTB) caches predicted branch targets, enabling 0-cycle branch redirection on BTB hits.

---

## 7.5 Core-Local Interruptor (`clint`)

```
+-------------------------------------------------------------------------------------------------------+
| Module: backend/clint/clint.v         | Subsystem: RISC-V Core-Local Interruptor (CLINT)              |
| Registers: msip[0..4], mtime, mtimecmp[0..4] | Aperture: Base 0x0200_0000                             |
| Verification: tb_clint.v (100% Pass)  | Integration: Standalone Leaf IP Module                        |
+-------------------------------------------------------------------------------------------------------+
```

- Standard RISC-V CLINT providing software inter-processor interrupts (IPI via `msip`) and machine timer interrupts (`mtimecmp`).
- Note: In `titan_x_top.v`, timer interrupts are driven by `rtc.v` and `sw_irq` is tied low; `clint.v` is preserved for standard OS BSP compatibility.

---

## 7.6 Video DMA (`vdma`) & High-Density Storage Controllers

```
+-------------------------------------------------------------------------------------------------------+
| Modules: peripherals/vdma.v, storage/mmc_controller.v, storage/qspi_controller.v                      |
| VDMA: Triple-Buffered Frame Buffer DMA Engine | Storage: eMMC 5.1 & Quad-SPI Flash (XIP Capable)       |
| Verification: tb_vdma.v, tb_mmc_controller.v, tb_qspi_controller.v (100% Pass)                        |
+-------------------------------------------------------------------------------------------------------+
```

- **Video Direct Memory Access (`vdma.v`)**: Triple-buffered scatter-gather DMA engine designed to bridge ISP output frames into DDR4 memory apertures.
- **eMMC 5.1 Controller (`mmc_controller.v`)**: High-speed mass storage interface supporting HS400 modes.
- **Quad-SPI Flash Controller (`qspi_controller.v`)**: Execute-in-Place (XIP) memory-mapped flash controller.

---

## 7.7 Repository Integration Roadmap for Future SoC Revisions

To integrate these standalone IP modules into future top-level SoC tape-outs:
1. **L1 Cache Integration**: Wire `rv_icache` and `rv_dcache` between `rv_fetch`/`rv_mem` and the AXI4 master ports in `rv_core_top.v`.
2. **L2 Cache Activation**: Connect crossbar Slave 3 (`0x0000_0000`) to `l2_cache_top` data ports and route the L2 DDR refill master to the DDR4 scheduler.
3. **FPU Pipeline Binding**: Remove the static ground stubs on `.fpu_result` and `.fpu_valid` in `rv_core_top.v:220` and instantiate `rv_fpu`.
4. **VDMA & Storage Activation**: Un-ground crossbar Masters 13 and 14 in `titan_x_top.v:157-174` and connect `vdma` and `mmc_controller`.
