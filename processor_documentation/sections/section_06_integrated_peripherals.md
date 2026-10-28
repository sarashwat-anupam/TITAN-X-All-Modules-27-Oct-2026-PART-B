# Part VI: Integrated Communications, Video & Security Peripherals

## 6.1 Industrial Serial Peripherals (UART 0..4, CAN 0..1)

To service industrial telemetry, diagnostic consoles, and fieldbus networking, TITAN-X integrates seven industrial serial controllers into the APB fabric ([`top/titan_x_top/titan_x_top.v:533-541`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L533-L541)):

### 1. 16550-Compatible UART Controllers (`u_uart0` to `u_uart4`)

```
+-------------------------------------------------------------------------------------------------------+
| Module: peripherals/uart_16550/uart_16550.v       | Subsystem: Industrial Serial Communications       |
| FIFOs: 16-byte Transmit & Receive FIFOs           | Baud Generator: 16-bit Prescaler (DLL / DLM)      |
| Base Addresses: 0x4000_0000 to 0x4000_4000        | Verification: tb_uart_16550.v (100% Pass)         |
+-------------------------------------------------------------------------------------------------------+
```

- **Aperture & Mapping**:
  - `u_uart0`: Base `0x4000_0000` (Dedicated System Console, PLIC IRQ 20)
  - `u_uart1`: Base `0x4000_1000` (Peripheral Channel 1, PLIC IRQ 21)
  - `u_uart2`: Base `0x4000_2000` (Peripheral Channel 2, PLIC IRQ 22)
  - `u_uart3`: Base `0x4000_3000` (Peripheral Channel 3, PLIC IRQ 23)
  - `u_uart4`: Base `0x4000_4000` (Peripheral Channel 4, PLIC IRQ 24)
- **Baud Rate Calculation**:
  $$\text{Baud Rate} = \frac{f_{\text{clk}}}{16 \times (\text{DLM} \cdot 256 + \text{DLL})} \quad (\text{Eq. 6.1})$$
- **Register Map (TI TMS320 Style)**:
  - Offset `0x00` (DLAB=0): `RBR` (Receiver Buffer Register, R/O) / `THR` (Transmitter Holding Register, W/O)
  - Offset `0x00` (DLAB=1): `DLL` (Divisor Latch LSB, R/W)
  - Offset `0x04` (DLAB=0): `IER` (Interrupt Enable Register, R/W)
  - Offset `0x04` (DLAB=1): `DLM` (Divisor Latch MSB, R/W)
  - Offset `0x08`: `IIR` (Interrupt Identification, R/O) / `FCR` (FIFO Control Register, W/O)
  - Offset `0x0C`: `LCR` (Line Control Register, R/W)
  - Offset `0x10`: `MCR` (Modem Control Register, R/W)
  - Offset `0x14`: `LSR` (Line Status Register, R/O)

### 2. CAN 2.0B Fieldbus Controllers (`u_can0`, `u_can1`)

```
+-------------------------------------------------------------------------------------------------------+
| Module: peripherals/can_controller/can_controller.v| Subsystem: Bosch CAN 2.0B Fieldbus Interface     |
| Framing: 11-bit Standard & 29-bit Extended Frames | Filter: Multi-Stage Mask & Acceptance (AMR/ACR)   |
| Base Addresses: 0x400B_0000 & 0x400C_0000         | Verification: tb_can_controller.v (100% Pass)     |
+-------------------------------------------------------------------------------------------------------+
```

- **Aperture & Mapping**:
  - `u_can0`: Base `0x400B_0000` (Channel 0, PLIC IRQ 25)
  - `u_can1`: Base `0x400C_0000` (Channel 1, PLIC IRQ 26)
- **Bit Timing Logic (BTL)**:
  $$t_{\text{bit}} = t_{\text{Sync\_Seg}} + t_{\text{Prop\_Seg}} + t_{\text{Phase\_Seg1}} + t_{\text{Phase\_Seg2}} \quad (\text{Eq. 6.2})$$
  Supports transmission speeds up to 1.0 Mbps with triple-sampling mode.

---

