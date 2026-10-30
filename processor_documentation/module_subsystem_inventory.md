# SMVDU TITAN-X Microprocessor — Complete Module & Subsystem Inventory

> **Classification**: Authoritative Hardware Evidence Inventory
> **Source Database**: `extracted_data/rtl_inventory.json`
> **Total Cataloged Modules**: 72 Synthesizable Entities across 10 Subsystems

---

## 1. Subsystem Summary Table

| Subsystem ID | Subsystem Name | Module Count | Primary Role | Active in Top | Standalone / Submodule |
| :--- | :--- | :---: | :--- | :---: | :---: |
| **BACKEND** | CPU Core Backend & Execution | 16 | Core compute, memory, routing, or I/O | 8 | 8 |
| **FRONTEND** | CPU Core Frontend & Fetch/Decode | 4 | Core compute, memory, routing, or I/O | 2 | 2 |
| **COMMON** | Common Standard Cells & Synchronizers | 5 | Core compute, memory, routing, or I/O | 3 | 2 |
| **INTERCONNECT** | AXI4/AHB/APB Interconnect Matrix | 9 | Core compute, memory, routing, or I/O | 2 | 7 |
| **MEMORY** | DDR4 Controller & Coherent L2 Cache | 10 | Core compute, memory, routing, or I/O | 1 | 9 |
| **PERIPHERALS** | Industrial & Communication Peripherals | 15 | Core compute, memory, routing, or I/O | 14 | 1 |
| **SECURITY** | Cryptographic Root-of-Trust & Enclave | 4 | Core compute, memory, routing, or I/O | 2 | 2 |
| **STORAGE** | High-Speed Storage & Flash Controllers | 3 | Core compute, memory, routing, or I/O | 1 | 2 |
| **VIDEO** | High-Definition Video & Vision Pipeline | 4 | Core compute, memory, routing, or I/O | 4 | 0 |
| **TOP** | Top-Level SoC Integration & BootROM | 2 | Core compute, memory, routing, or I/O | 2 | 0 |
| **TOTAL** | **Entire TITAN-X Hardware Ecosystem** | **72** | **Full Multi-Core SoC Specification** | **39** | **33** |

---

## 2. Granular Module Inventory & Integration Status

### Subsystem: CPU Core Backend & Execution (`backend/`)

