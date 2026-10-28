# Part VI: Integrated Communications, Video & Security Peripherals

## 6.1 Industrial Serial Peripherals (UART 0..4, CAN 0..1)

To service industrial telemetry, diagnostic consoles, and fieldbus networking, TITAN-X integrates seven industrial serial controllers into the APB fabric ([`top/titan_x_top/titan_x_top.v:533-541`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L533-L541)):

### 1. 16550-Compatible UART Controllers (`u_uart0` to `u_uart4`)
- **RTL Module**: [`peripherals/uart_16550/uart_16550.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/uart_16550/uart_16550.v)
- **Aperture & Mapping**:
  - `u_uart0`: Base `0x4000_0000` (Dedicated System Console, PLIC IRQ 20)
  - `u_uart1`: Base `0x4000_1000` (Peripheral Channel 1, PLIC IRQ 21)
  - `u_uart2`: Base `0x4000_2000` (Peripheral Channel 2, PLIC IRQ 22)
  - `u_uart3`: Base `0x4000_3000` (Peripheral Channel 3, PLIC IRQ 23)
  - `u_uart4`: Base `0x4000_4000` (Peripheral Channel 4, PLIC IRQ 24)
- **Key Features**:
  - 16-byte Transmit and Receive FIFOs with programmable interrupt trigger levels (1, 4, 8, 14 bytes).
  - Programmable baud rate generator with 16-bit divisor latch (DLL/DLM).
  - Standard framing: 5, 6, 7, or 8 data bits; 1, 1.5, or 2 stop bits; odd/even/mark/space/no parity.
  - Complete status reporting: Overrun Error (OE), Parity Error (PE), Framing Error (FE), Break Interrupt (BI), Transmitter Holding Register Empty (THRE), and Transmitter Empty (TEMT).

### 2. CAN 2.0B Fieldbus Controllers (`u_can0`, `u_can1`)
- **RTL Module**: [`peripherals/can_controller/can_controller.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/can_controller/can_controller.v)
- **Aperture & Mapping**:
  - `u_can0`: Base `0x400B_0000` (Channel 0, PLIC IRQ 25)
  - `u_can1`: Base `0x400C_0000` (Channel 1, PLIC IRQ 26)
- **Protocol Implementation**:
  - Full compliance with Bosch CAN 2.0B specifications.
  - Supports 11-bit Standard and 29-bit Extended identifier frame formats.
  - Programmable Bit Timing Logic (BTL) supporting transmission speeds up to 1 Mbps.
  - Multi-stage message filtering using acceptance mask and code registers (AMR/ACR).
  - Triple-transmit buffer management with automatic retransmission on arbitration loss or bus error.

---

## 6.2 High-Speed Networking & Expansion (GbE MAC, PCIe Gen2, USB 2.0)

High-bandwidth external I/O is managed by three autonomous bus master peripherals integrated directly into the 15x9 AXI4 crossbar:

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
- **RTL Module**: [`peripherals/gem_ethernet/gem_ethernet.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/gem_ethernet/gem_ethernet.v)
- **Interconnect Binding**: AXI4 Master 10 (`axm_*[10]`) for scatter-gather DMA; APB Slave at `0x4002_0000` (`psel_gem`); PLIC IRQ 27.
- **Physical Clocks**: Operates with transmit clock `eth_tx_clk` and receive clock `eth_rx_clk` (125 MHz for 1000BASE-T; 25 MHz for 100BASE-TX).
- **Features**: Hardware CRC32 generation and checking; 64-entry address filter; automatic pause frame flow control (IEEE 802.3x).

### 2. PCI Express Gen2 x1 Endpoint (`u_pcie`)
- **RTL Module**: [`peripherals/pcie_top/pcie_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/pcie_top/pcie_top.v)
- **Interconnect Binding**: AXI4 Master 11 (`axm_*[11]`) for host memory DMA; Intel PIPE interface [`peripherals/pcie_pipe_if/pcie_pipe_if.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/pcie_pipe_if/pcie_pipe_if.v) running at 125/250 MHz.
- **Protocol Capabilities**: Supports Gen1 (2.5 GT/s) and Gen2 (5.0 GT/s) link speeds; autonomous Transaction Layer Packet (TLP) generation and decoding; 128-byte Maximum Payload Size (MPS).

### 3. USB 2.0 On-The-Go Link Controller (`u_usb`)
- **RTL Module**: [`storage/usb_otg/usb_otg.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/storage/usb_otg/usb_otg.v)
- **Interconnect Binding**: AXI4 Master 12 (`axm_*[12]`) for endpoint buffer DMA; APB Slave at `0x4003_0000` (`psel_usb`); PLIC IRQ 28.
- **Physical Interface**: Standard UTMI+ Low-Pin Interface (ULPI) synchronous to 60 MHz `ulpi_clk`.
- **Modes**: High-Speed (480 Mbps) and Full-Speed (12 Mbps) operations; dual-role host/device negotiation.

---

## 6.3 Hardware Root-of-Trust & Cryptographic Enclave

The cryptographic subsystem provides hardware-isolated encryption, authentic random bit generation, and secure boot verification:

```
                          rst_n (External Reset)
                                    |
                                    v
  +-------------------------------------------------------------------+
  | secure_boot.v (0x400A_0000)                                       |
  | Reads eNVM Fuses (0x4009_0000) & BootROM (0x1000_0000)            |
  | Authenticates firmware manifest signature                         |
  +-------------------------------------------------------------------+
              |                                     |
    Authentication PASS                   Authentication FAIL
              |                                     |
              v                                     v
     boot_pass asserted                     boot_fail asserted
     core_rst_n <= 1'b1                     Cores held in reset
     Cores begin execution                  System lockdown
```

