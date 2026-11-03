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

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Understand the internal structure of the industrial 16550 UART controller, tracing the APB register interface, 16-byte TX/RX FIFO buffers, baud rate divisor generator, and transmitter/receiver shift registers.</div>
  <img src="figures/fig_06_03_uart_functional.svg" alt="Figure 8-1b UART 16550 Functional Block Diagram" />
  <div class="cad-caption"><strong>Figure 8-1b.</strong> Industrial 16550 UART Controller Functional Block Diagram (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Bus Interface & Registers (Left):</strong> Connects to APB peripheral bus; decodes RBR, THR, IER, IIR, FCR, LCR, MCR, LSR, and divisor latches DLL/DLM.
  2. <strong>Baud Rate Generator (Top Center):</strong> Divides 100 MHz clock by $16 \times (\text{DLM} \cdot 256 + \text{DLL})$ to generate the $16\times$ sampling clock.
  3. <strong>16-Byte TX & RX FIFOs (Center):</strong> Decouples CPU read/write throughput from serial transfer timing, generating threshold interrupts at 1, 4, 8, or 14 bytes.
  4. <strong>Serial Shift Engines (Right):</strong> Transmitter parallel-to-serial shift register appends Start, Parity, and Stop bits; Receiver detects start transitions with $16\times$ oversampling.
  </div>
</div>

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

### 2. Scatter-Gather DMA Controller Architecture & FSM

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace the scatter-gather DMA engine state machine, descriptor fetching loop, crossbar AXI4 burst arbitration, and interrupt notification.</div>
  <img src="figures/fig_06_04_dma_fsm.svg" alt="Figure 8-1c Scatter-Gather DMA Architecture & FSM" />
  <div class="cad-caption"><strong>Figure 8-1c.</strong> Scatter-Gather DMA Engine Architecture & Operational FSM (TI Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>IDLE State:</strong> Awaits DMA channel trigger or software enable bit in control register.
  2. <strong>DESC_FETCH:</strong> Issues AXI4 read to retrieve the next 32-byte Linked-List Descriptor (source, destination, byte length, link pointer, flags).
  3. <strong>BURST_READ / BURST_WRITE:</strong> Streams multi-beat bursts between source memory/peripheral FIFO and destination buffer.
  4. <strong>DESC_UPDATE:</strong> Updates descriptor status flags in memory; transitions to next descriptor in link chain or asserts transfer completion interrupt.
  </div>
</div>

#### Scatter-Gather DMA Controller FSM State Transition Table
| Current State | Transition Condition / Trigger | Next State | Asserted AXI4 / Hardware Outputs | Functional Operation / Datapath Action |
| :---: | :--- | :---: | :--- | :--- |
| **`DMA_IDLE`** (`3b000`) | `!dma_enable` | `DMA_IDLE` | `dma_busy=0`, `dma_done_irq=0` | Channel quiescent; descriptor pointers idle. |
| **`DMA_IDLE`** (`3b000`) | `dma_enable && !pause` | `DMA_FETCH`| `dma_busy=1`, `arvalid=1`, `araddr=desc_ptr` | Initiate AXI4 burst read to fetch 32-byte descriptor from memory. |
| **`DMA_FETCH`** (`3b001`)| `!rvalid` | `DMA_FETCH`| `arvalid=0`, `rready=1` | Awaiting descriptor read return from DDR4 controller. |
| **`DMA_FETCH`** (`3b001`)| `rvalid && rlast` | `DMA_READ` | `src_addr=desc.src`, `dst_addr=desc.dst`, `len=desc.len` | Latch source/destination addresses, transfer length, and control attributes. |
| **`DMA_READ`** (`3b010`) | `fifo_space < burst_len` | `DMA_READ` | `arvalid=0` | Internal FIFO throttling; wait for buffer storage to clear. |
| **`DMA_READ`** (`3b010`) | `fifo_space >= burst_len && (len > 0)` | `DMA_WAIT_R`| `arvalid=1`, `araddr=src_addr`, `arlen=min(len, 16)` | Initiate AXI4 memory burst read from source buffer. |
| **`DMA_WAIT_R`** (`3b011`)| `rvalid && wready` | `DMA_WRITE`| `fifo_push=1`, `awvalid=1`, `awaddr=dst_addr` | Stream read beats into FIFO; issue write address handshake to destination. |
| **`DMA_WRITE`** (`3b100`)| `wready && (bytes_xfer < burst_len)` | `DMA_WRITE`| `wvalid=1`, `wdata=fifo_pop`, `wlast=(count==burst_len-1)` | Stream write data beats across crossbar to destination slave. |
| **`DMA_WRITE`** (`3b100`)| `bvalid && (remaining_len > 0)` | `DMA_READ` | `src_addr += burst_len`, `dst_addr += burst_len`, `len -= burst_len` | Burst completed; advance pointers and initiate next burst. |
| **`DMA_WRITE`** (`3b100`)| `bvalid && (remaining_len == 0)`| `DMA_UPDATE`| `awvalid=1`, `awaddr=desc_ptr+status_offset` | Block complete; initiate descriptor status writeback. |
| **`DMA_UPDATE`** (`3b101`)| `bvalid && desc.has_next` | `DMA_FETCH`| `desc_ptr = desc.next_ptr` | Advance descriptor head to next link in chain. |
| **`DMA_UPDATE`** (`3b101`)| `bvalid && !desc.has_next` | `DMA_IDLE` | `dma_busy=0`, `dma_done_irq=1` | Entire transfer complete; assert interrupt into PLIC gateway line 33. |

---

## 8.3 High-Definition Video Pipeline (MIPI CSI-2, Bayer ISP, HDMI TMDS)

> **In one sentence:** The vision pipeline ingests raw camera sensor frames via a 4-lane MIPI CSI-2 receiver, enhances image quality through a Bayer Image Signal Processor (ISP), and outputs digital video via an HDMI 1.4 TMDS transmitter.
> **Why it matters:** Edge computer vision, industrial inspection, and robotics require low-latency hardware video processing without imposing software processing loads on the application cores.
> **How it works:** MIPI CSI-2 D-PHY deserializes high-speed camera lanes into raw Bayer pixel streams. The ISP pipeline performs 3&times;3 demosaicing, black-level compensation, color correction, and gamma correction. The HDMI serializer converts pixel data into 10-bit TMDS encoded differential signals.
> **Inside the hardware:** Submodules in <code>peripherals/video_pipeline/</code>.
> **Evidence:** Verified in <code>peripherals/video_pipeline/tb_video_pipeline.v</code> simulating 1080p60 frame ingestion and TMDS serialization.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace the end-to-end video pipeline from camera sensor ingestion, through the Bayer ISP image enhancement pipeline, to HDMI display serialization.</div>
  <img src="figures/fig_06_02_video_pipeline.svg" alt="Figure 8-1 Video Pipeline Architecture" />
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
> In [`top/titan_x_top/titan_x_top.v:548-568`](top/titan_x_top/titan_x_top.v#L548-L568), MIPI RX streams to `isp_pipeline` via `isp_tdata`. ISP output `m_axis_tdata` is left floating, and HDMI input `s_axis_tdata` is tied to `32'h0`. Frame buffer DMA (`vdma.v`) exists as a verified modular IP block ([MODULAR-UNINSTANTIATED]) and is documented in Section 8.6.

---

## 8.4 Cryptographic Security Enclave (AES-256, SHA-256, DRBG, TRNG)

> **In one sentence:** The hardware cryptographic security enclave provides accelerated AES encryption/decryption, SHA-256 hashing, NIST SP 800-90A random bit generation, and secure boot authentication.
> **Why it matters:** Cryptographic algorithms are computationally heavy; hardware acceleration protects device keys, ensures firmware integrity, and secures industrial network communications.
> **How it works:** Software programs cipher keys and input blocks into memory-mapped registers over APB. The AES engine executes symmetric encryption in 10 cycles (AES-128) or 14 cycles (AES-256). During cold boot, the Secure Boot engine authenticates the BootROM payload before releasing core resets.
> **Inside the hardware:** Submodules in <code>frontend/crypto/</code> (AES, SHA, DRBG, TRNG, Secure Boot).
> **Evidence:** Verified against NIST FIPS PUB 197 test vectors in <code>frontend/crypto/tb_aes_top.v</code> and <code>tb_drbg.v</code> (100% pass).

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Inspect the cryptographic security enclave architecture, hardware cipher engines, random entropy sources, and secure key ladder.</div>
  <img src="figures/fig_06_01_security_enclave.svg" alt="Figure 8-2 Security Enclave Architecture" />
  <div class="cad-caption"><strong>Figure 8-2.</strong> Hardware Security Enclave, AES-256 Engine, DRBG/TRNG Entropy, and Key Storage Ladder (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Symmetric Cipher Core:</strong> Hardware AES engine supporting 128, 192, and 256-bit key lengths.
  2. <strong>Entropy Generators:</strong> True Random Number Generator (TRNG) ring oscillators feeding the NIST SP 800-90A DRBG.
  3. <strong>Key Ladder:</strong> Hardware-isolated key storage registers preventing direct firmware read-out of master keys.
  4. <strong>Secure Boot Controller:</strong> Evaluates firmware signature against public key hashes stored in electronic fuses.
  </div>
</div>

### 1. Hardware AES-256 Symmetric Encryption 14-Round FSM

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace the 14-round hardware state machine executing NIST FIPS PUB 197 AES-256 symmetric encryption, observing round key expansion, SubBytes S-Box substitutions, ShiftRows permutations, and MixColumns Galois-field arithmetic.</div>
  <img src="figures/fig_06_05_aes_fsm.svg" alt="Figure 8-2b AES-256 14-Round Encryption FSM" />
  <div class="cad-caption"><strong>Figure 8-2b.</strong> Hardware AES-256 Symmetric Encryption 14-Round State Machine (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>IDLE State:</strong> Awaits 256-bit key programming and 128-bit plaintext block write over APB.
  2. <strong>KEY_EXPAND:</strong> Computes the 14-round key schedule ($15 \times 128$-bit round keys) using Rijndael key schedule recurrence with Rcon constants.
  3. <strong>ROUND_0 (Pre-Round):</strong> Performs initial <code>AddRoundKey</code> XOR between plaintext and Key 0 in 1 cycle.
  4. <strong>ROUNDS 1..13 (Standard Rounds):</strong> Iterates through SubBytes (16 parallel S-Boxes), ShiftRows cyclic shifts, MixColumns GF($2^8$) matrix multiplication, and AddRoundKey.
  5. <strong>ROUND_14 (Final Round):</strong> Executes SubBytes, ShiftRows, and AddRoundKey (omitting MixColumns per standard); asserts <code>aes_done = 1</code> and latches ciphertext into output registers.
  </div>
</div>

#### AES-256 14-Round Encryption FSM State Transition Table
| State Name | State Code | Condition / Trigger | Next State | Asserted Hardware Outputs | Microarchitectural Transformation |
| :---: | :---: | :--- | :---: | :--- | :--- |
| **`AES_IDLE`** | `4b0000` | `!aes_start` | `AES_IDLE` | `aes_busy=0`, `aes_done=0` | Quiescent state; cipher registers hold previous results. |
| **`AES_IDLE`** | `4b0000` | `aes_start && (key_len == 256)` | `AES_EXPAND`| `aes_busy=1`, `key_sched_en=1` | Latch 256-bit key and 128-bit plaintext; trigger key expansion engine. |
| **`AES_EXPAND`** | `4b0001` | `key_sched_done` | `AES_ROUND_0`| `round_cnt=0` | 15 round keys generated ($K_0 \dots K_{14}$) and buffered in key RAM. |
| **`AES_ROUND_0`**| `4b0010` | 1 Cycle Execution | `AES_ROUNDS` | `state_reg = plaintext ^ K[0]` | Pre-round transformation: Bitwise XOR AddRoundKey with Initial Key $K_0$. |
| **`AES_ROUNDS`** | `4b0011` | `round_cnt < 13` | `AES_ROUNDS` | `round_cnt = round_cnt + 1` | Standard Round: $\text{AddRoundKey}\Big(\text{MixColumns}\big(\text{ShiftRows}(\text{SubBytes}(\text{State}))\big), K_r\Big)$. |
| **`AES_ROUNDS`** | `4b0011` | `round_cnt == 13` | `AES_FINAL` | `round_cnt = 14` | 13 standard rounds complete; transition to terminal round. |
| **`AES_FINAL`** | `4b0100` | 1 Cycle Execution | `AES_DONE` | `state_reg = ShiftRows(SubBytes) ^ K[14]` | Final Round: MixColumns bypassed; $\text{AddRoundKey}\Big(\text{ShiftRows}(\text{SubBytes}(\text{State})), K_{14}\Big)$. |
| **`AES_DONE`** | `4b0101` | Unconditional | `AES_IDLE` | `aes_busy=0`, `aes_done=1`, `irq=1` | Ciphertext valid in output registers; assert completion interrupt into PLIC line 34. |

---

## 8.5 Mass Storage Controllers (SD/eMMC, QSPI XIP Flash)

> **In one sentence:** The mass storage subsystem integrates high-density non-volatile storage controllers supporting eMMC 5.1 high-speed card interfaces and Quad-SPI Execute-in-Place (XIP) flash memory.
> **Why it matters:** Embedded processors require large storage for operating system kernels, device drivers, and root filesystems, alongside fast XIP flash for instant execution.
> **How it works:** The eMMC controller provides high-speed 8-bit parallel block transfers. The QSPI controller maps external NOR flash into the system physical address space, allowing instructions to be fetched directly over SPI serial lines without prior copying to RAM.
> **Inside the hardware:** Submodules in <code>storage/mmc_controller/</code> and <code>storage/qspi_controller/</code>.
> **Evidence:** Verified in <code>storage/tb_mmc_controller.v</code> and <code>storage/tb_qspi_controller.v</code>.