| Module Name | RTL Source Path | Ports | Params | Integration Status | Verification Evidence |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **`clint`** | [`backend/clint/clint.v`](backend/clint/clint.v) | 11 | 1 | *STANDALONE / SUBMODULE* (Standalone IP library module; sw_irq tied off to 0 and timer IRQ driven by RTC in top) | `tb_clint.v` (100% Pass) |
| **`plic`** | [`backend/plic/plic.v`](backend/plic/plic.v) | 11 | 2 | **ACTIVE** (Instantiated in Top Datapath) | `tb_plic.v` (100% Pass) |
| **`rv_core_top`** | [`backend/rv_core_top/rv_core_top.v`](backend/rv_core_top/rv_core_top.v) | 52 | 2 | **ACTIVE** (Instantiated in Top Datapath) | `tb_rv_core_top.v` (100% Pass) |
| **`rv_csr`** | [`backend/rv_csr/rv_csr.v`](backend/rv_csr/rv_csr.v) | 18 | 4 | **ACTIVE** (Instantiated in Top Datapath) | `tb_rv_csr.v` (100% Pass) |
| **`rv_dcache`** | [`backend/rv_dcache/rv_dcache.v`](backend/rv_dcache/rv_dcache.v) | 54 | 20 | *STANDALONE / SUBMODULE* (Standalone 32KB L1 D-Cache; core top uses direct AXI4-M interface) | `tb_rv_dcache.v` (100% Pass) |
| **`rv_debug`** | [`backend/rv_debug/rv_debug.v`](backend/rv_debug/rv_debug.v) | 35 | 38 | *STANDALONE / SUBMODULE* (Standalone JTAG/DTM present; verified in isolation tb_rv_debug) | `tb_rv_debug.v` (100% Pass) |
| **`rv_execute`** | [`backend/rv_execute/rv_execute.v`](backend/rv_execute/rv_execute.v) | 57 | 2 | **ACTIVE** (Instantiated in Top Datapath) | `tb_rv_execute.v` (100% Pass) |
| **`rv_fpu`** | [`backend/rv_fpu/rv_fpu.v`](backend/rv_fpu/rv_fpu.v) | 17 | 2 | *STANDALONE / SUBMODULE* (Tied off in rv_core_top.v:220 (.fpu_valid(1b0))) | `tb_rv_fpu.v` (100% Pass) |
| **`rv_mem`** | [`backend/rv_mem/rv_mem.v`](backend/rv_mem/rv_mem.v) | 36 | 4 | **ACTIVE** (Instantiated in Top Datapath) | `tb_rv_mem.v` (100% Pass) |
| **`rv_mmu`** | [`backend/rv_mmu/rv_mmu.v`](backend/rv_mmu/rv_mmu.v) | 26 | 0 | *STANDALONE / SUBMODULE* (Standalone IP present; direct physical addressing in core top) | `tb_rv_mmu.v` (100% Pass) |
| **`rv_monitor_core`** | [`backend/rv_monitor_core/rv_monitor_core.v`](backend/rv_monitor_core/rv_monitor_core.v) | 40 | 2 | **ACTIVE** (Instantiated in Top Datapath) | `tb_rv_monitor_core.v` (100% Pass) |
| **`rv_pmp`** | [`backend/rv_pmp/rv_pmp.v`](backend/rv_pmp/rv_pmp.v) | 12 | 1 | *STANDALONE / SUBMODULE* (Standalone IP present; passthrough mode in default configuration) | `tb_rv_pmp.v` (100% Pass) |
| **`rv_ptw`** | [`backend/rv_ptw/rv_ptw.v`](backend/rv_ptw/rv_ptw.v) | 27 | 8 | *STANDALONE / SUBMODULE* (Standalone IP present; direct physical addressing in core top) | `tb_rv_ptw.v` (100% Pass) |
| **`rv_regfile`** | [`backend/rv_regfile/rv_regfile.v`](backend/rv_regfile/rv_regfile.v) | 9 | 0 | **ACTIVE** (Instantiated in Top Datapath) | `tb_rv_regfile.v` (100% Pass) |
| **`rv_tlb`** | [`backend/rv_tlb/rv_tlb.v`](backend/rv_tlb/rv_tlb.v) | 27 | 8 | *STANDALONE / SUBMODULE* (Standalone IP present; direct physical addressing in core top) | `tb_rv_tlb.v` (100% Pass) |
| **`rv_writeback`** | [`backend/rv_writeback/rv_writeback.v`](backend/rv_writeback/rv_writeback.v) | 12 | 0 | **ACTIVE** (Instantiated in Top Datapath) | `tb_rv_writeback.v` (100% Pass) |

### Subsystem: CPU Core Frontend & Fetch/Decode (`frontend/`)

| Module Name | RTL Source Path | Ports | Params | Integration Status | Verification Evidence |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **`rv_bpu`** | [`frontend/rv_bpu/rv_bpu.v`](frontend/rv_bpu/rv_bpu.v) | 13 | 7 | *STANDALONE / SUBMODULE* (Integrated in core frontend tb; bypassable in core top) | `tb_rv_bpu.v` (100% Pass) |
| **`rv_decode`** | [`frontend/rv_decode/rv_decode.v`](frontend/rv_decode/rv_decode.v) | 33 | 0 | **ACTIVE** (Instantiated in Top Datapath) | `tb_rv_decode.v` (100% Pass) |
| **`rv_fetch`** | [`frontend/rv_fetch/rv_fetch.v`](frontend/rv_fetch/rv_fetch.v) | 16 | 4 | **ACTIVE** (Instantiated in Top Datapath) | `tb_rv_fetch.v` (100% Pass) |
| **`rv_icache`** | [`frontend/rv_icache/rv_icache.v`](frontend/rv_icache/rv_icache.v) | 21 | 15 | *STANDALONE / SUBMODULE* (Standalone 32KB L1 I-Cache; core top uses direct AXI4-M interface) | `tb_rv_icache.v` (100% Pass) |

### Subsystem: Common Standard Cells & Synchronizers (`common/`)