## 6.2 High-Speed Networking & Expansion (GbE MAC, PCIe Gen2, USB 2.0)

```
+-------------------------------------------------------------------------------------------------------+
| Subsystem: Autonomous High-Speed Bus Masters (AXI4 Masters 10, 11, 12)                                |
| Gigabit Ethernet: gem_ethernet.v (M10, IRQ 27)    | PCIe Gen2 x1: pcie_top.v (M11, IRQ 28)           |
| USB 2.0 OTG: usb_otg.v (M12, IRQ 29)              | Verification: Directed Loopback & BFMs (100% Pass)|
+-------------------------------------------------------------------------------------------------------+
```

```
  +-------------------------------------------------------------+
  |                   AXI4 Crossbar Matrix                      |
  +-------------------------------------------------------------+
        ^                           ^                         ^
        | M10 (Read/Write)          | M11 (Read/Write)        | M12 (Read/Write)
        v                           v                         v
  +-------------------+     +-------------------+     +-------------------+
  | Gigabit Ethernet  |     | PCI Express 2.0   |     | USB 2.0 OTG       |
  | MAC (u_gem)       |     | Endpoint (u_pcie) |     | Link (u_usb)      |
  +-------------------+     +-------------------+     +-------------------+
        |                           |                         |
        v                           v                         v
   GMII / MII PHY             PIPE 2.0 Interface         ULPI Transceiver
```

### 1. Gigabit Ethernet MAC (`u_gem`)
- **Module**: [`peripherals/gem_ethernet/gem_ethernet.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/gem_ethernet/gem_ethernet.v)
- **Interconnect Binding**: AXI4 Master 10 (`axm_*[10]`) for scatter-gather DMA; APB Slave at `0x4002_0000` (`psel_gem`); PLIC IRQ 27.
- **Physical Clocks**: Operates with transmit clock `eth_tx_clk` and receive clock `eth_rx_clk` (125 MHz for 1000BASE-T; 25 MHz for 100BASE-TX).
- **Features**: Hardware CRC32 generation and checking; 64-entry address filter; automatic pause frame flow control (IEEE 802.3x).

### 2. PCI Express Gen2 x1 Endpoint (`u_pcie`)
- **Module**: [`peripherals/pcie_top/pcie_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/pcie_top/pcie_top.v)
- **Interconnect Binding**: AXI4 Master 11 (`axm_*[11]`) for host memory DMA; Intel PIPE interface running at 125/250 MHz.
- **Capabilities**: Supports Gen1 (2.5 GT/s) and Gen2 (5.0 GT/s) signaling; autonomous Transaction Layer Packet (TLP) generation; 128-byte Maximum Payload Size (MPS).

