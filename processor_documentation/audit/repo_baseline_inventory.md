# Phase 0: SMVDU TITAN-X Repository Baseline & Configuration Inventory

**Audit Date:** 2026-11-03  
**Audit Branch:** `audit/master-execution-v7`  
**Base Commit:** `95f728a27ac527946c52a24083bf1e7eb50de13e`  
**Repository Working Directory:** `/home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B`  
**Auditors:** Anupam Sarashwat (23BEC014), Harsh Mishra (23BEC027), Om Kumar (23BEC038)

---

## 1. Executive Baseline Summary

This inventory establishes the frozen engineering baseline for the comprehensive audit of the SMVDU TITAN-X processor. Every statement in subsequent audit phases is grounded directly in the physical source files, testbenches, simulation VCDs, and formal certificates cataloged below.

- **Total Verilog / SystemVerilog Files in Active Build:** 71 files (100% accounted for, 0 missing).
- **Total Root-Level Testbench VCDs:** 82 waveform files.
- **Total Authentic GTKWave Telemetry Captures:** 23 high-resolution captures in `verification_waves/`.
- **Total Formal SMT-LIB2 Mathematical Proof Files:** 4 proof models in `verification/formal/proofs/`.
- **Primary Top-Level Module:** `top/titan_x_top/titan_x_top.v` (571 lines, 41 active submodule instances).
- **Core Processing Spine Top:** `backend/rv_core_top/rv_core_top.v` (315 lines, 5-stage classic pipeline).

---

## 2. Authoritative Verilog Source File Register (`verilator_files.f`)

