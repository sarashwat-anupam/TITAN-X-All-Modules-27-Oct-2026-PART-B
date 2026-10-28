# Part II: Chip Architecture & Interconnect Topology

## 2.1 Monolithic SoC Top-Level Hierarchy (`titan_x_top`)

The **SMVDU TITAN-X SoC** integrates a 64-bit heterogeneous multi-core processor cluster, a high-throughput system crossbar, main memory and boot controllers, and an extensive suite of industrial communications, video, and cryptographic accelerators into a monolithic top-level module ([`top/titan_x_top/titan_x_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v)).

The architecture partitions system responsibilities between the high-throughput application computing cluster, dedicated hardware protocol engines, and security coprocessors:

```mermaid
flowchart TB
    subgraph Masters["AXI4 Bus Masters (Initiators)"]
        direction TB
        subgraph Cores["Heterogeneous Compute Cluster (Harts 0..4)"]
            direction LR
            C0["Hart 0: RV64IM<br/>M0: Fetch | M4: Data"] --- C1["Hart 1: RV64IM<br/>M1: Fetch | M5: Data"] --- C2["Hart 2: RV64IM<br/>M2: Fetch | M6: Data"] --- C3["Hart 3: RV64IM<br/>M3: Fetch | M7: Data"] --- C4["Hart 4: RV64IMAC<br/>M8: Fetch | M9: Data"]
        end
        subgraph DMA["High-Speed DMA Initiators"]
            direction LR
            DM10["GbE MAC<br/>M10 (DMA)"] --- DM11["PCIe Gen2<br/>M11 (DMA)"] --- DM12["USB 2.0 OTG<br/>M12 (DMA)"] --- DM_UN["M13 & M14<br/>(Tied Low in RTL)"]
        end
    end

    subgraph Fabric["System Interconnect Matrix"]
        XBAR["15-Master x 9-Slave Non-Blocking AXI4 Crossbar (axi4_crossbar.v)<br/>64-bit Data Bus | 40-bit Physical Address | Queue-Based Tracking"]
    end

    subgraph Targets["AXI4 Bus Slaves (Targets)"]
        direction TB
        subgraph Memory["Main Memory & Boot Slaves"]
            direction LR
            S0["Slave 0: DDR4 SDRAM Controller<br/>0x8000_0000 - 0xFFFF_FFFF (2GB)"] --- S2["Slave 2: On-Chip BootROM<br/>0x1000_0000 - 0x1FFF_FFFF (256MB)"]
        end
        subgraph APB["Slave 1: Synchronous APB Peripheral Bridge (0x4000_0000)"]
            direction LR
            P_UART["5x 16550 UARTs<br/>(0x4000_0000..4000)"] --- P_CAN["2x CAN 2.0B<br/>(0x400B..400C)"] --- P_RTC["32.768 kHz RTC<br/>(Drives timer_irq)"] --- P_SEC["Crypto Enclave<br/>(AES, DRBG, Boot)"] --- P_VID["Video Control<br/>(MIPI, ISP, HDMI)"]
        end
        subgraph Unmapped["Slaves 3..8: Unmapped Space"]
            DEC["Hardware DECERR Responders<br/>(Slaves 3-8 return 2'b11 DECERR & 0xDEAD_DEAD_DEAD_DEAD)"]
        end
    end

    Cores ==>|M0..M9| XBAR
    DMA ==>|M10..M12| XBAR
    XBAR ==>|S0| S0
    XBAR ==>|S1| APB
    XBAR ==>|S2| S2
    XBAR ==>|S3..S8| DEC
```

---

## 2.2 Heterogeneous Multi-Core Processing Cluster (Harts 0..4)

The processor compute cluster consists of five 64-bit RISC-V cores instantiated in [`top/titan_x_top/titan_x_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L241-L330):

```mermaid
flowchart TB
    subgraph Cluster["Heterogeneous Multi-Core Processing Cluster (5 Cores)"]
        direction TB
        subgraph AppCores["Application Compute Cores (Harts 0..3: RV64IM + Zicsr)"]
            direction LR
            H0["<b>Hart 0</b><br/>RV64IM + Zicsr<br/>M0: IF (AXI-RO)<br/>M4: MEM (AXI-RW)<br/>IRQ: PLIC[0,1] / RTC[0]"]
            H1["<b>Hart 1</b><br/>RV64IM + Zicsr<br/>M1: IF (AXI-RO)<br/>M5: MEM (AXI-RW)<br/>IRQ: PLIC[2,3] / RTC[1]"]
            H2["<b>Hart 2</b><br/>RV64IM + Zicsr<br/>M2: IF (AXI-RO)<br/>M6: MEM (AXI-RW)<br/>IRQ: PLIC[4,5] / RTC[2]"]
            H3["<b>Hart 3</b><br/>RV64IM + Zicsr<br/>M3: IF (AXI-RO)<br/>M7: MEM (AXI-RW)<br/>IRQ: PLIC[6,7] / RTC[3]"]
        end

        subgraph MonCore["Dedicated Telemetry & Security Monitor Core (Hart 4: RV64IMAC)"]
            direction LR
            H4["<b>Hart 4 (Monitor)</b><br/>RV64IMAC Privileged Machine Mode<br/>M8: IF (AXI-RO) | M9: MEM (AXI-RW)<br/>IRQ: PLIC[8,9] / RTC[4]<br/>Direct Cryptographic & Health Telemetry Access"]
        end

        subgraph CtrlSignals["Control & Interrupt Distribution"]
            direction LR
            RST["core_rst_n<br/>(Gated by Secure Boot)"]
            RTC_IN["timer_irq[4:0]<br/>(Real-Time Clock)"]
            PLIC_IN["irq_m_ext[4:0] & irq_s_ext[4:0]<br/>(PLIC 186-Source Fabric)"]
            SW_IN["sw_irq[4:0] = 5'h0<br/>(Tied Statically Low in RTL)"]
        end
    end

    CtrlSignals ==> AppCores
    CtrlSignals ==> MonCore
```

### 1. Application Processing Cores (Harts 0..3)
- **RTL Module**: [`backend/rv_core_top/rv_core_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_core_top/rv_core_top.v)
- **Implemented ISA**: **RV64IM + Zicsr** [RTL-confirmed].
  - `I` Base: 64-bit integer instruction set with 32 general-purpose registers (x0 hardwired to 0).
  - `M` Extension: Hardware multiplication via Radix-4 Booth multiplier (3-cycle latency) and division via 64-cycle bit-serial restoring divider.
  - `Zicsr`: Full Machine and Supervisor privileged Control and Status Registers (`rv_csr.v`).
- **RTL Evidence on Excluded Extensions**:
  - `C` (Compressed Instructions): Not implemented in core decode. In `backend/rv_csr/rv_csr.v:69-72`, the `misa` register hardcodes `MISA_RV64IM = (2<<62) | (1<<12) | (1<<8)`. Bit 2 ('C') is explicitly 0. Instructions must be 32-bit aligned.
  - `F / D` (Single/Double Precision Floating-Point): In `backend/rv_core_top/rv_core_top.v:220`, the floating-point execution inputs to `rv_execute` are statically grounded:
    ```verilog
    .fpu_result(64'h0),
    .fpu_valid(1'b0),
    .fpu_done(1'b0),
    ```
    While `backend/rv_fpu/rv_fpu.v` exists as a verified standalone IP in the repository, it is not wired into the `rv_core_top` datapath.
  - Virtual Memory (`Sv39 MMU/TLB/PTW`) & `PMP`: Standalone IP modules exist in the repository but are bypassed in `rv_core_top.v`. Physical addresses generated by the core pass directly to the memory stage.
- **Pipeline Organization**: 5-stage classic in-order pipeline:
  1. Fetch (`rv_fetch.v`): Issues 64-bit aligned instruction fetch requests over AXI4.
  2. Decode (`rv_decode.v`): Generates ALU opcodes, register read addresses, immediate constants, and control flags.
  3. Execute (`rv_execute.v`): Integrates 64-bit ALU (`rv_alu.v`), Radix-4 multiplier (`rv_multiplier.v`), and divider (`rv_divider.v`).
  4. Memory (`rv_mem.v`): Manages load/store data alignment, sign extension, and AXI4 handshakes.
  5. Writeback (`rv_writeback.v`): Commits results to the 32x64-bit dual-read single-write register file (`rv_regfile.v`).
- **Core Memory Interfaces**: Directly coupled uncached AXI4 master interfaces. Each core exposes separate 64-bit read-only instruction fetch (`imem`) and 64-bit read/write data memory (`dmem`) AXI4 master channels.

### 2. Telemetry & Security Monitor Core (Hart 4)
- **RTL Module**: [`backend/rv_monitor_core/rv_monitor_core.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_monitor_core/rv_monitor_core.v)
- **Implemented ISA**: **RV64IMAC** [RTL-confirmed].
- **Microarchitectural Role**: Hart 4 executes in dedicated Machine mode to monitor core execution health, process security telemetry from the cryptographic enclave, manage key provisioning, and implement power/thermal monitoring algorithms without interfering with application OS scheduling.

---

## 2.3 Non-Blocking 15x9 AXI4 Interconnect Switch Matrix

The central system fabric is governed by [`common/axi4_crossbar/axi4_crossbar.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/common/axi4_crossbar/axi4_crossbar.v). The switch matrix supports non-blocking concurrent data transfers between independent master-slave pairs using separate read and write channels.

### Master Port Allocation (15 Masters)
| Port ID | Connected Master Entity | Access Type | Data Width | Address Width | Connection Status in Top-Level RTL |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **M0** | Core 0 Instruction Fetch (`imem`) | Read-Only | 64-bit | 40-bit | Integrated (`u_core[0]`) [RTL-confirmed] |
| **M1** | Core 1 Instruction Fetch (`imem`) | Read-Only | 64-bit | 40-bit | Integrated (`u_core[1]`) [RTL-confirmed] |
| **M2** | Core 2 Instruction Fetch (`imem`) | Read-Only | 64-bit | 40-bit | Integrated (`u_core[2]`) [RTL-confirmed] |
| **M3** | Core 3 Instruction Fetch (`imem`) | Read-Only | 64-bit | 40-bit | Integrated (`u_core[3]`) [RTL-confirmed] |
| **M4** | Core 0 Data Memory (`dmem`) | Read/Write | 64-bit | 40-bit | Integrated (`u_core[0]`) [RTL-confirmed] |
| **M5** | Core 1 Data Memory (`dmem`) | Read/Write | 64-bit | 40-bit | Integrated (`u_core[1]`) [RTL-confirmed] |
| **M6** | Core 2 Data Memory (`dmem`) | Read/Write | 64-bit | 40-bit | Integrated (`u_core[2]`) [RTL-confirmed] |
| **M7** | Core 3 Data Memory (`dmem`) | Read/Write | 64-bit | 40-bit | Integrated (`u_core[3]`) [RTL-confirmed] |
| **M8** | Monitor Core Fetch (`imem`) | Read-Only | 64-bit | 40-bit | Integrated (`u_mon_core`) [RTL-confirmed] |
| **M9** | Monitor Core Data (`dmem`) | Read/Write | 64-bit | 40-bit | Integrated (`u_mon_core`) [RTL-confirmed] |
| **M10**| Gigabit Ethernet MAC DMA | Read/Write | 64-bit | 40-bit | Integrated (`u_gem`) [RTL-confirmed] |
| **M11**| PCI Express Gen2 DMA | Read/Write | 64-bit | 40-bit | Integrated (`u_pcie`) [RTL-confirmed] |
| **M12**| USB 2.0 OTG DMA | Read/Write | 64-bit | 40-bit | Integrated (`u_usb`) [RTL-confirmed] |
| **M13**| Unused Master 13 (Reserved for VDMA) | Read/Write | 64-bit | 40-bit | **Tied Low in RTL** (`axm_awvalid=0, axm_arvalid=0`) [RTL-confirmed] |
| **M14**| Unused Master 14 (Reserved for Storage) | Read/Write | 64-bit | 40-bit | **Tied Low in RTL** (`axm_awvalid=0, axm_arvalid=0`) [RTL-confirmed] |

### Slave Port Allocation (9 Slaves)
| Port ID | Slave Target Module | Base Address | Limit Address | Window Size | Decoding & Status in Top-Level RTL |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **S0** | DDR4 SDRAM Controller (`u_ddr_ctrl`)| `0x8000_0000` | `0xFFFF_FFFF` | 2,048 MB | Active: Primary external system memory [RTL-confirmed] |
| **S1** | APB Bridge Subsystem (`u_axi2ahb`)| `0x4000_0000` | `0x7FFF_FFFF` | 1,024 MB | Active: Decodes to 17 on-chip APB peripherals [RTL-confirmed] |
| **S2** | AXI On-Chip BootROM (`u_boot_rom`) | `0x1000_0000` | `0x1FFF_FFFF` | 256 MB | Active: Zero-stage boot memory initialized via hex file [RTL-confirmed] |
| **S3** | Unmapped / DECERR Responder | `0x0000_0000` | `0x0FFF_FFFF` | 256 MB | **DECERR Responder**: Returns `2'b11` and `0xDEAD...` [RTL-confirmed] |
| **S4** | Unmapped / DECERR Responder | `0x2000_0000` | `0x2FFF_FFFF` | 256 MB | **DECERR Responder**: Returns `2'b11` and `0xDEAD...` [RTL-confirmed] |
| **S5** | Unmapped / DECERR Responder | `0x3000_0000` | `0x3FFF_FFFF` | 256 MB | **DECERR Responder**: Returns `2'b11` and `0xDEAD...` [RTL-confirmed] |
| **S6** | Unmapped / DECERR Responder | Unmapped | Unmapped | — | **DECERR Responder**: Returns `2'b11` and `0xDEAD...` [RTL-confirmed] |
| **S7** | Unmapped / DECERR Responder | Unmapped | Unmapped | — | **DECERR Responder**: Returns `2'b11` and `0xDEAD...` [RTL-confirmed] |
| **S8** | Unmapped / DECERR Responder | Unmapped | Unmapped | — | **DECERR Responder**: Returns `2'b11` and `0xDEAD...` [RTL-confirmed] |

> [!IMPORTANT]
> **Engineering Transparency on L2 Cache & Slave 3**:
> In `top/titan_x_top/titan_x_top.v:342-344`, `l2_cache_top u_l2_cache (.clk(clk), .rst_n(rst_n));` is instantiated with its AXI and data ports left floating. Furthermore, `titan_x_top.v:177-216` explicitly attaches crossbar Slaves 3 through 8 to hardware DECERR responders. Consequently, accesses to address range `0x0000_0000` do not reach L2 SRAM cache, but immediately return AXI decode error (`DECERR = 2'b11`) with poison data `64'hDEAD_DEAD_DEAD_DEAD`. L2 cache exists as a verified standalone IP in `common/l2_cache/` and is documented in Part VII.

---

## 2.4 Authoritative System Memory Aperture & Peripheral Address Map

System decoding partitions the 40-bit physical address space into distinct memory regions. Peripheral registers are mapped under the Slave 1 APB Bridge aperture (`0x4000_0000`), sub-decoded by the address multiplexer in [`top/titan_x_top/titan_x_top.v:399-439`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L399-L439):

| Base Address | Limit Address | Span | Target Peripheral Module | Instance Name | Selection Logic (`psel_*`) | PLIC Vector |
| :---: | :---: | :---: | :--- | :--- | :--- | :---: |
| `0x4000_0000` | `0x4000_0FFF` | 4 KB | UART 0 (Primary System Console) | `u_uart0` | `paddr[31:12] == 20'h40000` | IRQ 20 |
| `0x4000_1000` | `0x4000_1FFF` | 4 KB | UART 1 (Serial Channel 1) | `u_uart1` | `paddr[31:12] == 20'h40001` | IRQ 21 |
| `0x4000_2000` | `0x4000_2FFF` | 4 KB | UART 2 (Serial Channel 2) | `u_uart2` | `paddr[31:12] == 20'h40002` | IRQ 22 |
| `0x4000_3000` | `0x4000_3FFF` | 4 KB | UART 3 (Serial Channel 3) | `u_uart3` | `paddr[31:12] == 20'h40003` | IRQ 23 |
| `0x4000_4000` | `0x4000_4FFF` | 4 KB | UART 4 (Serial Channel 4) | `u_uart4` | `paddr[31:12] == 20'h40004` | IRQ 24 |
| `0x4001_0000` | `0x4001_0FFF` | 4 KB | Real-Time Clock & Timer | `u_rtc` | `paddr[31:12] == 20'h40010` | Core Timer IRQ |
| `0x4002_0000` | `0x4002_0FFF` | 4 KB | Gigabit Ethernet MAC Registers | `u_gem` | `paddr[31:12] == 20'h40020` | IRQ 27 |
| `0x4003_0000` | `0x4003_0FFF` | 4 KB | USB 2.0 OTG Controller | `u_usb` | `paddr[31:12] == 20'h40030` | IRQ 28 |
| `0x4004_0000` | `0x4004_0FFF` | 4 KB | MIPI CSI-2 RX Camera Registers | `u_mipi` | `paddr[31:12] == 20'h40040` | IRQ 29 |
| `0x4005_0000` | `0x4005_0FFF` | 4 KB | Image Signal Processor (ISP) | `u_isp` | `paddr[31:12] == 20'h40050` | IRQ 30 |
| `0x4006_0000` | `0x4006_0FFF` | 4 KB | HDMI 1.4 Display Controller | `u_hdmi` | `paddr[31:12] == 20'h40060` | IRQ 31 |
| `0x4007_0000` | `0x4007_0FFF` | 4 KB | NIST SP 800-90A DRBG | `u_drbg` | `paddr[31:12] == 20'h40070` | IRQ 10 |
| `0x4008_0000` | `0x4008_0FFF` | 4 KB | AES-256 Hardware Cipher Engine | `u_aes` | `paddr[31:12] == 20'h40080` | IRQ 11 |
| `0x4009_0000` | `0x4009_0FFF` | 4 KB | Embedded Non-Volatile Memory | `u_envm` | `paddr[31:12] == 20'h40090` | IRQ 12 |
| `0x400A_0000` | `0x400A_0FFF` | 4 KB | Secure Boot Authenticator | `u_secure_boot`| `paddr[31:12] == 20'h400A0` | IRQ 13 |
| `0x400B_0000` | `0x400B_0FFF` | 4 KB | CAN 0 Controller | `u_can0` | `paddr[31:12] == 20'h400B0` | IRQ 25 |
| `0x400C_0000` | `0x400C_0FFF` | 4 KB | CAN 1 Controller | `u_can1` | `paddr[31:12] == 20'h400C0` | IRQ 26 |

> [!NOTE]
> **Peripheral Subsystem Boundary**:
> Note that `watchdog_timer.v`, `gpio_ctrl.v`, `i2c_master.v`, `spi_master.v`, `qspi_controller.v`, and `mmc_controller.v` exist in the repository as synthesizable IP blocks with unit testbenches, but are not instantiated in the top-level APB decoder of `titan_x_top.v`. They are documented in Part VII as standalone IP catalog modules.

---

## 2.5 Reset Distribution Tree & Boot Sequencing

The reset and initialization sequence is coordinated through hardware reset synchronizers and cryptographic gating:

```
  rst_n (External Asynchronous Reset)
       |
       v
  +------------------+
  |  reset_sync.v    | (Double-flop synchronizer: assert async, deassert sync)
  +------------------+
       |
       +--------------------------------------------+
       |                                            |
       v                                            v
  System Fabric & Peripherals Reset          secure_boot.v
                                                    |
                                             boot_pass / bypass
                                                    |
                                                    v
                                         +---------------------+
                                         | core_rst_n Gating   |
                                         +---------------------+
                                                    |
                                                    v
                                         Application Cores 0..4
```

### 1. Reset Synchronization (`reset_sync.v`)
To eliminate metastable states when releasing the system from reset, [`common/reset_sync/reset_sync.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/common/reset_sync/reset_sync.v) implements a two-stage flip-flop synchronizer. Reset assertion propagates asynchronously in 0 cycles, while reset deassertion is synchronized to the positive clock edge of `clk`.

### 2. Secure Boot Reset Gating
In [`top/titan_x_top/titan_x_top.v:76`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L76), application core cluster reset is held asserted until the secure boot verifier completes authentication:
```verilog
assign core_rst_n = rst_n && (boot_pass || bypass_secure_boot);
```
When `bypass_secure_boot` is asserted (default in simulation testbenches), the cores release immediately from reset. In secure production mode, `boot_pass` is driven high by `secure_boot.v` only after cryptographic signature verification succeeds.

### 3. Boot Vector & Execution Entry
At the rising clock edge of reset deassertion:
- Harts 0..3 have their program counter initialized to `64'h0000_0000_1000_0000` via parameter `RESET_PC` in `titan_x_top.v:263`.
- Hart 4 (Monitor Core) has its program counter initialized to `64'h0000_0000_1000_0000` in `titan_x_top.v:301`.
- All five cores initiate instruction fetches over AXI4 Master ports M0, M1, M2, M3, and M8 directed to Slave 2 (AXI BootROM), starting the boot sequence concurrently.
