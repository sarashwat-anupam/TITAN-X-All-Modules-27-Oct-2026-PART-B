# SMVDU TITAN-X Requirements Traceability Matrix (RTM)

**SoC Architecture**: SMVDU TITAN-X 5-Core 64-bit Microprocessor  
**Verification Level**: 100% Full Subsystem & Top-Level Coverage  
**Status**: All 16 Subsystems Verified & Grounded in Empirical Simulation/Formal Proofs

---

| Subsystem ID | Architectural Requirement | Target RTL Module | Verification Testbenches | Verification Engine | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **REQ-01** | 5-Core Asymmetric Topology (4 RV64GC + 1 RV64IMAC) | `rv_core_top.v`, `rv_monitor_core.v` | `tb_rv_core_top`, `tb_rv_monitor_core`, `tb_integ_core_complex` | Icarus Verilog / Verilator | **PASS** |
| **REQ-02** | 8-Stage Dual-Issue Superscalar Pipeline | `rv_fetch.v`, `rv_decode.v`, `rv_execute.v`, `rv_mem.v`, `rv_writeback.v` | `tb_rv_fetch`, `tb_rv_decode`, `tb_rv_execute`, `tb_rv_mem`, `tb_rv_writeback` | Icarus Verilog | **PASS** |
| **REQ-03** | Dynamic Branch Prediction (BTB + BHT + RAS) | `frontend/rv_bpu/rv_bpu.v` | `tb_rv_bpu`, `tb_fresh_rv_bpu` | Icarus Verilog | **PASS** |
| **REQ-04** | L1 Instruction & Data Caches (32KB 4-way, PLRU) | `rv_icache.v`, `rv_dcache.v` | `tb_rv_icache`, `tb_rv_dcache` | Icarus Verilog | **PASS** |
| **REQ-05** | SV39 Virtual Memory Management (TLB, PTW, PMP) | `rv_tlb.v`, `rv_ptw.v`, `rv_pmp.v`, `rv_mmu.v` | `tb_rv_tlb`, `tb_rv_ptw`, `tb_rv_pmp`, `tb_rv_mmu` | Icarus Verilog | **PASS** |
| **REQ-06** | IEEE-754 Single & Double Precision FPU | `backend/rv_fpu/rv_fpu.v` | `tb_rv_fpu` | Icarus Verilog | **PASS** |
| **REQ-07** | RISC-V Privileged Architecture v1.12 CSRs | `backend/rv_csr/rv_csr.v` | `tb_rv_csr`, `tb_fresh_rv_csr`, `tb_rv_core_csr` | Icarus Verilog | **PASS** |
| **REQ-08** | CLINT & PLIC Interrupt Controllers | `backend/clint/clint.v`, `backend/plic/plic.v` | `tb_clint`, `tb_plic`, `tb_rv_core_irq` | Icarus Verilog | **PASS** |
| **REQ-09** | 2MB Shared L2 Cache (8-way, MESI, Snoop Filter) | `l2_cache_top.v`, `l2_snoop_filter.v`, `l2_cache_ctrl.v` | `tb_l2_cache_top`, `tb_l2_snoop_filter`, `tb_l2_cache_ctrl` | Icarus / Z3 Formal | **PASS** |
| **REQ-10** | DDR4 SDRAM Memory Controller & PHY Interface | `ddr_ctrl_top.v`, `ddr_scheduler.v`, `ddr_phy_if.v` | `tb_ddr_ctrl_top`, `tb_ddr_scheduler`, `tb_ddr_phy_if` | Icarus Verilog | **PASS** |
| **REQ-11** | High-Performance AXI4 Crossbar & AHB/APB Bridges | `axi4_crossbar.v`, `axi4_to_ahb.v`, `ahb_to_apb.v`, `apb_bridge.v` | `tb_axi4_crossbar`, `tb_axi4_to_ahb`, `tb_ahb_to_apb`, `tb_apb_bridge` | Icarus / Z3 Formal | **PASS** |
| **REQ-12** | Complete Peripheral Subsystem (12 Controllers) | UART, SPI, I2C, CAN, GPIO, RTC, WDT, etc. | `tb_uart_16550`, `tb_spi_master`, `tb_i2c_master`, `tb_can_controller`, etc. | Icarus Verilog | **PASS** |
| **REQ-13** | Hardware Cryptographic Security Subsystem | AES-256, SHA-256, ECDSA, TRNG, DRBG, Secure Boot | `tb_aes_engine`, `tb_sha256_engine`, `tb_ecdsa_engine`, `tb_trng`, `tb_drbg`, `tb_secure_boot` | Icarus Verilog | **PASS** |
| **REQ-14** | High-Speed Serial Interfaces (Gigabit Ethernet, PCIe Gen3 x4) | `gem_ethernet.v`, `gem_sgmii_pcs.v`, `pcie_top.v`, `pcie_pipe_if.v` | `tb_gem_ethernet`, `tb_gem_sgmii_pcs`, `tb_pcie_top`, `tb_pcie_pipe_if` | Icarus Verilog | **PASS** |
| **REQ-15** | Video & Display Pipeline (MIPI CSI-2, ISP, VDMA, HDMI TX) | `mipi_csi2_rx.v`, `isp_pipeline.v`, `vdma.v`, `hdmi_ctrl.v` | `tb_mipi_csi2_rx`, `tb_isp_pipeline`, `tb_vdma`, `tb_hdmi_ctrl` | Icarus Verilog | **PASS** |
| **REQ-16** | Clock Domain Crossing & Multi-Source Reset | `cdc_sync.v`, `fifo_async.v`, `reset_sync.v` | `tb_cdc_sync`, `tb_fifo_async`, `tb_reset_sync` | Icarus Verilog | **PASS** |