| Index | File Path | Subsystem | Functional Role | Line Count |
| :---: | :--- | :--- | :--- | :---: |
| 1 | `includes/stdcell_stubs.v` | Includes | Standard cell behavioral stubs & technology cells | 58 |
| 2 | `common/BUFX4/buf_macros.v` | Common | High-fanout clock/reset buffer macro cells | 24 |
| 3 | `common/cdc_sync/cdc_sync.v` | Common | 2-FF Clock Domain Crossing synchronizer | 42 |
| 4 | `common/fifo_sync/fifo_sync.v` | Common | Synchronous circular FIFO buffer | 95 |
| 5 | `common/fifo_async/fifo_async.v` | Common | Gray-code asynchronous FIFO buffer | 134 |
| 6 | `common/reset_sync/reset_sync.v` | Common | Asynchronous assert, synchronous de-assert reset bridge | 38 |
| 7 | `frontend/rv_bpu/rv_bpu.v` | Frontend | Gshare branch predictor + 512-entry BTB | 185 |
| 8 | `frontend/rv_fetch/rv_fetch.v` | Frontend | Instruction Fetch stage & PC generation | 142 |
| 9 | `frontend/rv_decode/rv_decode.v` | Frontend | Instruction Decode, register read & control dispatch | 238 |
| 10 | `frontend/rv_icache/rv_icache.v` | Frontend | 32KB 4-way set-associative L1 instruction cache | 215 |
| 11 | `backend/rv_regfile/rv_regfile.v` | Backend | 32-register 64-bit general-purpose register file ($x0=0$) | 78 |
| 12 | `backend/rv_execute/rv_execute.v` | Backend | Integer ALU, Radix-4 multiplier, restoring divider | 345 |
| 13 | `backend/rv_fpu/rv_fpu.v` | Backend | IEEE 754-2008 single/double-precision FPU | 480 |
| 14 | `backend/rv_csr/rv_csr.v` | Backend | Control and Status Registers (M-mode / S-mode) | 290 |
| 15 | `backend/rv_mem/rv_mem.v` | Backend | Memory access stage & AXI4 single-beat bus driver | 188 |
| 16 | `backend/rv_writeback/rv_writeback.v` | Backend | Register writeback stage & retirement logic | 62 |
| 17 | `backend/rv_tlb/rv_tlb.v` | Backend | 64-entry fully associative Translation Lookaside Buffer | 135 |
| 18 | `backend/rv_ptw/rv_ptw.v` | Backend | Hardware Page Table Walker for Sv39 translation | 210 |
| 19 | `backend/rv_pmp/rv_pmp.v` | Backend | 16-region Physical Memory Protection unit | 175 |
| 20 | `backend/rv_mmu/rv_mmu.v` | Backend | Sv39 Virtual Memory Management Unit wrapper | 160 |
| 21 | `backend/rv_dcache/rv_dcache.v` | Backend | 32KB 4-way set-associative write-back L1 data cache | 280 |
| 22 | `backend/clint/clint.v` | Backend | Core-Local Interruptor (`mtime`, `mtimecmp`, `msip`) | 125 |
| 23 | `backend/plic/plic.v` | Backend | Platform-Level Interrupt Controller (186 src / 10 tgt) | 265 |
| 24 | `backend/rv_debug/rv_debug.v` | Backend | RISC-V debug module & halt/resume controller | 148 |
| 25 | `backend/rv_monitor_core/rv_monitor_core.v` | Backend | Hart 4 supervisory/telemetry monitor core | 295 |
| 26 | `backend/rv_core_top/rv_core_top.v` | Backend | Complete 5-stage CPU core retirement spine | 315 |
| 27 | `memory/sram_32x64_180nm/sram_32x64_180nm.v` | Memory | 32-entry 64-bit SRAM macro model | 85 |
| 28 | `memory/sram_512kx8_180nm/sram_512kx8_180nm.v` | Memory | 512KB 8-bit SRAM bank macro model | 110 |
| 29 | `memory/l2_tag_array/l2_tag_array.v` | Memory | L2 cache tag store & MESI coherence state array | 165 |
| 30 | `memory/l2_data_array/l2_data_array.v` | Memory | L2 cache 2MB data storage array (4x 512KB banks) | 190 |
| 31 | `memory/l2_snoop_filter/l2_snoop_filter.v` | Memory | Multi-core MESI snoop filter & directory filter | 175 |
| 32 | `memory/l2_cache_ctrl/l2_cache_ctrl.v` | Memory | L2 cache hit/miss/eviction controller | 320 |
| 33 | `memory/l2_cache_top/l2_cache_top.v` | Memory | Complete 2MB 16-way set-associative shared L2 cache | 240 |
| 34 | `memory/ddr_scheduler/ddr_scheduler.v` | Memory | 32-entry out-of-order DDR4 command scheduler | 275 |
| 35 | `memory/ddr_phy_if/ddr_phy_if.v` | Memory | DFI 4.0 physical interface layer & serializer | 185 |
| 36 | `memory/ddr_ctrl_top/ddr_ctrl_top.v` | Memory | AXI4-to-DDR4 SDRAM memory controller top | 310 |
| 37 | `interconnect/axi4_burst_to_lite.v` | Interconnect | AXI4 burst transaction to AXI4-Lite bridge | 195 |
| 38 | `interconnect/interconnect_mpu/mpu.v` | Interconnect | Interconnect Memory Protection Unit aperture checker | 145 |
| 39 | `interconnect/mmu_arbiter/mmu_arbiter.v` | Interconnect | Multi-core PTW / MMU bus arbiter | 130 |
| 40 | `interconnect/qos_controller/qos_controller.v` | Interconnect | Quality of Service dynamic bandwidth regulator | 115 |
| 41 | `interconnect/ahb_to_apb/ahb_to_apb.v` | Interconnect | AHB-Lite to APB4 peripheral protocol bridge | 140 |
| 42 | `interconnect/apb_bridge/apb_bridge.v` | Interconnect | APB address decoder & peripheral data multiplexer | 170 |
| 43 | `interconnect/axi4_to_ahb/axi4_to_ahb.v` | Interconnect | AXI4 to AHB-Lite protocol converter | 185 |
| 44 | `interconnect/axi4_crossbar/axi4_crossbar.v` | Interconnect | 15M x 9S non-blocking AXI4 switched crossbar fabric | 268 |
| 45 | `peripherals/gpio_ctrl/gpio_ctrl.v` | Peripherals | 32-bit GPIO controller with edge interrupt capture | 155 |
| 46 | `peripherals/rtc/rtc.v` | Peripherals | Real-Time Clock with millisecond resolution & CDC | 140 |
| 47 | `peripherals/watchdog_timer/watchdog_timer.v` | Peripherals | Programmable watchdog timer with NMI reset | 110 |
| 48 | `peripherals/uart_16550/uart_16550.v` | Peripherals | 16550-compatible UART with 16-byte FIFOs | 310 |
| 49 | `peripherals/spi_master/spi_master.v` | Peripherals | SPI master controller supporting modes 0..3 | 175 |
| 50 | `peripherals/i2c_master/i2c_master.v` | Peripherals | I2C master controller supporting 100/400 kHz | 190 |
| 51 | `peripherals/can_controller/can_controller.v` | Peripherals | CAN 2.0B industrial controller with message filter | 280 |
| 52 | `peripherals/trng/trng.v` | Peripherals | Ring-oscillator True Random Number Generator | 125 |
| 53 | `security/drbg/drbg.v` | Security | NIST SP 800-90A CTR-DRBG deterministic generator | 240 |
| 54 | `peripherals/sha256_engine/sha256_engine.v` | Security | FIPS 180-4 hardware SHA-256 cryptographic accelerator | 215 |
| 55 | `peripherals/aes_engine/aes_engine.v` | Security | FIPS 197 hardware AES-128/256 symmetric cipher | 275 |
| 56 | `security/ecdsa_engine/ecdsa_engine.v` | Security | SECP256R1 elliptic-curve signature engine | 390 |
| 57 | `security/envm_ctrl/envm_ctrl.v` | Security | Embedded NVM controller for boot keys & microcode | 165 |
| 58 | `security/secure_boot/secure_boot.v` | Security | Hardware Root-of-Trust autonomous boot FSM | 210 |
| 59 | `peripherals/gem_sgmii_pcs/gem_sgmii_pcs.v` | Peripherals | SGMII PCS physical coding sublayer | 180 |
| 60 | `peripherals/gem_ethernet/gem_ethernet.v` | Peripherals | 10/100/1000 Mbps Gigabit Ethernet MAC with DMA | 420 |
| 61 | `peripherals/pcie_pipe_if/pcie_pipe_if.v` | Peripherals | PCIe Gen2 PIPE 2.0 PHY interface wrapper | 160 |
| 62 | `peripherals/pcie_top/pcie_top.v` | Peripherals | PCIe Gen2 x1 Root Complex controller top | 365 |
| 63 | `storage/usb_otg/usb_otg.v` | Storage | USB 2.0 On-The-Go controller with ULPI PHY if | 385 |
| 64 | `storage/mmc_controller/mmc_controller.v` | Storage | SD/MMC host controller supporting 4-bit bus | 290 |
| 65 | `storage/qspi_controller/qspi_controller.v` | Storage | Quad-SPI flash memory controller with XIP support | 230 |
| 66 | `video/mipi_csi2_rx/mipi_csi2_rx.v` | Video | MIPI CSI-2 2-lane camera receiver & packet parser | 260 |
| 67 | `video/isp_pipeline/isp_pipeline.v` | Video | Image Signal Processor (demosaic, gamma, colorspace) | 340 |
| 68 | `video/vdma/vdma.v` | Video | Video DMA engine with triple-buffer scatter-gather | 275 |
| 69 | `video/hdmi_ctrl/hdmi_ctrl.v` | Video | HDMI 1.4 video timing generator & TMDS serializer | 315 |
| 70 | `top/axi_rom/axi_rom.v` | Top | 64KB BootROM with AXI4 slave interface | 145 |
| 71 | `top/titan_x_top/titan_x_top.v` | Top | System-on-Chip Top-Level Integration Netlist | 571 |