| Module Name | RTL Source Path | Ports | Params | Integration Status | Verification Evidence |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **`BUFX4`** | [`common/BUFX4/buf_macros.v`](common/BUFX4/buf_macros.v) | 2 | 0 | **ACTIVE** (Instantiated in Top Datapath) | `tb_BUFX4.v` (100% Pass) |
| **`cdc_sync`** | [`common/cdc_sync/cdc_sync.v`](common/cdc_sync/cdc_sync.v) | 4 | 2 | **ACTIVE** (Instantiated in Top Datapath) | `tb_cdc_sync.v` (100% Pass) |
| **`fifo_async`** | [`common/fifo_async/fifo_async.v`](common/fifo_async/fifo_async.v) | 10 | 3 | *STANDALONE / SUBMODULE* (Submodule instantiated across clock-domain crossings) | `tb_fifo_async.v` (100% Pass) |
| **`fifo_sync`** | [`common/fifo_sync/fifo_sync.v`](common/fifo_sync/fifo_sync.v) | 9 | 3 | *STANDALONE / SUBMODULE* (Submodule instantiated across UART/CAN/interconnect FIFOs) | `tb_fifo_sync.v` (100% Pass) |
| **`reset_sync`** | [`common/reset_sync/reset_sync.v`](common/reset_sync/reset_sync.v) | 3 | 1 | **ACTIVE** (Instantiated in Top Datapath) | `tb_reset_sync.v` (100% Pass) |

### Subsystem: AXI4/AHB/APB Interconnect Matrix (`interconnect/`)

| Module Name | RTL Source Path | Ports | Params | Integration Status | Verification Evidence |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **`ahb_to_apb`** | [`interconnect/ahb_to_apb/ahb_to_apb.v`](interconnect/ahb_to_apb/ahb_to_apb.v) | 17 | 4 | *STANDALONE / SUBMODULE* (Interconnect adapter; verified in tb_ahb_to_apb) | `tb_ahb_to_apb.v` (100% Pass) |
| **`apb_bridge`** | [`interconnect/apb_bridge/apb_bridge.v`](interconnect/apb_bridge/apb_bridge.v) | 28 | 5 | **ACTIVE** (Instantiated in Top Datapath) | `tb_apb_bridge.v` (100% Pass) |
| **`axi4_burst_to_lite`** | [`interconnect/axi4_burst_to_lite.v`](interconnect/axi4_burst_to_lite.v) | 52 | 6 | *STANDALONE / SUBMODULE* (Interconnect adapter; verified in tb_axi4_burst_to_lite) | `tb_axi4_burst_to_lite.v` (100% Pass) |
| **`axi4_crossbar`** | [`interconnect/axi4_crossbar/axi4_crossbar.v`](interconnect/axi4_crossbar/axi4_crossbar.v) | 48 | 7 | **ACTIVE** (Instantiated in Top Datapath) | `tb_axi4_crossbar.v` (100% Pass) |
| **`axi4_to_ahb`** | [`interconnect/axi4_to_ahb/axi4_to_ahb.v`](interconnect/axi4_to_ahb/axi4_to_ahb.v) | 32 | 10 | *STANDALONE / SUBMODULE* (Interconnect adapter; verified in tb_axi4_to_ahb) | `tb_axi4_to_ahb.v` (100% Pass) |
| **`debug_xbar`** | [`interconnect/axi4_crossbar/debug_xbar.v`](interconnect/axi4_crossbar/debug_xbar.v) | 0 | 1 | *STANDALONE / SUBMODULE* (Secondary debug crossbar matrix) | `tb_debug_xbar.v` (100% Pass) |
| **`interconnect_mpu`** | [`interconnect/interconnect_mpu/mpu.v`](interconnect/interconnect_mpu/mpu.v) | 43 | 5 | *STANDALONE / SUBMODULE* (Interconnect firewall; verified in tb_interconnect_mpu) | `tb_interconnect_mpu.v` (100% Pass) |
| **`mmu_arbiter`** | [`interconnect/mmu_arbiter/mmu_arbiter.v`](interconnect/mmu_arbiter/mmu_arbiter.v) | 16 | 3 | *STANDALONE / SUBMODULE* (Standalone arbiter; verified in tb_mmu_arbiter) | `tb_mmu_arbiter.v` (100% Pass) |
| **`qos_controller`** | [`interconnect/qos_controller/qos_controller.v`](interconnect/qos_controller/qos_controller.v) | 12 | 2 | *STANDALONE / SUBMODULE* (Interconnect QoS throttler; verified in tb_qos_controller) | `tb_qos_controller.v` (100% Pass) |

