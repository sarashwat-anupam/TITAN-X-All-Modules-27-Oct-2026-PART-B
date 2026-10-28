# Part II: Chip Architecture

## 2.1 Top-Level SoC Block Diagram & Hierarchy

The **SMVDU TITAN-X SoC** integrates a multi-core computing cluster, an intelligent interconnect matrix, a high-bandwidth memory controller, and a diverse array of communications, video, and cryptographic accelerators into a single monolithic architecture:

```mermaid
flowchart TB
    subgraph CoreCluster["Heterogeneous Multi-Core Processing Subsystem"]
        Core0["Core 0: RV64GC<br/>(32KB I$ / 32KB D$)"]
        Core1["Core 1: RV64GC<br/>(32KB I$ / 32KB D$)"]
        Core2["Core 2: RV64GC<br/>(32KB I$ / 32KB D$)"]
        Core3["Core 3: RV64GC<br/>(32KB I$ / 32KB D$)"]
        MonCore["Security Core: RV64IMAC<br/>(System Telemetry & Monitor)"]
        CLINT["CLINT<br/>Timer & Software IPI"]
        PLIC["PLIC<br/>186 External Interrupts"]
    end

    subgraph Interconnect["AXI4 Crossbar Fabric (15M x 9S @ 100-200 MHz)"]
        XBAR["Non-Blocking AXI4 Crossbar Matrix<br/>64-bit Data / 40-bit Physical Address"]
        QoS["QoS Controller<br/>Traffic Bandwidth Limiter"]
        MPU["Interconnect MPU<br/>Memory Firewall"]
    end

    subgraph MemoryHierarchy["Coherent Memory & Storage Subsystem"]
        L2["2MB Shared L2 Cache<br/>4-Way Set-Associative"]
        Snoop["MESI Snoop Filter<br/>Directory Coherence"]
        DDRCtrl["DDR4 SDRAM Controller<br/>Bank-Aware Scheduler"]
        DDRPHY["DFI 4.0 DDR4 PHY<br/>64-bit DQ @ 2400 MT/s"]
        BootROM["AXI BootROM (64KB)<br/>0x1000_0000"]
    end

    subgraph Peripherals["Industrial Peripheral & Expansion Subsystem"]
        APB["AXI4-to-APB4 Bridge<br/>0x4000_0000"]
        UART["5x 16550 UARTs<br/>(Console & Comm)"]
        CAN["2x CAN 2.0B Controller"]
        RTC["32.768 kHz RTC"]
        WDT["Windowed Watchdog"]
        SPI["Quad-SPI / SPI Master"]
        I2C["I2C Fast Mode Master"]
        GPIO["32-bit GPIO Controller"]
    end

    subgraph HighSpeedIO["High-Speed Networking & Expansion"]
        GbE["Gigabit Ethernet MAC<br/>Scatter-Gather DMA"]
        PCIe["PCIe Gen2 x1 Controller<br/>PIPE Interface"]
        USB["USB 2.0 OTG Link<br/>ULPI Interface"]
    end

    subgraph SecurityEnclave["Hardware Root-of-Trust & Security Enclave"]
        SecBoot["Secure Boot Verifier<br/>ECDSA / SHA-256"]
        AES["AES-128/192/256 Engine"]
        SHA["SHA-256 Hash Accelerator"]
        TRNG["True Random Number Gen"]
        DRBG["NIST SP 800-90A DRBG"]
        ENVM["Secure eNVM / OTP Fuses"]
    end

    subgraph VisionPipeline["High-Definition Vision & Display Pipeline"]
        MIPI["4-Lane MIPI CSI-2 RX"]
        ISP["Hardware Bayer ISP"]
        VDMA["Triple-Buffer VDMA"]
        HDMI["HDMI 1.4 TMDS Transmitter<br/>1080p60 Pixel Engine"]
    end

    Core0 -->|M0: IMEM, M4: DMEM| XBAR
    Core1 -->|M1: IMEM, M5: DMEM| XBAR
    Core2 -->|M2: IMEM, M6: DMEM| XBAR
    Core3 -->|M3: IMEM, M7: DMEM| XBAR
    MonCore -->|M8: IMEM, M9: DMEM| XBAR
    GbE -->|M10: Ethernet DMA| XBAR
    PCIe -->|M11: PCIe DMA| XBAR
    USB -->|M12: USB DMA| XBAR
    VDMA -->|M13: Video DMA| XBAR

    XBAR -->|S0: 0x8000_0000| DDRCtrl
    XBAR -->|S1: 0x4000_0000| APB
    XBAR -->|S2: 0x1000_0000| BootROM
    XBAR -->|S3: 0x0000_0000| L2

    L2 <--> Snoop
    Snoop -.->|Coherence Invalidation| Core0
    Snoop -.->|Coherence Invalidation| Core1
    Snoop -.->|Coherence Invalidation| Core2
    Snoop -.->|Coherence Invalidation| Core3
    DDRCtrl <--> DDRPHY

    APB --> UART
    APB --> CAN
    APB --> RTC
    APB --> WDT
    APB --> SPI
    APB --> I2C
    APB --> GPIO
    APB --> SecBoot
    APB --> AES
    APB --> DRBG
    APB --> ENVM
    APB --> MIPI
    APB --> ISP
    APB --> HDMI

    MIPI --> ISP --> VDMA --> DDRCtrl
    VDMA --> HDMI
```

