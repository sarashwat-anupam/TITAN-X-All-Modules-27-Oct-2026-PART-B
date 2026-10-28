# Part XII: Cross-Referenced Operational Walkthroughs

## 12.1 Cold-Boot to DDR4 Kernel Handoff Execution Trace

This cycle-by-cycle operational walkthrough traces system initialization from external reset deassertion to the first instruction execution in DDR4 SDRAM:

```mermaid
sequenceDiagram
    autonumber
    actor External as Board Power / Reset Pin
    participant Sync as Reset Synchronizer
    participant SecBoot as Secure Boot Engine
    participant CPU as Core 0 (RV64GC)
    participant ROM as AXI BootROM (0x1000_0000)
    participant UART as UART 0 (0x4000_0000)
    participant DDR as DDR4 Memory Controller

    External->>Sync: Assert rst_n = 0 (Asynchronous)
    Sync->>SecBoot: bus_rst_n released; core_rst_n held low
    SecBoot->>ROM: Read 64KB Boot Image via AXI
    ROM-->>SecBoot: 8-beat Burst Data
    SecBoot->>SecBoot: Compute SHA-256 Digest & Check ECDSA
    SecBoot->>Sync: Assert boot_pass = 1
    Sync->>CPU: Release core_rst_n = 1
    CPU->>ROM: Fetch Vector 0x1000_0000 (imem_arvalid)
    ROM-->>CPU: 32-bit Instruction Word (csrr t0, mhartid)
    CPU->>CPU: Initialize Stack Pointer sp = 0x2000_3FF0
    CPU->>UART: Write Divisor Latches (115200 Baud)
    CPU->>UART: Stream "SMVDU TITAN-X Booting..."
    UART-->>External: Serial ASCII Transmission on uart_tx[0]
    CPU->>DDR: Jump to 0x8000_0000 (jr t4)
    DDR-->>CPU: Fetch Kernel Image & Execute
```

### Detailed Execution Phase Breakdown:
1. **Cycle 0 - 5 (Power-On Reset)**: `rst_n` deasserts. `reset_sync.v` synchronizes deassertion to the 100 MHz system clock. `bus_rst_n` goes high, enabling crossbar arbiters and peripheral clocks. `core_rst_n` is held low by `secure_boot.v`.
2. **Cycle 6 - 850 (Firmware Verification)**: The secure boot controller streams BootROM contents through `sha256_engine.v`, accumulating the 256-bit hash. Upon matching the embedded OTP root-of-trust key, `boot_pass` asserts.
3. **Cycle 851 (CPU Awakening)**: `core_rst_n` transitions high. Core 0 initializes its Program Counter to `0x1000_0000` (`RESET_PC`). Cores 1..3 query `mhartid`, detect non-zero thread IDs, and execute `wfi` to park.
4. **Cycle 852 - 875 (Peripheral Bring-up)**: Core 0 executes early initialization from BootROM: sets up machine trap vector (`mtvec`), configures UART0 baud rate generator (`0x4000_0000`), and streams the ASCII boot banner string.
5. **Cycle 876+ (Operating System Handoff)**: Core 0 executes `jr t4` ($t4 = 	ext{0x8000\_0000}$), transitioning fetch traffic from BootROM to DDR4 SDRAM to boot the OS kernel.

---

## 12.2 L1 Cache Miss, L2 Cache Hit & Line Refill Cycle Trace

This operational walkthrough traces a data read miss in Core 0's L1 Data Cache that results in an L2 cache hit:

| Cycle | Pipeline / Bus Component | Action / Handshake | Signal State & Values |
| :---: | :--- | :--- | :--- |
| **$T_0$** | Core 0 `rv_execute` | CPU issues `ld x5, 0x40(x10)` | `alu_result = 0x0000_1040`, `mem_read = 1` |
| **$T_1$** | Core 0 `rv_dcache` | Probes L1 tag array across 4 ways | Tag compare mismatch; L1 Cache Miss detected |
| **$T_2$** | Core 0 `dmem_axi` (M4) | Asserts AXI4 read address valid | `axm_arvalid[4] = 1`, `axm_araddr = 0x0000_1040`, `arlen = 7` |
| **$T_3$** | AXI4 Crossbar (`u_crossbar`)| Decodes `araddr[39:28] == 12'h000` | Routes request to Slave 3 (L2 Cache); `axs_arvalid[3] = 1` |
| **$T_4$** | L2 Controller (`l2_cache_ctrl`)| Transitions to `ST_TAG_LU` | Probes 4-way L2 tag directory; Valid bit = 1, Tag Matches |
| **$T_5$** | L2 Data Array (`l2_data_array`)| L2 Cache Hit resolved | 64-byte line accessed across interleaved SRAM banks |
| **$T_6$** | AXI4 Crossbar Return | Returns first 64-bit beat to Core 0 | `axm_rvalid[4] = 1`, `axm_rdata = Word 0`, `axm_rlast = 0` |
| **$T_7 - T_{12}$**| Burst Streaming | Returns beats 1 through 6 | Successive words streamed over crossbar fabric |
| **$T_{13}$**| Burst Completion | Returns final 64-bit beat | `axm_rvalid[4] = 1`, `axm_rdata = Word 7`, `axm_rlast = 1` |
| **$T_{14}$**| L1 D-Cache Allocation | Line written to L1 SRAM array | Tag written, Valid set, requested word forwarded to `x5` |

Total Latency from Load Issue to GPR Commit: **14 Clock Cycles**.

---

## 12.3 External Peripheral Interrupt Servicing, Claim & Completion Flow

This walkthrough traces the servicing of an incoming UART0 receive interrupt:

```mermaid
sequenceDiagram
    autonumber
    participant UART as UART 0 (u_uart0)
    participant PLIC as PLIC (u_plic)
    participant CPU as Core 0 CPU
    participant ISR as OS Interrupt Handler

    UART->>PLIC: Assert uart_irq (Line 20)
    PLIC->>PLIC: Set pending[20] = 1; Evaluate Priority > Threshold
    PLIC->>CPU: Assert External Interrupt line (meip = 1)
    CPU->>CPU: Trap on meip: mepc <= PC, mcause <= 0x8000_0000_0000_000B
    CPU->>ISR: Vector to mtvec BASE address
    ISR->>PLIC: Read Claim Register (0x0C20_0004)
    PLIC-->>ISR: Returns Interrupt ID = 20; Clears pending[20]
    ISR->>UART: Read RBR Register (0x4000_0000) to fetch character
    UART-->>ISR: Returns ASCII byte; Deasserts uart_irq
    ISR->>PLIC: Write 20 to Complete Register (0x0C20_0004)
    PLIC->>PLIC: Acknowledge completion; Ready for next priority
    ISR->>CPU: Execute MRET (Restore PC <= mepc, re-enable MIE)
```

---

## 12.4 Continuous Video Streaming & Framebuffer DDR4 Swapping Trace

This walkthrough traces pixel flow from the external camera sensor through memory to HDMI output:
1. **Camera Deserialization**: High-speed MIPI D-PHY lanes deserialize incoming packets in `mipi_csi2_rx`. Header ECC and payload CRC are verified.
2. **ISP Processing**: Raw Bayer CFA pixel streams pass through `isp_pipeline` for bad pixel removal, demosaicing to 24-bit RGB, and gamma correction.
3. **VDMA Ingestion**: The VDMA engine writes 64-bit bursts of RGB pixels into Framebuffer 0 in DDR4 RAM (`0x8800_0000`) over Crossbar Master port M13.
4. **Circular Swap**: Upon receiving frame valid (`isp_tlast`), VDMA atomically swaps the write pointer to Framebuffer 1, while the read pointer reads completed Framebuffer 0.
5. **HDMI TMDS Serialization**: VDMA bursts Framebuffer 0 pixels into `hdmi_ctrl`. 8b/10b encoders serialize the data onto 3 differential TMDS channels at 742.5 MHz, driving crisp 1080p60 video to the display.