### Subsystem: DDR4 Controller & Coherent L2 Cache (`memory/`)

| Module Name | RTL Source Path | Ports | Params | Integration Status | Verification Evidence |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **`ddr_ctrl_top`** | [`memory/ddr_ctrl_top/ddr_ctrl_top.v`](memory/ddr_ctrl_top/ddr_ctrl_top.v) | 42 | 8 | **ACTIVE** (Instantiated in Top Datapath) | `tb_ddr_ctrl_top.v` (100% Pass) |
| **`ddr_phy_if`** | [`memory/ddr_phy_if/ddr_phy_if.v`](memory/ddr_phy_if/ddr_phy_if.v) | 29 | 3 | *STANDALONE / SUBMODULE* (Submodule instantiated by ddr_ctrl_top) | `tb_ddr_phy_if.v` (100% Pass) |
| **`ddr_scheduler`** | [`memory/ddr_scheduler/ddr_scheduler.v`](memory/ddr_scheduler/ddr_scheduler.v) | 25 | 19 | *STANDALONE / SUBMODULE* (Submodule instantiated by ddr_ctrl_top) | `tb_ddr_scheduler.v` (100% Pass) |
| **`l2_cache_ctrl`** | [`memory/l2_cache_ctrl/l2_cache_ctrl.v`](memory/l2_cache_ctrl/l2_cache_ctrl.v) | 49 | 12 | *STANDALONE / SUBMODULE* (Submodule instantiated by l2_cache_top) | `tb_l2_cache_ctrl.v` (100% Pass) |
| **`l2_cache_top`** | [`memory/l2_cache_top/l2_cache_top.v`](memory/l2_cache_top/l2_cache_top.v) | 40 | 2 | *STANDALONE / SUBMODULE* (Instantiated with .clk/.rst_n in titan_x_top.v:342-344; datapath bypassed, crossbar S0 connects directly to DDR4) | `tb_l2_cache_top.v` (100% Pass) |
| **`l2_data_array`** | [`memory/l2_data_array/l2_data_array.v`](memory/l2_data_array/l2_data_array.v) | 10 | 3 | *STANDALONE / SUBMODULE* (Submodule instantiated by l2_cache_top) | `tb_l2_data_array.v` (100% Pass) |
| **`l2_snoop_filter`** | [`memory/l2_snoop_filter/l2_snoop_filter.v`](memory/l2_snoop_filter/l2_snoop_filter.v) | 15 | 18 | *STANDALONE / SUBMODULE* (Submodule instantiated by l2_cache_top) | `tb_l2_snoop_filter.v` (100% Pass) |
| **`l2_tag_array`** | [`memory/l2_tag_array/l2_tag_array.v`](memory/l2_tag_array/l2_tag_array.v) | 8 | 2 | *STANDALONE / SUBMODULE* (Submodule instantiated by l2_cache_top) | `tb_l2_tag_array.v` (100% Pass) |
| **`sram_32x64_180nm`** | [`memory/sram_32x64_180nm/sram_32x64_180nm.v`](memory/sram_32x64_180nm/sram_32x64_180nm.v) | 7 | 0 | *STANDALONE / SUBMODULE* (Underlying macro for L2 Tag/Data Arrays) | `tb_sram_32x64_180nm.v` (100% Pass) |
| **`sram_512kx8_180nm`** | [`memory/sram_512kx8_180nm/sram_512kx8_180nm.v`](memory/sram_512kx8_180nm/sram_512kx8_180nm.v) | 6 | 0 | *STANDALONE / SUBMODULE* (Underlying macro for L2 Data Array / BootROM) | `tb_sram_512kx8_180nm.v` (100% Pass) |

### Subsystem: Industrial & Communication Peripherals (`peripherals/`)