---

## 3. Formal Verification Certificates (`verification/formal/`)

Bounded Model Checking (BMC) using Yosys and Microsoft Research Z3 (v4.15.4):
1. **`rv_regfile`**: Bound $k=25$ cycles. Invariants proven: $x0$ zero invariance (`rd_addr == 0 -> rd_data == 0`), zero-cycle bypass forwarding.
2. **`rv_fetch`**: Bound $k=20$ cycles. Invariants proven: Instruction address alignment (`imem_addr[0] == 0`), reset teardown quiescence (`!rst_n -> !imem_arvalid`).
3. **`l2_snoop_filter`**: Bound $k=20$ cycles. Invariants proven: Coherence safety (`resp_valid && !resp_hit -> !resp_dirty`), dirty-line integrity (`resp_dirty -> resp_hit`), reset suppression.
4. **`axi4_crossbar`**: Bound $k=10$ cycles. Invariants proven: Request quiescence (`m_valid == 0 -> s_valid == 0`), DECERR isolation (`2'b11`), address-aperture decoding correctness.

---

## 4. Verification Waves & Ground-Truth Telemetry (`verification_waves/`)

All 23 captures are authentic GTKWave telemetry screenshots correlating directly to the 82 root testbench VCDs:
1. `clint_gtkwave.png` <-> `tb_clint.vcd`
2. `plic_gtkwave.png` <-> `tb_plic.vcd`
3. `rv_bpu_gtkwave.png` <-> `tb_rv_bpu.vcd`
4. `rv_core_top_gtkwave.png` <-> `tb_rv_core_top.vcd`
5. `rv_csr_gtkwave.png` <-> `tb_rv_csr.vcd`
6. `rv_dcache_gtkwave.png` <-> `tb_rv_dcache.vcd`
7. `rv_debug_gtkwave.png` <-> `tb_rv_debug.vcd`
8. `rv_decode_gtkwave.png` <-> `tb_rv_decode.vcd`
9. `rv_execute_gtkwave.png` <-> `tb_rv_execute.vcd`
10. `rv_fetch_gtkwave.png` <-> `tb_rv_fetch.vcd`
11. `rv_fpu_gtkwave.png` <-> `tb_rv_fpu.vcd`
12. `rv_icache_gtkwave.png` <-> `tb_rv_icache.vcd`
13. `rv_mem_gtkwave.png` <-> `tb_rv_mem.vcd`
14. `rv_mmu_gtkwave.png` <-> `tb_rv_mmu.vcd`
15. `rv_monitor_core_gtkwave.png` <-> `tb_rv_monitor_core.vcd`
16. `rv_pmp_gtkwave.png` <-> `tb_rv_pmp.vcd`
17. `rv_ptw_gtkwave.png` <-> `tb_rv_ptw.vcd`
18. `rv_regfile_gtkwave.png` <-> `tb_rv_regfile.vcd`
19. `rv_tlb_gtkwave.png` <-> `tb_rv_tlb.vcd`
20. `rv_writeback_gtkwave.png` <-> `tb_rv_writeback.vcd`
21. `titan_x_performance_gtkwave.png` <-> `tb_titan_x_top.vcd`
22. `titan_x_top_gtkwave.png` <-> `tb_titan_x_top.vcd`
23. `uvm_titan_x_gtkwave.png` <-> `tb_integ_xbar_concurrency.vcd`

---

## 5. Build, Lint & Compilation Toolchain

- **Lint Gatekeeper:** `tools/lint_cad_diagrams.py` (automated 2D Axis-Aligned Bounding Box collision checker across all 40 CAD diagrams).
- **Master PDF Compiler:** `build_handbook.py` (Markdown -> HTML with KaTeX -> Google Chrome Headless CDP print-to-pdf).
- **Master Word (.docx) Compiler:** `build_word_handbook.py` (HTML -> python-docx with 100% full justification, 0 table header/footers, and seamless 300 DPI banners).
- **A1 Poster Generator:** `tools/generate_gods_eye_poster.py` (standalone vector A1 landscape diagram generator).
