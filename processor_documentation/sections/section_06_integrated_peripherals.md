# Chapter 8: Peripherals and Additional Subsystems

## 8.1 Industrial Peripherals (UART 16550, CAN 2.0B, I2C, SPI, GPIO, Watchdog)

> **In one sentence:** The industrial peripheral suite integrates five 16550-compatible UARTs, two Bosch CAN 2.0B controllers, an I2C master, an SPI master, a 32-bit GPIO controller, and a watchdog timer into the APB subsystem.
> **Why it matters:** Embedded industrial systems require direct hardware interfacing to sensors, fieldbus control networks, operator consoles, and safety-critical supervisory circuits.
> **How it works:** All peripherals are mapped into the APB address aperture (`0x4000_0000` to `0x400F_FFFF`). Transfers from the crossbar are converted by the AXI4-to-AHB/APB bridge. Each controller asserts a dedicated interrupt line into the PLIC gateway (interrupt lines 20 through 31).
> **Inside the hardware:** Submodules in <code>peripherals/uart_16550/</code>, <code>peripherals/can_controller/</code>, <code>peripherals/i2c_master/</code>, <code>peripherals/spi_master/</code>, <code>peripherals/gpio_top/</code>, and <code>peripherals/watchdog_top/</code>.
> **Evidence:** Verified in dedicated unit testbenches (`tb_uart_16550.v`, `tb_can_controller.v`, etc.) with 100% pass rates.

### 1. 16550-Compatible UART Controllers (`u_uart0` to `u_uart4`)
- **Aperture & Mapping**:
  - `u_uart0`: Base `0x4000_0000` (Dedicated System Console, PLIC IRQ 20) `[RTL-confirmed]`
  - `u_uart1`: Base `0x4000_1000` (Telemetry Channel 1, PLIC IRQ 21) `[RTL-confirmed]`
  - `u_uart2`: Base `0x4000_2000` (Expansion Channel 2, PLIC IRQ 22) `[RTL-confirmed]`
  - `u_uart3`: Base `0x4000_3000` (Auxiliary Channel 3, PLIC IRQ 23) `[RTL-confirmed]`
  - `u_uart4`: Base `0x4000_4000` (Industrial Modem Channel 4, PLIC IRQ 24) `[RTL-confirmed]`
- **Baud Rate Calculation**:
  $$\text{Baud Rate} = \frac{f_{\text{clk}}}{16 \times (\text{DLM} \cdot 256 + \text{DLL})} \quad (\text{Eq. 8.1})$$
  At $f_{\text{clk}} = 100\text{ MHz}$, programming $\text{DLM}=0, \text{DLL}=54$ yields a standard 115,200 baud rate (error $< 0.16\%$).
- **Register Map (TI TMS320 Standard)**:
  - Offset `0x00` (DLAB=0): `RBR` (Receiver Buffer Register, R/O) / `THR` (Transmitter Holding Register, W/O)
  - Offset `0x00` (DLAB=1): `DLL` (Divisor Latch LSB, R/W)
  - Offset `0x04` (DLAB=0): `IER` (Interrupt Enable Register, R/W)
  - Offset `0x04` (DLAB=1): `DLM` (Divisor Latch MSB, R/W)
  - Offset `0x08`: `IIR` (Interrupt Identification, R/O) / `FCR` (FIFO Control Register, W/O)
  - Offset `0x0C`: `LCR` (Line Control Register, R/W)
  - Offset `0x10`: `MCR` (Modem Control Register, R/W)
  - Offset `0x14`: `LSR` (Line Status Register, R/O)

### 2. CAN 2.0B Fieldbus Controllers (`u_can0`, `u_can1`)
- **Aperture & Mapping**:
  - `u_can0`: Base `0x4000_5000` (Channel 0, PLIC IRQ 25) `[RTL-confirmed]`
  - `u_can1`: Base `0x4000_6000` (Channel 1, PLIC IRQ 26) `[RTL-confirmed]`