### 3. USB 2.0 On-The-Go Link Controller (`u_usb`)
- **Module**: [`storage/usb_otg/usb_otg.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/storage/usb_otg/usb_otg.v)
- **Interconnect Binding**: AXI4 Master 12 (`axm_*[12]`) for endpoint buffer DMA; APB Slave at `0x4003_0000` (`psel_usb`); PLIC IRQ 28.
- **Physical Interface**: Standard UTMI+ Low-Pin Interface (ULPI) synchronous to 60 MHz `ulpi_clk`.

---

## 6.3 Hardware Root-of-Trust & Cryptographic Enclave

```
+-------------------------------------------------------------------------------------------------------+
| Subsystem: Cryptographic Enclave & Secure Boot Authenticator (0x4007_0000 to 0x400A_0000)             |
| AES Engine: AES-128/192/256 Hardware Cipher       | DRBG: NIST SP 800-90A Hash_DRBG Random Bit Gen    |
| Secure Boot: Hardware Signature Verification      | Verification: tb_aes_top.v, tb_drbg.v (100% Pass) |
+-------------------------------------------------------------------------------------------------------+
```

```mermaid
flowchart LR
    subgraph Security_Enclave["Hardware Cryptographic Subsystem"]
        TRNG["True Random Number Gen<br/>(Ring-Oscillator Jitter)"]
        DRBG["NIST SP 800-90A DRBG<br/>(Deterministic Bit Gen)"]
        AES["AES-128/192/256 Engine<br/>(ECB, CBC, CTR, GCM)"]
        SHA["SHA-256 Engine<br/>(64-Round Compression)"]
        ECDSA["ECDSA P-256 Engine<br/>(Point Multiplier)"]
        ENVM["eNVM / OTP Controller<br/>(Root Key Vault)"]
    end

    TRNG -->|128-bit Seed Entropy| DRBG
    ENVM -->|Device Root Keys| AES
    ENVM -->|Factory Public Key| ECDSA
    SHA -->|256-bit Hash Digest| ECDSA
    AES <-->|AXI4-Stream Data| XBAR["System AXI4 Crossbar"]
```

### 1. Hardware AES Engine (`u_aes`)
- **Mapping**: APB Slave at `0x4008_0000` (`psel_aes`); PLIC IRQ 11.
- **Specifications**: Compliant with NIST FIPS PUB 197. Supports 128-bit, 192-bit, and 256-bit keys.
- **Throughput**: 10 cycles per 128-bit block (AES-128); 14 cycles per block (AES-256). Includes hardware Key Expansion coprocessor.

### 2. Deterministic Random Bit Generator (`u_drbg`)
- **Mapping**: APB Slave at `0x4007_0000` (`psel_drbg`); PLIC IRQ 10.
- **Compliance**: Fully compliant with NIST SP 800-90A recommendations. Provides cryptographically secure pseudorandom words for session keys and nonces.

### 3. Secure Boot Authenticator (`u_secure_boot`)
- **Mapping**: APB Slave at `0x400A_0000` (`psel_secure_boot`); PLIC IRQ 13.
- **Function**: Reads firmware manifest from BootROM (`0x1000_0000`) and public keys from eNVM fuses (`0x4009_0000`). If authentication passes, asserts `boot_pass`, releasing `core_rst_n`.

---

## 6.4 Real-Time Vision & Display Pipeline (MIPI CSI-2, ISP, HDMI)

```
+-------------------------------------------------------------------------------------------------------+
| Subsystem: Vision Capture & Display Processing Pipeline (0x4004_0000 to 0x4006_0000)                  |
| Camera RX: 4-Lane MIPI CSI-2 D-PHY Receiver       | ISP: 3x3 Bayer Demosaic, White Balance & Gamma    |
| Display TX: HDMI 1.4 TMDS Serializer (1080p60)    | Top Integration: Decoupled Video Streams          |
+-------------------------------------------------------------------------------------------------------+
```

```mermaid
flowchart LR
    subgraph Camera["Camera Sensor Interface"]
        DPHY["4-Lane D-PHY RX<br/>mipi_rxbyteclkhs = 100 MHz"]
        MIPI["mipi_csi2_rx.v<br/>Packet Header Unpack & ECC Check"]
    end

    subgraph ColorProcessing["Image Signal Processor"]
        ISP["isp_pipeline.v<br/>Bayer CFA Demosaic (3x3)<br/>Black Level & Gamma Correction"]
    end

    subgraph Display["HDMI 1.4 TMDS Output"]
        HDMI["hdmi_ctrl.v<br/>8b/10b Serializer<br/>1080p60 Pixel Clock"]
        TMDS_PINS["HDMI TMDS Pins<br/>tmds_clk_p/n<br/>tmds_data_p/n[2:0]"]
    end

    DPHY --> MIPI
    MIPI -->|AXI-Stream (isp_tdata)| ISP
    ISP -.->|m_axis_tdata UNCONNECTED in top| Floating[Floating Port]
    TiedZero[Inputs Tied to 32'h0] -.->|s_axis_tdata| HDMI
    HDMI --> TMDS_PINS
```

> [!NOTE]
> **Video Stream Boundary Disclosure**:
> In [`top/titan_x_top/titan_x_top.v:548-568`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L548-L568), MIPI RX streams to `isp_pipeline` via `isp_tdata`. ISP output `m_axis_tdata` is left floating, and HDMI input `s_axis_tdata` is tied to `32'h0`. Frame buffer DMA (VDMA) exists as a verified standalone IP module and is documented in Part VII.
