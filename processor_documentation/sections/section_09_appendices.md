# Part IX: Appendices & Engineering Reference

## 9.1 Complete 71-Module RTL Directory & Source Glossary

The SMVDU TITAN-X SoC codebase comprises 71 synthesizable Verilog modules. Every module is categorized by its integration status:
- **[SoC Integrated]**: Active module instantiated in [`top/titan_x_top/titan_x_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v).
- **[Core Integrated]**: Active module instantiated inside the CPU pipeline ([`backend/rv_core_top/rv_core_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_core_top/rv_core_top.v)).
- **[Subsystem Internal]**: Subordinate component inside an integrated peripheral, memory, or security controller.
- **[Standalone IP]**: Verified leaf module in the repository, tested via dedicated unit testbench, but not connected into the monolithic SoC top-level baseline.

| # | Module Name | Subsystem / Directory | File Path | Integration Status | Role & Microarchitectural Description |
| :-: | :--- | :--- | :--- | :---: | :--- |
| 1 | `titan_x_top` | Top-Level Integration | `top/titan_x_top/titan_x_top.v` | **[SoC Integrated]** | Monolithic SoC top-level integrating 5 CPU cores, crossbar, memory, and peripherals. |
| 2 | `rv_core_top` | CPU Application Core | `backend/rv_core_top/rv_core_top.v` | **[SoC Integrated]** | 64-bit RV64IM + Zicsr in-order 5-stage CPU core (Harts 0..3). |
| 3 | `rv_fetch` | CPU Core Pipeline | `frontend/rv_fetch/rv_fetch.v` | **[Core Integrated]** | Stage 1 (IF): Generates PC, handles branch redirects, issues AXI4-Lite read requests. |
| 4 | `rv_decode` | CPU Core Pipeline | `frontend/rv_decode/rv_decode.v` | **[Core Integrated]** | Stage 2 (ID): Decodes 32-bit instructions, immediate extraction, register file address decode. |
| 5 | `rv_regfile` | CPU Core Pipeline | `backend/rv_regfile/rv_regfile.v` | **[Core Integrated]** | 32 x 64-bit general-purpose registers (x0 hardwired to 0), 2 read ports, 1 write port. |
| 6 | `rv_execute` | CPU Core Pipeline | `backend/rv_execute/rv_execute.v` | **[Core Integrated]** | Stage 3 (EX): ALU execution, forwarding muxes, branch resolution, multicycle M-engine. |
| 7 | `rv_alu` | CPU Core Pipeline | `backend/rv_alu/rv_alu.v` | **[Core Integrated]** | 64-bit integer ALU, comparison logic, and RV64I 32-bit word operation sign-extension. |
| 8 | `rv_multiplier` | CPU Core Pipeline | `backend/rv_multiplier/rv_multiplier.v` | **[Core Integrated]** | 3-cycle pipelined Radix-4 Booth multiplier supporting signed/unsigned 64-bit products. |
| 9 | `rv_divider` | CPU Core Pipeline | `backend/rv_divider/rv_divider.v` | **[Core Integrated]** | 64-cycle bit-serial restoring divider with early-exit zero/overflow bypasses. |
| 10 | `rv_mem` | CPU Core Pipeline | `backend/rv_mem/rv_mem.v` | **[Core Integrated]** | Stage 4 (MEM): Load/store data alignment, byte strobe generation, AXI4-Lite handshake. |
| 11 | `rv_writeback` | CPU Core Pipeline | `backend/rv_writeback/rv_writeback.v` | **[Core Integrated]** | Stage 5 (WB): GPR retirement commit, WB-to-EX forwarding generation. |
| 12 | `rv_csr` | CPU Core Pipeline | `backend/rv_csr/rv_csr.v` | **[Core Integrated]** | M-Mode CSR file (`mstatus`, `misa`, `mie`, `mtvec`, `mscratch`, `mepc`, `mcause`, `mhartid`). |
| 13 | `rv_monitor_core` | CPU Security Core | `backend/rv_monitor_core/rv_monitor_core.v` | **[SoC Integrated]** | Dedicated RV64IMAC telemetry and power/security monitoring core (Hart 4). |
| 14 | `axi4_crossbar` | Interconnect Fabric | `interconnect/axi4_crossbar/axi4_crossbar.v` | **[SoC Integrated]** | Non-blocking 15-Master x 9-Slave AXI4 crossbar with queue-based transaction tracking. |
| 15 | `axi_rom` | System Boot Memory | `common/axi_rom/axi_rom.v` | **[SoC Integrated]** | On-chip AXI4 BootROM (Slave 2 at `0x1000_0000`), initializes from `firmware.hex`. |
| 16 | `axi4_to_ahb` | Interconnect Fabric | `interconnect/axi4_to_ahb/axi4_to_ahb.v` | **[SoC Integrated]** | Primary peripheral bridge translating 64-bit AXI4 bursts to 32-bit AHB-Lite transfers. |
| 17 | `ddr_ctrl_top` | Main Memory Subsystem | `memory/ddr_ctrl_top/ddr_ctrl_top.v` | **[SoC Integrated]** | DDR4 SDRAM memory controller frontend attached to Crossbar Slave 0 (`0x8000_0000`). |
| 18 | `ddr_scheduler` | Main Memory Subsystem | `memory/ddr_scheduler/ddr_scheduler.v` | **[Subsystem Internal]** | Bank-conflict-aware request scheduler reordering DDR4 reads/writes across 8 banks. |
| 19 | `ddr_phy_if` | Main Memory Subsystem | `memory/ddr_phy_if/ddr_phy_if.v` | **[Subsystem Internal]** | Physical DDR4 pin interface generating differential clocks and bidirectional DQS strobes. |
| 20 | `plic` | Interrupt Architecture | `backend/plic/plic.v` | **[SoC Integrated]** | Platform-Level Interrupt Controller routing 186 sources across 10 contexts. |
| 21 | `rtc` | Timing & Calendar | `peripherals/rtc/rtc.v` | **[SoC Integrated]** | 32.768 kHz Real-Time Clock with CDC pulse synchronizer, driving core `timer_irq[4:0]`. |
| 22 | `uart_16550` | Serial Communications | `peripherals/uart_16550/uart_16550.v` | **[SoC Integrated]** | 5x instances (`u_uart0`..`u_uart4`) in APB fabric (`0x4000_0000` to `0x4000_4000`). |
| 23 | `can_controller` | Industrial Fieldbus | `peripherals/can_controller/can_controller.v`| **[SoC Integrated]** | 2x instances (`u_can0`, `u_can1`) supporting standard/extended CAN 2.0B frames. |
| 24 | `gem_ethernet` | High-Speed Networking | `peripherals/gem_ethernet/gem_ethernet.v` | **[SoC Integrated]** | Gigabit Ethernet MAC with AXI4 DMA Master 10 and APB control at `0x4002_0000`. |
| 25 | `pcie_top` | High-Speed Expansion | `peripherals/pcie_top/pcie_top.v` | **[SoC Integrated]** | PCI Express Gen2 x1 endpoint with AXI4 DMA Master 11. |
| 26 | `pcie_pipe_if` | High-Speed Expansion | `peripherals/pcie_pipe_if/pcie_pipe_if.v`| **[Subsystem Internal]** | Intel PIPE 2.0 physical-layer interface for PCI Express signaling. |
| 27 | `usb_otg` | Serial Expansion | `storage/usb_otg/usb_otg.v` | **[SoC Integrated]** | USB 2.0 OTG Controller with AXI4 DMA Master 12 and APB control at `0x4003_0000`. |
| 28 | `aes_engine` | Security Enclave | `peripherals/aes_engine/aes_engine.v` | **[SoC Integrated]** | Hardware AES-128/192/256 symmetric cipher engine at `0x4008_0000`. |
| 29 | `drbg` | Security Enclave | `security/drbg/drbg.v` | **[SoC Integrated]** | NIST SP 800-90A deterministic random bit generator at `0x4007_0000`. |
| 30 | `secure_boot` | Security Enclave | `security/secure_boot/secure_boot.v` | **[SoC Integrated]** | Cryptographic boot verifier gating `core_rst_n` based on signature validation. |
| 31 | `envm_ctrl` | Security Enclave | `security/envm_ctrl/envm_ctrl.v` | **[SoC Integrated]** | Embedded Non-Volatile Memory controller at `0x4009_0000` storing root keys. |
| 32 | `mipi_csi2_rx` | Vision Subsystem | `video/mipi_csi2_rx/mipi_csi2_rx.v` | **[SoC Integrated]** | 4-lane MIPI CSI-2 camera receiver operating on 100 MHz `mipi_rxbyteclkhs`. |
| 33 | `isp_pipeline` | Vision Subsystem | `video/isp_pipeline/isp_pipeline.v` | **[SoC Integrated]** | Hardware Bayer CFA demosaic, white balance, and gamma correction pipeline. |
| 34 | `hdmi_ctrl` | Display Subsystem | `video/hdmi_ctrl/hdmi_ctrl.v` | **[SoC Integrated]** | HDMI 1.4 TMDS transmitter driving differential video clocks and data channels. |
| 35 | `reset_sync` | Clock & Reset Control | `common/reset_sync/reset_sync.v` | **[SoC Integrated]** | Two-stage flip-flop power-on reset synchronizer. |
| 36 | `BUFX4` | Clock & Reset Control | `common/BUFX4/buf_macros.v` | **[SoC Integrated]** | High-drive clock buffer macro for high-fanout pipeline flush distribution. |
| 37 | `rv_icache` | Standalone Caches | `frontend/rv_icache/rv_icache.v` | **[Standalone IP]** | 32KB 4-way set-associative L1 instruction cache with PLRU replacement. |
| 38 | `rv_dcache` | Standalone Caches | `backend/rv_dcache/rv_dcache.v` | **[Standalone IP]** | 32KB 4-way set-associative write-back L1 data cache with SECDED ECC. |
| 39 | `l2_cache_top` | Standalone Caches | `memory/l2_cache_top/l2_cache_top.v` | **[Standalone IP]** | 2MB 16-way set-associative coherent L2 cache with 4 interleaved SRAM banks. |
| 40 | `l2_cache_ctrl` | Standalone Caches | `memory/l2_cache_ctrl/l2_cache_ctrl.v` | **[Subsystem Internal]** | L2 cache controller state machine managing line allocation and writebacks. |
| 41 | `l2_tag_array` | Standalone Caches | `memory/l2_tag_array/l2_tag_array.v` | **[Subsystem Internal]** | Tag storage array with valid/dirty bit tracking. |
| 42 | `l2_data_array` | Standalone Caches | `memory/l2_data_array/l2_data_array.v` | **[Subsystem Internal]** | 4-bank interleaved SRAM data macro array for L2 cache. |
| 43 | `l2_snoop_filter`| Standalone Caches | `memory/l2_cache_top/l2_snoop_filter.v`| **[Subsystem Internal]** | Directory-based MESI snoop filter formally verified via Z3 BMC. |
| 44 | `rv_mmu` | Virtual Memory | `backend/rv_mmu/rv_mmu.v` | **[Standalone IP]** | Top-level Sv39 Memory Management Unit coordinating TLB and page table walks. |
| 45 | `rv_tlb` | Virtual Memory | `backend/rv_tlb/rv_tlb.v` | **[Subsystem Internal]** | 64-entry fully-associative Translation Lookaside Buffer with ASID matching. |
| 46 | `rv_ptw` | Virtual Memory | `backend/rv_ptw/rv_ptw.v` | **[Subsystem Internal]** | 3-level hardware Page Table Walker for Sv39 radices with fault detection. |
| 47 | `rv_pmp` | Security Isolation | `backend/rv_pmp/rv_pmp.v` | **[Standalone IP]** | 8-region Physical Memory Protection unit with TOR, NAPOT, and NA4 modes. |
| 48 | `rv_fpu` | Floating-Point Math | `backend/rv_fpu/rv_fpu.v` | **[Standalone IP]** | IEEE 754-2008 single and double-precision floating-point execution engine. |
| 49 | `rv_bpu` | Branch Prediction | `frontend/rv_bpu/rv_bpu.v` | **[Standalone IP]** | Tournament branch predictor (Gshare + Local History + 512-entry BTB). |
| 50 | `clint` | Interrupt Architecture | `backend/clint/clint.v` | **[Standalone IP]** | Core-Local Interruptor providing software IPIs (`msip`) and timer comparators. |
| 51 | `vdma` | Video Acceleration | `video/vdma/vdma.v` | **[Standalone IP]** | Triple-buffered Video DMA bridging AXI-Stream pixels to DDR4 framebuffers. |
| 52 | `mmc_controller`| Storage Subsystem | `storage/mmc_controller/mmc_controller.v`| **[Standalone IP]**| High-speed eMMC 5.1 / SD card storage controller with scatter-gather DMA. |
| 53 | `qspi_controller`| Storage Subsystem | `storage/qspi_controller/qspi_controller.v`| **[Standalone IP]**| Quad-SPI NOR flash controller for execute-in-place boot firmware. |
| 54 | `gpio_ctrl` | Low-Speed I/O | `peripherals/gpio_ctrl/gpio_ctrl.v` | **[Standalone IP]** | 32-bit bidirectional GPIO controller with edge-triggered interrupt generation. |
| 55 | `i2c_master` | Low-Speed I/O | `peripherals/i2c_master/i2c_master.v` | **[Standalone IP]** | I2C master controller supporting standard (100 kHz) and fast (400 kHz) modes. |
| 56 | `spi_master` | Low-Speed I/O | `peripherals/spi_master/spi_master.v` | **[Standalone IP]** | Serial Peripheral Interface master controller with programmable clock polarity/phase. |
| 57 | `watchdog_timer`| System Reliability | `peripherals/watchdog_timer/watchdog_timer.v`| **[Standalone IP]**| Windowed watchdog timer with programmable timeout reset strobes. |
| 58 | `sha256_engine` | Security Enclave | `peripherals/sha256_engine/sha256_engine.v`| **[Standalone IP]**| Dedicated SHA-256 cryptographic hash accelerator. |
| 59 | `ecdsa_engine` | Security Enclave | `security/ecdsa_engine/ecdsa_engine.v` | **[Standalone IP]** | Elliptic Curve Digital Signature Algorithm (P-256) hardware verifier. |
| 60 | `trng` | Security Enclave | `peripherals/trng/trng.v` | **[Subsystem Internal]** | Ring-oscillator-based True Random Number Generator providing entropy seeds. |
| 61 | `gem_sgmii_pcs` | Networking Physical | `peripherals/gem_sgmii_pcs/gem_sgmii_pcs.v`| **[Standalone IP]**| Serial Gigabit Media Independent Interface Physical Coding Sublayer (SGMII PCS). |
| 62 | `ahb_to_apb` | Interconnect Fabric | `interconnect/ahb_to_apb/ahb_to_apb.v` | **[Standalone IP]** | Secondary AHB-Lite to APB4 conversion bridge. |
| 63 | `apb_bridge` | Interconnect Fabric | `interconnect/apb_bridge/apb_bridge.v` | **[Standalone IP]** | Standalone AXI4-to-APB4 protocol conversion bridge. |
| 64 | `qos_controller`| Interconnect Fabric | `interconnect/qos_controller/qos_controller.v`| **[Standalone IP]**| Quality-of-Service traffic regulator for DMA arbitration classes. |
| 65 | `interconnect_mpu`| Interconnect Fabric| `interconnect/interconnect_mpu/mpu.v` | **[Standalone IP]** | Interconnect-level memory protection unit firewallying slave access ports. |
| 66 | `mmu_arbiter` | Interconnect Fabric | `interconnect/mmu_arbiter/mmu_arbiter.v`| **[Standalone IP]** | Memory arbiter resolving concurrent I-side and D-side TLB miss traffic. |
| 67 | `axi4_burst_to_lite`| Interconnect Fabric| `interconnect/axi4_burst_to_lite.v` | **[Standalone IP]** | Protocol adapter converting multi-beat AXI4 bursts into AXI4-Lite transactions. |
| 68 | `rv_debug` | Debug & Telemetry | `backend/rv_debug/rv_debug.v` | **[Standalone IP]** | RISC-V Debug Module 0.13 with JTAG DTM interface and hardware breakpoints. |
| 69 | `cdc_sync` | Common Utilities | `common/cdc_sync/cdc_sync.v` | **[Subsystem Internal]** | Multi-stage flip-flop clock domain crossing synchronizer with MTBF protection. |
| 70 | `fifo_sync` | Common Utilities | `common/fifo_sync/fifo_sync.v` | **[Subsystem Internal]** | Synchronous circular FIFO buffer with programmable status flags. |
| 71 | `fifo_async` | Common Utilities | `common/fifo_async/fifo_async.v` | **[Subsystem Internal]** | Asynchronous dual-clock Gray-code pointer FIFO for cross-domain buffering. |