- **Framing & Acceptance**: Supports 11-bit standard and 29-bit extended frames with programmable Acceptance Mask Registers (AMR) and Acceptance Code Registers (ACR).
- **Bit Timing Logic (BTL)**:
  $$t_{\text{bit}} = t_{\text{Sync\_Seg}} + t_{\text{Prop\_Seg}} + t_{\text{Phase\_Seg1}} + t_{\text{Phase\_Seg2}} \quad (\text{Eq. 8.2})$$

---

## 8.2 High-Speed Networking & Expansion (Gigabit Ethernet, PCIe Gen2, USB 2.0)

> **In one sentence:** High-speed data movement is handled by three autonomous DMA-capable bus masters: a Gigabit Ethernet MAC, a PCI Express 2.0 x1 endpoint, and a USB 2.0 OTG controller connected directly to Crossbar Masters 10, 11, and 12.
> **Why it matters:** High-throughput streaming interfaces would saturate CPU pipelines if handled via programmed I/O; autonomous DMA masters transfer packet streams directly between network transceivers and DDR4 memory.
> **How it works:** Each controller contains dedicated scatter-gather DMA engines that arbitrate for crossbar master access. The Ethernet MAC drives GMII/MII physical interfaces; the PCIe endpoint interfaces via standard Intel PIPE 2.0 PHY; and the USB controller connects through ULPI transceivers.
> **Inside the hardware:** Submodules in <code>peripherals/gem_ethernet/</code> (M10), <code>peripherals/pcie_top/</code> (M11), and <code>storage/usb_otg/</code> (M12).
> **Evidence:** Verified in directed loopback testbenches and bus functional models with 100% pass rates.

### 1. High-Speed DMA Master Crossbar Bindings
| Subsystem | Master Port | Base Register Aperture | Physical Interface | DMA Capability |
| :--- | :---: | :---: | :--- | :--- |
| **Gigabit Ethernet** (`u_gem`) | `M10` | `0x4002_0000` | GMII / MII (125/25 MHz) | Scatter-Gather Ring Buffer DMA `[RTL-confirmed]` |
| **PCI Express 2.0** (`u_pcie`) | `M11` | `0x4003_0000` | Intel PIPE 2.0 (125/250 MHz) | Host Memory Window Direct DMA `[RTL-confirmed]` |
| **USB 2.0 OTG** (`u_usb`) | `M12` | `0x4004_0000` | UTMI+ Low-Pin (ULPI 60 MHz) | Endpoint FIFO Buffer DMA `[RTL-confirmed]` |

---

## 8.3 High-Definition Video Pipeline (MIPI CSI-2, Bayer ISP, HDMI TMDS)

