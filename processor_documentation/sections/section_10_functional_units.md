# Part X: Other Important Functional Units

## 10.1 Hardware Cryptographic Accelerators

The **SMVDU TITAN-X Security Enclave** integrates autonomous hardware cryptographic accelerators designed to provide high-throughput data encryption, secure communications, and hardware root-of-trust authentication without loading the CPU cluster:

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

### 1. AES Accelerator (`aes_engine`)
- **Key Sizes**: 128-bit, 192-bit, and 256-bit symmetric encryption.
- **Cipher Modes**: Supported via `ctrl_reg[1:0]`: Electronic Codebook (ECB, `00`), Cipher Block Chaining (CBC, `01`), Counter Mode (CTR, `10`), and Galois/Counter Mode (GCM, `11`).
- **Data Movement**: Integrates AXI4-Stream slave and master ports for direct memory-to-memory DMA stream encryption, achieving 1 block (128 bits) per 10-14 cycles.

### 2. SHA-256 Hash Accelerator (`sha256_engine`)
- **Standard**: FIPS PUB 180-4 compliant.
- **Throughput**: Computes 512-bit message block compressions across 64 rounds in 66 clock cycles.

### 3. ECDSA Asymmetric Accelerator (`ecdsa_engine`)
- **Curve Supported**: NIST SECG P-256 (secp256r1) elliptic curve.
- **Hardware Acceleration**: Dedicated Montgomery modular multiplier and point addition/doubling ALU accelerating ECDSA digital signature generation and verification.

### 4. Entropy Sources (`trng` & `drbg`)
- **TRNG**: Uses cross-coupled free-running ring oscillators to harvest physical thermal phase jitter, conditioned via a digital Von Neumann corrector.
- **DRBG**: NIST SP 800-90A compliant CTR-DRBG algorithm seeded with 128-bit true entropy to provide cryptographically secure pseudorandom numbers for session keys and nonces.

---

## 10.2 High-Definition Video Pipeline

The real-time vision and display processing architecture connects high-speed camera sensors to HDMI displays with minimal latency:

```mermaid
flowchart LR
    subgraph Video_Pipeline["Monolithic Video Processing Pipeline"]
        MIPI["mipi_csi2_rx<br/>4-Lane D-PHY Deserializer<br/>(800 Mbps/lane)"]
        ISP["isp_pipeline<br/>Bayer CFA Demosaicing<br/>Gamma & White Balance"]
        VDMA["vdma<br/>Triple-Buffer Circular Swap<br/>64-bit AXI4 Burst Master"]
        HDMI["hdmi_ctrl<br/>TMDS 8b/10b Serializer<br/>1080p60 Pixel Clock"]
    end

    Camera["External MIPI Camera"] --> MIPI
    MIPI -->|AXI4-Stream Raw Bayer| ISP
    ISP -->|AXI4-Stream 24-bit RGB| VDMA
    VDMA <-->|Framebuffer Write / Read| DDR4["DDR4 SDRAM"]
    VDMA -->|AXI4-Stream Display Scan| HDMI
    HDMI --> Display["HDMI 1.4 Display (1080p60)"]
```

### 1. MIPI CSI-2 Receiver (`mipi_csi2_rx`)
Deserializes 4 high-speed D-PHY data lanes (`rxbyteclkhs` at 100 MHz, achieving 800 Mbps per lane). Validates packet headers with 8-bit ECC, checks payloads with 16-bit CRC, and unpacks RAW8/RAW10 pixel streams onto an internal AXI4-Stream interface.

### 2. Image Signal Processor (`isp_pipeline`)
Performs real-time hardware preprocessing on raw camera sensor data:
- **Defective Pixel Correction (DPC)**: Replaces stuck high/low sensor pixels with neighborhood median values.
- **Bayer CFA Demosaicing**: Reconstructs full 24-bit RGB color triplets from Bayer color filter arrays ($2 	imes 2$ RGGB matrix).
- **Auto White Balance & Color Correction**: Matrix multiplication adjusting RGB gains based on ambient illumination.
- **Gamma Correction**: Programmable 256-entry lookup table (LUT) applying perceptual non-linear display curves.

### 3. Video Direct Memory Access Engine (`vdma`)
Manages circular triple-buffering in DDR4 RAM to prevent frame tearing during concurrent camera ingestion and HDMI display refresh. Transfers packed 64-bit pixel bursts over AXI4 Master port M13.

### 4. HDMI 1.4 TMDS Transmitter (`hdmi_ctrl`)
Converts 24-bit RGB pixel data into DC-balanced transition-minimized differential signaling (TMDS):
- Generates 1080p60 standard video timing ($1920 	imes 1080$ active pixels at 60 Hz frame rate) using a 148.5 MHz pixel clock (`clk_pixel`).
- 8b/10b TMDS encoders serialize red, green, blue, and clock channels onto 4 differential CML output pairs (`hdmi_tmds_data_p/n[2:0]`, `hdmi_tmds_clk_p/n`) clocked at 742.5 MHz (`clk_tmds`).

---

## 10.3 High-Speed Serial Interfaces

### 1. Gigabit Ethernet MAC (`gem_ethernet`)
- **Protocol**: IEEE 802.3-2008 10/100/1000 Mbps Ethernet MAC with integrated scatter-gather DMA engine.
- **PHY Interface**: Connects to external physical transceivers via RGMII or via the on-chip SGMII Physical Coding Sublayer ([`gem_sgmii_pcs.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/gem_sgmii_pcs/gem_sgmii_pcs.v)) using 8b/10b serial encoding.

### 2. PCI Express Gen2 x1 Controller (`pcie_top`)
- **Standard**: Compliant with PCI Express Base Specification 2.0.
- **Speed**: Operates at 5.0 GT/s (Gen2) with backward compatibility to 2.5 GT/s (Gen1).
- **Architecture**: Includes transaction layer packet (TLP) parsing, flow control credit management, and physical layer transceiver interface conforming to Intel PIPE 2.0 ([`pcie_pipe_if.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/pcie_pipe_if/pcie_pipe_if.v)).

### 3. USB 2.0 On-The-Go Controller (`usb_otg`)
- **Speed**: High-Speed 480 Mbps, Full-Speed 12 Mbps, and Low-Speed 1.5 Mbps.
- **Transceiver Interface**: Connects to standard external physical layer devices via an 8-bit UTMI+ Low Pin Interface (ULPI) operating at 60 MHz (`ulpi_clk`).

---

## 10.4 Observability, JTAG Debug & Security Monitor Telemetry

### 1. RISC-V Debug Module (`rv_debug`)
Implements the official RISC-V Debug Specification 0.13:
- **JTAG Test Access Port (TAP)**: Standard 5-pin JTAG interface (`TCK`, `TMS`, `TDI`, `TDO`, `TRST_n`) for external hardware probes.
- **Debug Transport Module (DTM)**: Manages 32-bit DMI read/write transactions into the core debug registers.
- **Run Control**: Supports non-intrusive CPU core halting, resume, single-step execution, and architectural register injection while preserving system state.

### 2. Security Monitor Core (`rv_monitor_core`)
Dedicated RV64IMAC watchdog core monitoring the primary application cluster:
- Continually samples core performance counters (`mcycle`, `minstret`) and bus transaction telemetry to detect deadlocks, anomalous memory access bursts, or unauthorized PMP tampering.
- Capable of issuing non-maskable interrupts (NMI) or triggering system safe-state reboot sequences via [`watchdog_timer.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/watchdog_timer/watchdog_timer.v).
