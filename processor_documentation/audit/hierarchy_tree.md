# SMVDU TITAN-X Authoritative System Hierarchy Tree

Generated from frozen synthesizable Verilog source netlists (`verilator_files.f`, `titan_x_top.v`, `rv_core_top.v`).

## Architectural Classification Legend
- `[ACTIVE-CONNECTED]`: Fully instantiated in active SoC netlist with active datapath and control interconnections.
- `[ACTIVE-PARTIAL]`: Instantiated in active hierarchy, but interface buses or memory arrays are partially tied off / unwired in the monolithic baseline.
- `[ACTIVE-TIEDOFF]`: Instantiated in active hierarchy with ports tied off to safe constant termination logic.
- `[MODULAR-UNINSTANTIATED]`: Fully verified synthesizable module present in repository and filelist; decoupled from current monolithic top-level netlist.
- `[CELL-STUB]`: Technology standard cell or simulation stub macro.
- `[VERIF-ONLY]`: Simulation testbench, verification harness, or assertion monitor.

---

```
titan_x_top (top/titan_x_top/titan_x_top.v) [ACTIVE-CONNECTED]
├── u_plic : plic (backend/plic/plic.v) [ACTIVE-CONNECTED]
├── u_crossbar : axi4_crossbar (interconnect/axi4_crossbar/axi4_crossbar.v) [ACTIVE-CONNECTED]
│   ├── 15 Master Ports (M00-M14)
│   └── 9 Slave Apertures (S00-S08)
├── u_boot_rom : axi_rom (top/axi_rom/axi_rom.v) [ACTIVE-CONNECTED] (Slave 2: 0x1000_0000, 256MB)
├── gen_cores[0].u_core : rv_core_top (backend/rv_core_top/rv_core_top.v) [ACTIVE-CONNECTED] (Hart 0: RV64IM+Zicsr)
│   ├── u_buf_flush1, u_buf_flush4 : BUFX4 (includes/stdcell_stubs.v) [CELL-STUB]
│   ├── u_fetch : rv_fetch (frontend/rv_fetch/rv_fetch.v) [ACTIVE-CONNECTED] (Master 00: imem)
│   ├── u_decode : rv_decode (frontend/rv_decode/rv_decode.v) [ACTIVE-CONNECTED]
│   │   ├── u_rf : rv_regfile (backend/rv_regfile/rv_regfile.v) [ACTIVE-CONNECTED]
│   │   └── u_buf1..u_buf5 : BUFX4 (includes/stdcell_stubs.v) [CELL-STUB]
│   ├── u_execute : rv_execute (backend/rv_execute/rv_execute.v) [ACTIVE-CONNECTED]
│   │   ├── u_csr : rv_csr (backend/rv_csr/rv_csr.v) [ACTIVE-CONNECTED]
│   │   └── u_buf_flush_ex1..u_buf_flush_ex4 : BUFX4 (includes/stdcell_stubs.v) [CELL-STUB]
│   ├── u_mem : rv_mem (backend/rv_mem/rv_mem.v) [ACTIVE-CONNECTED] (Master 04: dmem)
│   └── u_wb : rv_writeback (backend/rv_writeback/rv_writeback.v) [ACTIVE-CONNECTED]
├── gen_cores[1].u_core : rv_core_top (backend/rv_core_top/rv_core_top.v) [ACTIVE-CONNECTED] (Hart 1: RV64IM+Zicsr)
│   └── [Pipeline identical to Hart 0] (Master 01: imem, Master 05: dmem)
├── gen_cores[2].u_core : rv_core_top (backend/rv_core_top/rv_core_top.v) [ACTIVE-CONNECTED] (Hart 2: RV64IM+Zicsr)
│   └── [Pipeline identical to Hart 0] (Master 02: imem, Master 06: dmem)
├── gen_cores[3].u_core : rv_core_top (backend/rv_core_top/rv_core_top.v) [ACTIVE-CONNECTED] (Hart 3: RV64IM+Zicsr)
│   └── [Pipeline identical to Hart 0] (Master 03: imem, Master 07: dmem)
├── u_monitor : rv_monitor_core (backend/rv_monitor_core/rv_monitor_core.v) [ACTIVE-CONNECTED] (Hart 4: RV64IMAC)
│   ├── u_decode : rv_decode (frontend/rv_decode/rv_decode.v) [ACTIVE-CONNECTED]
│   │   └── u_rf : rv_regfile (backend/rv_regfile/rv_regfile.v) [ACTIVE-CONNECTED]
│   └── u_execute : rv_execute (backend/rv_execute/rv_execute.v) [ACTIVE-CONNECTED]
│       └── u_csr : rv_csr (backend/rv_csr/rv_csr.v) [ACTIVE-CONNECTED]
├── u_l2_cache : l2_cache_top (memory/l2_cache_top/l2_cache_top.v) [ACTIVE-PARTIAL]
│   ├── u_ctrl : l2_cache_ctrl (memory/l2_cache_ctrl/l2_cache_ctrl.v) [ACTIVE-PARTIAL]
│   ├── u_sram : sram_512kx8_180nm (memory/sram_512kx8_180nm/sram_512kx8_180nm.v) [ACTIVE-PARTIAL]
│   └── u_snoop_filter : l2_snoop_filter (memory/l2_snoop_filter/l2_snoop_filter.v) [ACTIVE-PARTIAL]
├── u_ddr_ctrl : ddr_ctrl_top (memory/ddr_ctrl_top/ddr_ctrl_top.v) [ACTIVE-CONNECTED] (Slave 0: 0x8000_0000, 2GB)
│   ├── u_sched : ddr_scheduler (memory/ddr_scheduler/ddr_scheduler.v) [ACTIVE-CONNECTED]
│   └── u_phy : ddr_phy_if (memory/ddr_phy_if/ddr_phy_if.v) [ACTIVE-CONNECTED]
├── u_axi2ahb : axi4_to_ahb (interconnect/axi4_to_ahb/axi4_to_ahb.v) [ACTIVE-CONNECTED] (Slave 1: 0x4000_0000, 256MB)
│   └── APB Peripherals (Demuxed via psel in titan_x_top.v:399-416)
│       ├── u_uart0 : uart_16550 (peripherals/uart_16550/uart_16550.v) [ACTIVE-CONNECTED] (0x4000_0000)
│       ├── u_uart1 : uart_16550 (peripherals/uart_16550/uart_16550.v) [ACTIVE-CONNECTED] (0x4000_1000)
│       ├── u_uart2 : uart_16550 (peripherals/uart_16550/uart_16550.v) [ACTIVE-CONNECTED] (0x4000_2000)
│       ├── u_uart3 : uart_16550 (peripherals/uart_16550/uart_16550.v) [ACTIVE-CONNECTED] (0x4000_3000)
│       ├── u_uart4 : uart_16550 (peripherals/uart_16550/uart_16550.v) [ACTIVE-CONNECTED] (0x4000_4000)
│       ├── u_rtc : rtc (peripherals/rtc/rtc.v) [ACTIVE-CONNECTED] (0x4001_0000)
│       ├── u_gem : gem_ethernet (peripherals/gem_ethernet/gem_ethernet.v) [ACTIVE-CONNECTED] (0x4002_0000, Master 10)
│       ├── u_usb : usb_otg (storage/usb_otg/usb_otg.v) [ACTIVE-CONNECTED] (0x4003_0000, Master 12)
│       ├── u_mipi : mipi_csi2_rx (video/mipi_csi2_rx/mipi_csi2_rx.v) [ACTIVE-CONNECTED] (0x4004_0000)
│       ├── u_isp : isp_pipeline (video/isp_pipeline/isp_pipeline.v) [ACTIVE-CONNECTED] (0x4005_0000)
│       ├── u_hdmi : hdmi_ctrl (video/hdmi_ctrl/hdmi_ctrl.v) [ACTIVE-CONNECTED] (0x4006_0000)
│       ├── u_drbg : drbg (security/drbg/drbg.v) [ACTIVE-CONNECTED] (0x4007_0000)
│       ├── u_aes : aes_engine (peripherals/aes_engine/aes_engine.v) [ACTIVE-CONNECTED] (0x4008_0000)
│       ├── u_envm : envm_ctrl (security/envm_ctrl/envm_ctrl.v) [ACTIVE-CONNECTED] (0x4009_0000)
│       ├── u_secure_boot : secure_boot (security/secure_boot/secure_boot.v) [ACTIVE-CONNECTED] (0x400A_0000)
│       ├── u_can0 : can_controller (peripherals/can_controller/can_controller.v) [ACTIVE-CONNECTED] (0x400B_0000)
│       └── u_can1 : can_controller (peripherals/can_controller/can_controller.v) [ACTIVE-CONNECTED] (0x400C_0000)
└── u_pcie : pcie_top (peripherals/pcie_top/pcie_top.v) [ACTIVE-CONNECTED] (Master 11)
    └── u_pipe_if : pcie_pipe_if (peripherals/pcie_pipe_if/pcie_pipe_if.v) [ACTIVE-CONNECTED]

========================================================================================
Verified Modular IP Library (Present in Repository & Fully Verified; Decoupled from Monolithic Top)
========================================================================================
├── rv_bpu (frontend/rv_bpu/rv_bpu.v) [MODULAR-UNINSTANTIATED]
├── rv_icache (frontend/rv_icache/rv_icache.v) [MODULAR-UNINSTANTIATED]
├── rv_fpu (backend/rv_fpu/rv_fpu.v) [MODULAR-UNINSTANTIATED]
├── rv_tlb (backend/rv_tlb/rv_tlb.v) [MODULAR-UNINSTANTIATED]
├── rv_ptw (backend/rv_ptw/rv_ptw.v) [MODULAR-UNINSTANTIATED]
├── rv_pmp (backend/rv_pmp/rv_pmp.v) [MODULAR-UNINSTANTIATED]
├── rv_mmu (backend/rv_mmu/rv_mmu.v) [MODULAR-UNINSTANTIATED]
├── rv_dcache (backend/rv_dcache/rv_dcache.v) [MODULAR-UNINSTANTIATED]
├── clint (backend/clint/clint.v) [MODULAR-UNINSTANTIATED]
├── rv_debug (backend/rv_debug/rv_debug.v) [MODULAR-UNINSTANTIATED]
├── sram_32x64_180nm (memory/sram_32x64_180nm/sram_32x64_180nm.v) [MODULAR-UNINSTANTIATED]
├── l2_tag_array (memory/l2_tag_array/l2_tag_array.v) [MODULAR-UNINSTANTIATED]
├── l2_data_array (memory/l2_data_array/l2_data_array.v) [MODULAR-UNINSTANTIATED]
├── axi4_burst_to_lite (interconnect/axi4_burst_to_lite.v) [MODULAR-UNINSTANTIATED]
├── interconnect_mpu (interconnect/interconnect_mpu/mpu.v) [MODULAR-UNINSTANTIATED]
├── mmu_arbiter (interconnect/mmu_arbiter/mmu_arbiter.v) [MODULAR-UNINSTANTIATED]
├── qos_controller (interconnect/qos_controller/qos_controller.v) [MODULAR-UNINSTANTIATED]
├── ahb_to_apb (interconnect/ahb_to_apb/ahb_to_apb.v) [MODULAR-UNINSTANTIATED]
├── apb_bridge (interconnect/apb_bridge/apb_bridge.v) [MODULAR-UNINSTANTIATED]
├── gpio_ctrl (peripherals/gpio_ctrl/gpio_ctrl.v) [MODULAR-UNINSTANTIATED]
├── watchdog_timer (peripherals/watchdog_timer/watchdog_timer.v) [MODULAR-UNINSTANTIATED]
├── spi_master (peripherals/spi_master/spi_master.v) [MODULAR-UNINSTANTIATED]
├── i2c_master (peripherals/i2c_master/i2c_master.v) [MODULAR-UNINSTANTIATED]
├── trng (peripherals/trng/trng.v) [MODULAR-UNINSTANTIATED]
├── sha256_engine (peripherals/sha256_engine/sha256_engine.v) [MODULAR-UNINSTANTIATED]
├── ecdsa_engine (security/ecdsa_engine/ecdsa_engine.v) [MODULAR-UNINSTANTIATED]
├── gem_sgmii_pcs (peripherals/gem_sgmii_pcs/gem_sgmii_pcs.v) [MODULAR-UNINSTANTIATED]
├── mmc_controller (storage/mmc_controller/mmc_controller.v) [MODULAR-UNINSTANTIATED]
├── qspi_controller (storage/qspi_controller/qspi_controller.v) [MODULAR-UNINSTANTIATED]
├── vdma (video/vdma/vdma.v) [MODULAR-UNINSTANTIATED]
├── cdc_sync (common/cdc_sync/cdc_sync.v) [MODULAR-UNINSTANTIATED]
├── fifo_sync (common/fifo_sync/fifo_sync.v) [MODULAR-UNINSTANTIATED]
├── fifo_async (common/fifo_async/fifo_async.v) [MODULAR-UNINSTANTIATED]
└── reset_sync (common/reset_sync/reset_sync.v) [MODULAR-UNINSTANTIATED]
```