### 1. Hardware AES Engine (`u_aes`)
- **RTL Module**: [`peripherals/aes_engine/aes_engine.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/aes_engine/aes_engine.v)
- **Mapping**: APB Slave at `0x4008_0000` (`psel_aes`); PLIC IRQ 11.
- **Specifications**: Compliant with NIST FIPS PUB 197. Supports 128-bit, 192-bit, and 256-bit cryptographic keys.
- **Throughput**: 10 cycles per 128-bit block (AES-128); 14 cycles per block (AES-256). Includes hardware Key Expansion coprocessor.

### 2. NIST SP 800-90A Deterministic Random Bit Generator (`u_drbg`)
- **RTL Module**: [`security/drbg/drbg.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/security/drbg/drbg.v)
- **Mapping**: APB Slave at `0x4007_0000` (`psel_drbg`); PLIC IRQ 10.
- **Function**: Implements Hash_DRBG and HMAC_DRBG algorithms seeded from the on-chip entropy accumulator (`trng_seed[127:0]`), supporting periodic automatic re-seeding and health monitoring.

### 3. Secure Boot Authenticator (`u_secure_boot`)
- **RTL Module**: [`security/secure_boot/secure_boot.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/security/secure_boot/secure_boot.v)
- **Mapping**: APB Slave at `0x400A_0000` (`psel_boot`).
- **Gating Mechanism**: Gating logic in `titan_x_top.v:76` prevents the application cores from executing instructions until `boot_pass` asserts or `bypass_secure_boot` is set.
- **Companion Storage**: Interacts with [`security/envm_ctrl/envm_ctrl.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/security/envm_ctrl/envm_ctrl.v) at `0x4009_0000` to read hardware-fused public keys.

---

## 6.4 Real-Time Vision & Display Pipeline (MIPI CSI-2, ISP, HDMI)

TITAN-X incorporates dedicated imaging hardware designed for real-time camera capture and video display:

```
  Camera Sensor D-PHY
         |
         v
  +---------------------+
  | mipi_csi2_rx.v      | (4-lane CSI-2 RX, 800 Mbps/lane, rxbyteclkhs = 100 MHz)
  +---------------------+
         |
         | AXI-Stream (isp_tdata, isp_tvalid, isp_tlast, isp_tuser)
         v
  +---------------------+
  | isp_pipeline.v      | (Bayer CFA Demosaic, White Balance, Gamma Correction)
  +---------------------+
         |
         | m_axis_tdata (UNCONNECTED in titan_x_top.v)
         v
     [ Floating ]

  +---------------------+
  | hdmi_ctrl.v         | (1080p60 TMDS Serializer: s_axis_tdata tied to 32'h0)
  +---------------------+
         |
         v
   HDMI TMDS Output Pins (tmds_clk_p/n, tmds_data_p/n)
```

### 1. MIPI CSI-2 4-Lane RX (`u_mipi`)
- **RTL Module**: [`video/mipi_csi2_rx/mipi_csi2_rx.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/video/mipi_csi2_rx/mipi_csi2_rx.v)
- **Clock & Signaling**: Operates on `mipi_rxbyteclkhs` (100 MHz byte clock from camera D-PHY).
- **Packet Handling**: Unpacks 4-lane raw byte streams, detects Start-of-Transmission (SoT) sequences, checks packet header ECC and payload CRC16, and outputs RAW8/RAW10/RAW12 pixels.
- **Integration**: In `titan_x_top.v:548-553`, `m_axis_tdata` directly feeds `isp_pipeline` via internal bus `isp_tdata`.

### 2. Hardware Image Signal Processor (`u_isp`)
- **RTL Module**: [`video/isp_pipeline/isp_pipeline.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/video/isp_pipeline/isp_pipeline.v)
- **Mapping**: APB control registers at `0x4005_0000` (`psel_isp`).
- **Processing Stages**:
  1. Black level calibration: Subtracts sensor pedestal dark currents.
  2. Bayer CFA demosaicing: $3 	imes 3$ kernel reconstructing full RGB triplets from BGGR/RGGB Bayer matrices.
  3. Color correction matrix (CCM) and white balance gain multipliers.
  4. Gamma correction lookup table (LUT).

### 3. HDMI 1.4 Display Controller (`u_hdmi`)
- **RTL Module**: [`video/hdmi_ctrl/hdmi_ctrl.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/video/hdmi_ctrl/hdmi_ctrl.v)
- **Mapping**: APB control registers at `0x4006_0000` (`psel_hdmi`).
- **Timing & Clocks**: Driven by pixel clock `hdmi_clk_pixel` (148.5 MHz for 1080p60) and 5x/10x serial TMDS clock `hdmi_clk_tmds` (742.5 MHz).
- **Physical Output**: Encodes 24-bit RGB into DC-balanced 10-bit TMDS words across three differential data pairs (`tmds_data_p/n[2:0]`) and one differential clock pair (`tmds_clk_p/n`).

> [!IMPORTANT]
> **Engineering Disclosure on Video Pipeline Routing**:
> In the top-level RTL [`top/titan_x_top/titan_x_top.v:555-568`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L555-L568):
> - The camera stream connects from `mipi_csi2_rx` to `isp_pipeline` via `isp_tdata`.
> - However, the output of `isp_pipeline` (`m_axis_tdata`) is left floating.
> - The video input of `hdmi_ctrl` (`s_axis_tdata`) is tied low to `32'h0`.
> In a complete display flow, the ISP stream would be written to DDR4 framebuffer memory by a Video DMA engine (`vdma.v`), and read back from DDR4 to HDMI. `vdma.v` exists as a standalone module in `video/vdma/` and is documented in Part VII.