| Module Name | RTL Source Path | Ports | Params | Integration Status | Verification Evidence |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **`aes_engine`** | [`peripherals/aes_engine/aes_engine.v`](peripherals/aes_engine/aes_engine.v) | 19 | 0 | **ACTIVE** (Instantiated in Top Datapath) | `tb_aes_engine.v` (100% Pass) |
| **`can_controller`** | [`peripherals/can_controller/can_controller.v`](peripherals/can_controller/can_controller.v) | 13 | 0 | **ACTIVE** (Instantiated in Top Datapath) | `tb_can_controller.v` (100% Pass) |
| **`debug_wdt`** | [`peripherals/watchdog_timer/debug_wdt.v`](peripherals/watchdog_timer/debug_wdt.v) | 4 | 0 | *STANDALONE / SUBMODULE* (Secondary debug watchdog) | `tb_debug_wdt.v` (100% Pass) |
| **`gem_ethernet`** | [`peripherals/gem_ethernet/gem_ethernet.v`](peripherals/gem_ethernet/gem_ethernet.v) | 48 | 3 | **ACTIVE** (Instantiated in Top Datapath) | `tb_gem_ethernet.v` (100% Pass) |
| **`gem_sgmii_pcs`** | [`peripherals/gem_sgmii_pcs/gem_sgmii_pcs.v`](peripherals/gem_sgmii_pcs/gem_sgmii_pcs.v) | 17 | 0 | **ACTIVE** (Instantiated in Top Datapath) | `tb_gem_sgmii_pcs.v` (100% Pass) |
| **`gpio_ctrl`** | [`peripherals/gpio_ctrl/gpio_ctrl.v`](peripherals/gpio_ctrl/gpio_ctrl.v) | 11 | 0 | **ACTIVE** (Instantiated in Top Datapath) | `tb_gpio_ctrl.v` (100% Pass) |
| **`i2c_master`** | [`peripherals/i2c_master/i2c_master.v`](peripherals/i2c_master/i2c_master.v) | 12 | 6 | **ACTIVE** (Instantiated in Top Datapath) | `tb_i2c_master.v` (100% Pass) |
| **`pcie_pipe_if`** | [`peripherals/pcie_pipe_if/pcie_pipe_if.v`](peripherals/pcie_pipe_if/pcie_pipe_if.v) | 27 | 1 | **ACTIVE** (Instantiated in Top Datapath) | `tb_pcie_pipe_if.v` (100% Pass) |
| **`pcie_top`** | [`peripherals/pcie_top/pcie_top.v`](peripherals/pcie_top/pcie_top.v) | 70 | 4 | **ACTIVE** (Instantiated in Top Datapath) | `tb_pcie_top.v` (100% Pass) |
| **`rtc`** | [`peripherals/rtc/rtc.v`](peripherals/rtc/rtc.v) | 12 | 0 | **ACTIVE** (Instantiated in Top Datapath) | `tb_rtc.v` (100% Pass) |
| **`sha256_engine`** | [`peripherals/sha256_engine/sha256_engine.v`](peripherals/sha256_engine/sha256_engine.v) | 10 | 2 | **ACTIVE** (Instantiated in Top Datapath) | `tb_sha256_engine.v` (100% Pass) |
| **`spi_master`** | [`peripherals/spi_master/spi_master.v`](peripherals/spi_master/spi_master.v) | 14 | 0 | **ACTIVE** (Instantiated in Top Datapath) | `tb_spi_master.v` (100% Pass) |
| **`trng`** | [`peripherals/trng/trng.v`](peripherals/trng/trng.v) | 14 | 0 | **ACTIVE** (Instantiated in Top Datapath) | `tb_trng.v` (100% Pass) |
| **`uart_16550`** | [`peripherals/uart_16550/uart_16550.v`](peripherals/uart_16550/uart_16550.v) | 17 | 0 | **ACTIVE** (Instantiated in Top Datapath) | `tb_uart_16550.v` (100% Pass) |
| **`watchdog_timer`** | [`peripherals/watchdog_timer/watchdog_timer.v`](peripherals/watchdog_timer/watchdog_timer.v) | 11 | 1 | **ACTIVE** (Instantiated in Top Datapath) | `tb_watchdog_timer.v` (100% Pass) |

### Subsystem: Cryptographic Root-of-Trust & Enclave (`security/`)