---

## 9.2 Full Top-Level Pinout & Electrical Signal Reference (34 Pins)

The monolithic package pinout defined in [`top/titan_x_top/titan_x_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v) contains exactly 34 primary interface ports:

| Pin # | Port Identifier | Direction | Width | Clock Domain | Active State | Subsystem / Electrical Description |
| :---: | :--- | :---: | :---: | :--- | :---: | :--- |
| **1** | `clk` | Input | 1 | External | PosEdge | Primary system reference clock (100 MHz in simulation). |
| **2** | `rst_n` | Input | 1 | Asynchronous | Active-Low | Global asynchronous chip reset. |
| **3** | `ddr_addr` | Output | 16 | `clk` | Bus | DDR4 SDRAM multiplexed Row/Column address bus. |
| **4** | `ddr_ba` | Output | 3 | `clk` | Bus | DDR4 SDRAM Bank Address bits. |
| **5** | `ddr_bg` | Output | 2 | `clk` | Bus | DDR4 SDRAM Bank Group Address bits. |
| **6** | `ddr_ck_p` | Output | 1 | `clk` | High | Differential DDR4 physical clock (Positive). |
| **7** | `ddr_ck_n` | Output | 1 | `clk` | Low | Differential DDR4 physical clock (Negative). |
| **8** | `ddr_cke` | Output | 1 | `clk` | High | DDR4 Clock Enable strobe. |
| **9** | `ddr_cs_n` | Output | 1 | `clk` | Active-Low | DDR4 Chip Select command strobe. |
| **10**| `ddr_ras_n` | Output | 1 | `clk` | Active-Low | DDR4 Row Address Strobe command pin. |
| **11**| `ddr_cas_n` | Output | 1 | `clk` | Active-Low | DDR4 Column Address Strobe command pin. |
| **12**| `ddr_we_n` | Output | 1 | `clk` | Active-Low | DDR4 Write Enable command pin. |
| **13**| `ddr_reset_n` | Output | 1 | Asynchronous | Active-Low | DDR4 SDRAM device hardware reset (directly driven by `rst_n`). |
| **14**| `ddr_odt` | Output | 1 | `clk` | High | DDR4 On-Die Termination control (tied low to `1'b0` in top). |
| **15**| `ddr_act_n` | Output | 1 | `clk` | Active-Low | DDR4 Activation command pin (tied high to `1'b1` in top). |
| **16**| `ddr_dq` | Inout | 64 | `clk` | Bidirectional | DDR4 64-bit bidirectional data bus. |
| **17**| `ddr_dqs_p` | Inout | 8 | `clk` | Bidirectional | Differential DDR4 data strobe positive lane byte markers. |
| **18**| `ddr_dqs_n` | Inout | 8 | `clk` | Bidirectional | Differential DDR4 data strobe negative lane byte markers. |
| **19**| `pipe_clk` | Input | 1 | External | PosEdge | PCI Express Intel PIPE 2.0 interface clock (125/250 MHz). |
| **20**| `eth_tx_clk` | Input | 1 | External | PosEdge | Gigabit Ethernet GMII/MII transmit clock (125 MHz). |
| **21**| `eth_rx_clk` | Input | 1 | External | PosEdge | Gigabit Ethernet GMII/MII receive clock (125 MHz). |
| **22**| `ulpi_clk` | Input | 1 | External | PosEdge | USB 2.0 ULPI transceiver reference clock (60 MHz). |
| **23**| `mipi_rxbyteclkhs`| Input | 1 | External | PosEdge | MIPI CSI-2 4-Lane D-PHY high-speed byte clock (100 MHz). |
| **24**| `hdmi_clk_pixel` | Input | 1 | External | PosEdge | HDMI TMDS video pixel clock (148.5 MHz for 1080p60). |
| **25**| `hdmi_clk_tmds` | Input | 1 | External | PosEdge | HDMI TMDS 5x/10x serial shift clock (742.5 MHz). |
| **26**| `hdmi_tmds_clk_p` | Output | 1 | `hdmi_clk_pixel`| High | Differential HDMI TMDS clock positive line. |
| **27**| `hdmi_tmds_clk_n` | Output | 1 | `hdmi_clk_pixel`| Low | Differential HDMI TMDS clock negative line. |
| **28**| `hdmi_tmds_data_p`| Output | 3 | `hdmi_clk_tmds` | Bus | Differential HDMI TMDS data positive lanes (Channels 0, 1, 2). |
| **29**| `hdmi_tmds_data_n`| Output | 3 | `hdmi_clk_tmds` | Bus | Differential HDMI TMDS data negative lanes (Channels 0, 1, 2). |
| **30**| `rtc_clk` | Input | 1 | External | PosEdge | Real-Time Clock 32.768 kHz continuous reference clock. |
| **31**| `uart_tx` | Output | 5 | `clk` | High | UART 0..4 serial transmit output lines. |
| **32**| `uart_rx` | Input | 5 | `clk` | High | UART 0..4 serial receive input lines. |
| **33**| `can_tx` | Output | 2 | `clk` | Dominant Low | CAN 0..1 differential transmit driver lines. |
| **34**| `can_rx` | Input | 2 | `clk` | Dominant Low | CAN 0..1 differential receive receiver lines. |

---

## 9.3 Quality Assurance & Verification Traceability Matrix

The matrix below links every system feature directly to its verification artifacts, confirming absolute test traceability:

| Subsystem Feature | Verified Implementation Artifact | Verification Type | Testbench / Proof Location | Pass Criteria & Observed Outcome |
| :--- | :--- | :---: | :--- | :--- |
| **Core ISA (RV64IM)** | `backend/rv_core_top/rv_core_top.v` | Directed Simulation | `verification/performance/tb_titan_x_performance.v` | Multi-core boot: Matrix accumulation, Fibonacci, Cipher, Factorial verified in DDR4. |
| **Register File Isolation** | `backend/rv_regfile/rv_regfile.v` | Formal Z3 SMT-BMC | `formal/proofs/rv_regfile.smt2` | 25-cycle bounded proof: $x0 = 0$ invariant, RAW transparent forwarding, port isolation. |
| **Fetch Alignment & Redir** | `frontend/rv_fetch/rv_fetch.v` | Formal Z3 SMT-BMC | `formal/proofs/rv_fetch.smt2` | 20-cycle bounded proof: $PC \equiv 0 \pmod 4$, single-cycle branch redirect priority. |
| **Snoop Filter Consistency** | `memory/l2_cache_top/l2_snoop_filter.v`| Formal Z3 SMT-BMC | `formal/proofs/l2_snoop_filter.smt2` | 20-cycle bounded proof: Sharer bitmask consistency, MESI state transition determinism. |
| **Crossbar Grant Mutex** | `interconnect/axi4_crossbar/axi4_crossbar.v`| Formal Z3 SMT-BMC | `formal/proofs/axi4_crossbar.smt2` | 10-cycle bounded proof: $\sum 	ext{grant} \le 1$, zero write interleaving across masters. |
| **AXI4 Randomized Traffic** | `interconnect/axi4_crossbar/axi4_crossbar.v`| UVM Constrained-Rand| `verification/uvm/` | 100 randomized multi-burst sequences: 100% address coverage, 0 scoreboard errors. |
| **Core Line Coverage** | `backend/rv_core_top/rv_core_top.v` | Verilator Coverage | `coverage/rv_core_coverage.dat` | **>77.4% line coverage** across 1,092 instrumented pipeline points. |
| **Clock Gating Power** | `includes/stdcell_stubs.v` (`ICGX4`) | Directed Simulation | `coverage/tb_power_aware_clock_gate.v` | Dynamic switching power suppressed ($P=0$ W), glitch-free enable, DFT scan override. |
| **End-to-End SoC Top** | `top/titan_x_top/titan_x_top.v` | SoC Regression Suite| `top/titan_x_top/tb_titan_x_top.v` | **29/29 SoC integration tests passed (100%)**. |