---

## 2.2 Heterogeneous Multi-Core Cluster

The compute core cluster of TITAN-X implements a heterogeneous arrangement designed for concurrent high-performance application processing alongside isolated real-time supervisory security monitoring.

### 1. Application Cluster (Cores 0 - 3)
- **Architecture**: 4x Symmetric Multiprocessing (SMP) 64-bit RISC-V cores implementing [`RV64GC`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_core_top/rv_core_top.v#L1-L50).
- **Instruction Extensions**:
  - `I`: Base 64-bit integer instruction set with 32 architectural registers.
  - `M`: Hardware integer multiplication (Radix-4 3-cycle) and restoring division.
  - `A`: Atomic memory operations (LR/SC, AMOADD, AMOSWAP, etc.).
  - `F / D`: Single and double-precision IEEE 754-2008 compliant floating-point units.
  - `C`: Standard 16-bit compressed instruction support.
  - `Zicsr`: Privileged CSR operations (Machine, Supervisor, User modes).
  - `Zifencei`: Instruction-fetch pipeline synchronization.
- **Virtual Memory & Protection**: Sv39 3-level page table walk with 64-entry fully associative TLBs and 16 physical memory protection (PMP) checkers.
- **L1 Caching**: 32KB instruction cache and 32KB data cache per core with SECDED ECC protection.

### 2. Security & Monitor Core (Core 4)
- **Architecture**: 1x RV64IMAC telemetry processor ([`rv_monitor_core.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_monitor_core/rv_monitor_core.v#L1-L40)).
- **Role**: Operates in dedicated Machine mode to monitor core execution health, process security alarms from the hardware root-of-trust, manage secure boot key provisioning, and execute real-time power/thermal throttling algorithms without application OS interference.

---

## 2.3 Non-Blocking 15x9 AXI4 Interconnect Switch Fabric

The primary system fabric is governed by [`axi4_crossbar.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/interconnect/axi4_crossbar/axi4_crossbar.v#L1-L60). It supports simultaneous non-interfering transactions between masters and slaves using independent read/write address, data, and response routing queues.

### Master Port Allocation (15 Masters)
| Port ID | Connected Master Module | Access Type | Priority / QoS | Description |
| :---: | :--- | :---: | :---: | :--- |
| **M0** | Core 0 `imem_axi` | Read-Only | Medium (QoS 2) | Core 0 L1 I-Cache instruction line refills |
| **M1** | Core 1 `imem_axi` | Read-Only | Medium (QoS 2) | Core 1 L1 I-Cache instruction line refills |
| **M2** | Core 2 `imem_axi` | Read-Only | Medium (QoS 2) | Core 2 L1 I-Cache instruction line refills |
| **M3** | Core 3 `imem_axi` | Read-Only | Medium (QoS 2) | Core 3 L1 I-Cache instruction line refills |
| **M4** | Core 0 `dmem_axi` | Read/Write | High (QoS 3) | Core 0 L1 D-Cache read miss & write-back |
| **M5** | Core 1 `dmem_axi` | Read/Write | High (QoS 3) | Core 1 L1 D-Cache read miss & write-back |
| **M6** | Core 2 `dmem_axi` | Read/Write | High (QoS 3) | Core 2 L1 D-Cache read miss & write-back |
| **M7** | Core 3 `dmem_axi` | Read/Write | High (QoS 3) | Core 3 L1 D-Cache read miss & write-back |
| **M8** | Monitor Core `imem_axi` | Read-Only | High (QoS 3) | Security Core instruction fetches |
| **M9** | Monitor Core `dmem_axi` | Read/Write | Critical (QoS 4) | Security Core telemetry and telemetry data |
| **M10**| Gigabit Ethernet DMA | Read/Write | Real-Time (QoS 5)| Packet buffer TX/RX scatter-gather DMA |
| **M11**| PCI Express DMA | Read/Write | High (QoS 4) | Inbound/outbound PCIe TLP memory transactions |
| **M12**| USB 2.0 OTG DMA | Read/Write | Medium (QoS 2) | USB bulk/isochronous endpoint packet streaming |
| **M13**| VDMA Framebuffer Engine | Read/Write | Real-Time (QoS 6)| High-throughput 1080p video frame streaming |
| **M14**| Storage DMA (SD/eMMC) | Read/Write | Medium (QoS 1) | High-speed block storage transfers |

### Slave Port Allocation (9 Slaves)
| Port ID | Slave Module | Base Address | Limit Address | Window Size | Target Memory / Function |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **S0** | DDR4 SDRAM Controller | `0x8000_0000` | `0xFFFF_FFFF` | 2,048 MB | Primary system DRAM (Application OS, Code, Buffers) |
| **S1** | APB Bridge (Peripherals)| `0x4000_0000` | `0x4FFF_FFFF` | 256 MB | Memory-mapped I/O registers for all SoC peripherals |
| **S2** | AXI BootROM | `0x1000_0000` | `0x1FFF_FFFF` | 256 MB | On-chip ROM containing zero-stage boot firmware |
| **S3** | Shared L2 Cache | `0x0000_0000` | `0x0FFF_FFFF` | 256 MB | On-chip 2MB unified L2 SRAM cache window |
| **S4** | Internal On-Chip SRAM | `0x2000_0000` | `0x2FFF_FFFF` | 256 MB | Scratchpad high-speed TCM / secure enclave SRAM |
| **S5** | PCIe Configuration Space| `0x3000_0000` | `0x3FFF_FFFF` | 256 MB | PCI Express ECAM and memory window |
| **S6..S8**| Unused Slave Ports | Unmapped | Unmapped | - | Tied to internal DECERR responder |

---

## 2.4 Complete System Memory Aperture & Peripheral Address Map

System decoding enforces strict physical memory segregation. All peripheral control registers reside within the S1 APB Bridge aperture (`0x4000_0000` to `0x4FFF_FFFF`), sub-decoded as follows in [`titan_x_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L388-L435):

| Base Address | Limit Address | Span | Target Peripheral | Module Instance | Interrupt Vector |
| :---: | :---: | :---: | :--- | :--- | :---: |
| `0x4000_0000` | `0x4000_0FFF` | 4 KB | UART 0 (System Debug Console) | `u_uart0` | PLIC IRQ 20 |
| `0x4000_1000` | `0x4000_1FFF` | 4 KB | UART 1 (Serial Peripheral) | `u_uart1` | PLIC IRQ 21 |
| `0x4000_2000` | `0x4000_2FFF` | 4 KB | UART 2 (Serial Peripheral) | `u_uart2` | PLIC IRQ 22 |
| `0x4000_3000` | `0x4000_3FFF` | 4 KB | UART 3 (Serial Peripheral) | `u_uart3` | PLIC IRQ 23 |
| `0x4000_4000` | `0x4000_4FFF` | 4 KB | UART 4 (Serial Peripheral) | `u_uart4` | PLIC IRQ 24 |
| `0x4001_0000` | `0x4001_0FFF` | 4 KB | Real-Time Clock (RTC) | `u_rtc` | Core Timer IRQ |
| `0x4002_0000` | `0x4002_0FFF` | 4 KB | Gigabit Ethernet MAC Registers | `u_gem` | PLIC IRQ 27 |
| `0x4003_0000` | `0x4003_0FFF` | 4 KB | USB 2.0 On-The-Go Registers | `u_usb` | PLIC IRQ 28 |
| `0x4004_0000` | `0x4004_0FFF` | 4 KB | MIPI CSI-2 RX Controller | `u_mipi` | PLIC IRQ 29 |
| `0x4005_0000` | `0x4005_0FFF` | 4 KB | Image Signal Processor (ISP) | `u_isp` | PLIC IRQ 30 |
| `0x4006_0000` | `0x4006_0FFF` | 4 KB | HDMI 1.4 Display Controller | `u_hdmi` | PLIC IRQ 31 |
| `0x4007_0000` | `0x4007_0FFF` | 4 KB | Deterministic Random Bit Gen | `u_drbg` | PLIC IRQ 10 |
| `0x4008_0000` | `0x4008_0FFF` | 4 KB | AES-128/192/256 Cipher Engine | `u_aes` | PLIC IRQ 11 |
| `0x4009_0000` | `0x4009_0FFF` | 4 KB | Embedded Non-Volatile Memory | `u_envm` | PLIC IRQ 12 |
| `0x400A_0000` | `0x400A_0FFF` | 4 KB | Secure Boot Controller | `u_secure_boot`| PLIC IRQ 13 |
| `0x400B_0000` | `0x400B_0FFF` | 4 KB | CAN 0 Controller | `u_can0` | PLIC IRQ 25 |
| `0x400C_0000` | `0x400C_0FFF` | 4 KB | CAN 1 Controller | `u_can1` | PLIC IRQ 26 |

---

## 2.5 Clock, Reset & Power Management Infrastructure

### 1. Reset Synchronizer Tree
Power-on reset is handled through [`reset_sync.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/common/reset_sync/reset_sync.v#L1-L30). The external active-low reset `rst_n` is asserted asynchronously, driving all sequential registers across the SoC into known reset states in 0 clock cycles. Deassertion of reset is synchronized internally through a double-stage flip-flop synchronizer, ensuring that all flip-flops exit reset simultaneously on the rising clock edge without setup or hold timing violations.

### 2. Secure Boot Reset Gating
The application core cluster reset `core_rst_n` is internally gated by the Secure Boot hardware engine:
```verilog
assign core_rst_n = rst_n && (boot_pass || bypass_secure_boot);
```
Under high-security operational modes, the CPU cores remain in reset until the hardware cryptographic root-of-trust authenticates the initial firmware image loaded in BootROM or eNVM.