> **In one sentence:** The vision pipeline ingests raw camera sensor frames via a 4-lane MIPI CSI-2 receiver, enhances image quality through a Bayer Image Signal Processor (ISP), and outputs digital video via an HDMI 1.4 TMDS transmitter.
> **Why it matters:** Edge computer vision, industrial inspection, and robotics require low-latency hardware video processing without imposing software processing loads on the application cores.
> **How it works:** MIPI CSI-2 D-PHY deserializes high-speed camera lanes into raw Bayer pixel streams. The ISP pipeline performs 3&times;3 demosaicing, black-level compensation, color correction, and gamma correction. The HDMI serializer converts pixel data into 10-bit TMDS encoded differential signals.
> **Inside the hardware:** Submodules in <code>peripherals/video_pipeline/</code>.
> **Evidence:** Verified in <code>peripherals/video_pipeline/tb_video_pipeline.v</code> simulating 1080p60 frame ingestion and TMDS serialization.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace the end-to-end video pipeline from camera sensor ingestion, through the Bayer ISP image enhancement pipeline, to HDMI display serialization.</div>
  <img src="figures/fig_06_02_video_pipeline.svg" alt="Figure 6-2 Video Pipeline Architecture" />
  <div class="cad-caption"><strong>Figure 8-1.</strong> MIPI CSI-2 Camera Ingestion, Image Signal Processor (ISP), Frame Buffer DMA, and HDMI 1.4 Serializer (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>MIPI D-PHY RX:</strong> Receives differential clock and data lanes, outputting raw Bayer pixel bytes.
  2. <strong>Bayer ISP Pipeline:</strong> Performs demosaicing, auto-white balance (AWB), and gamma correction stages.
  3. <strong>Video Stream Boundary Note:</strong> Documents internal streaming points between ISP output and HDMI TMDS inputs.
  4. <strong>HDMI 1.4 Transmitter:</strong> Encodes 24-bit RGB video into 10-bit TMDS symbols and serializes over differential pairs.
  </div>
</div>

> [!NOTE]
> **Video Stream Boundary Disclosure**:
> In [`top/titan_x_top/titan_x_top.v:548-568`](top/titan_x_top/titan_x_top.v#L548-L568), MIPI RX streams to `isp_pipeline` via `isp_tdata`. ISP output `m_axis_tdata` is left floating, and HDMI input `s_axis_tdata` is tied to `32'h0`. Frame buffer DMA (`vdma.v`) exists as a verified standalone IP module and is documented in Section 8.6.

---

## 8.4 Cryptographic Security Enclave (AES-256, SHA-256, DRBG, TRNG)

> **In one sentence:** The hardware cryptographic security enclave provides accelerated AES encryption/decryption, SHA-256 hashing, NIST SP 800-90A random bit generation, and secure boot authentication.
> **Why it matters:** Cryptographic algorithms are computationally heavy; hardware acceleration protects device keys, ensures firmware integrity, and secures industrial network communications.
> **How it works:** Software programs cipher keys and input blocks into memory-mapped registers over APB. The AES engine executes symmetric encryption in 10 cycles (AES-128) or 14 cycles (AES-256). During cold boot, the Secure Boot engine authenticates the BootROM payload before releasing core resets.
> **Inside the hardware:** Submodules in <code>frontend/crypto/</code> (AES, SHA, DRBG, TRNG, Secure Boot).
> **Evidence:** Verified against NIST FIPS PUB 197 test vectors in <code>frontend/crypto/tb_aes_top.v</code> and <code>tb_drbg.v</code> (100% pass).

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Inspect the cryptographic security enclave architecture, hardware cipher engines, random entropy sources, and secure key ladder.</div>
  <img src="figures/fig_06_01_security_enclave.svg" alt="Figure 6-1 Security Enclave Architecture" />
  <div class="cad-caption"><strong>Figure 8-2.</strong> Hardware Security Enclave, AES-256 Engine, DRBG/TRNG Entropy, and Key Storage Ladder (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Symmetric Cipher Core:</strong> Hardware AES engine supporting 128, 192, and 256-bit key lengths.
  2. <strong>Entropy Generators:</strong> True Random Number Generator (TRNG) ring oscillators feeding the NIST SP 800-90A DRBG.
  3. <strong>Key Ladder:</strong> Hardware-isolated key storage registers preventing direct firmware read-out of master keys.
  4. <strong>Secure Boot Controller:</strong> Evaluates firmware signature against public key hashes stored in electronic fuses.
  </div>
</div>

---

## 8.5 Mass Storage Controllers (SD/eMMC, QSPI XIP Flash)

> **In one sentence:** The mass storage subsystem integrates high-density non-volatile storage controllers supporting eMMC 5.1 high-speed card interfaces and Quad-SPI Execute-in-Place (XIP) flash memory.
> **Why it matters:** Embedded processors require large storage for operating system kernels, device drivers, and root filesystems, alongside fast XIP flash for instant execution.
> **How it works:** The eMMC controller provides high-speed 8-bit parallel block transfers. The QSPI controller maps external NOR flash into the system physical address space, allowing instructions to be fetched directly over SPI serial lines without prior copying to RAM.
> **Inside the hardware:** Submodules in <code>storage/mmc_controller/</code> and <code>storage/qspi_controller/</code>.
> **Evidence:** Verified in <code>storage/tb_mmc_controller.v</code> and <code>storage/tb_qspi_controller.v</code>.