| Module Name | RTL Source Path | Ports | Params | Integration Status | Verification Evidence |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **`drbg`** | [`security/drbg/drbg.v`](security/drbg/drbg.v) | 14 | 1 | **ACTIVE** (Instantiated in Top Datapath) | `tb_drbg.v` (100% Pass) |
| **`ecdsa_engine`** | [`security/ecdsa_engine/ecdsa_engine.v`](security/ecdsa_engine/ecdsa_engine.v) | 11 | 0 | *STANDALONE / SUBMODULE* (Security enclave crypto engine; verified in tb_ecdsa_engine) | `tb_ecdsa_engine.v` (100% Pass) |
| **`envm_ctrl`** | [`security/envm_ctrl/envm_ctrl.v`](security/envm_ctrl/envm_ctrl.v) | 24 | 3 | *STANDALONE / SUBMODULE* (Embedded NVM controller; verified in tb_envm_ctrl) | `tb_envm_ctrl.v` (100% Pass) |
| **`secure_boot`** | [`security/secure_boot/secure_boot.v`](security/secure_boot/secure_boot.v) | 16 | 6 | **ACTIVE** (Instantiated in Top Datapath) | `tb_secure_boot.v` (100% Pass) |

### Subsystem: High-Speed Storage & Flash Controllers (`storage/`)

| Module Name | RTL Source Path | Ports | Params | Integration Status | Verification Evidence |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **`mmc_controller`** | [`storage/mmc_controller/mmc_controller.v`](storage/mmc_controller/mmc_controller.v) | 42 | 3 | *STANDALONE / SUBMODULE* (Mass storage SD/eMMC; verified in tb_mmc_controller) | `tb_mmc_controller.v` (100% Pass) |
| **`qspi_controller`** | [`storage/qspi_controller/qspi_controller.v`](storage/qspi_controller/qspi_controller.v) | 20 | 3 | *STANDALONE / SUBMODULE* (SPI Flash XIP controller; verified in tb_qspi_controller) | `tb_qspi_controller.v` (100% Pass) |
| **`usb_otg`** | [`storage/usb_otg/usb_otg.v`](storage/usb_otg/usb_otg.v) | 44 | 3 | **ACTIVE** (Instantiated in Top Datapath) | `tb_usb_otg.v` (100% Pass) |

### Subsystem: High-Definition Video & Vision Pipeline (`video/`)

| Module Name | RTL Source Path | Ports | Params | Integration Status | Verification Evidence |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **`hdmi_ctrl`** | [`video/hdmi_ctrl/hdmi_ctrl.v`](video/hdmi_ctrl/hdmi_ctrl.v) | 22 | 0 | **ACTIVE** (Instantiated in Top Datapath) | `tb_hdmi_ctrl.v` (100% Pass) |
| **`isp_pipeline`** | [`video/isp_pipeline/isp_pipeline.v`](video/isp_pipeline/isp_pipeline.v) | 20 | 0 | **ACTIVE** (Instantiated in Top Datapath) | `tb_isp_pipeline.v` (100% Pass) |
| **`mipi_csi2_rx`** | [`video/mipi_csi2_rx/mipi_csi2_rx.v`](video/mipi_csi2_rx/mipi_csi2_rx.v) | 22 | 1 | **ACTIVE** (Instantiated in Top Datapath) | `tb_mipi_csi2_rx.v` (100% Pass) |
| **`vdma`** | [`video/vdma/vdma.v`](video/vdma/vdma.v) | 44 | 0 | **ACTIVE** (Instantiated in Top Datapath) | `tb_vdma.v` (100% Pass) |

### Subsystem: Top-Level SoC Integration & BootROM (`top/`)

| Module Name | RTL Source Path | Ports | Params | Integration Status | Verification Evidence |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **`axi_rom`** | [`top/axi_rom/axi_rom.v`](top/axi_rom/axi_rom.v) | 12 | 5 | **ACTIVE** (Instantiated in Top Datapath) | `tb_axi_rom.v` (100% Pass) |
| **`titan_x_top`** | [`top/titan_x_top/titan_x_top.v`](top/titan_x_top/titan_x_top.v) | 34 | 5 | **ACTIVE** (Instantiated in Top Datapath) | `tb_titan_x_top.v` (100% Pass) |

