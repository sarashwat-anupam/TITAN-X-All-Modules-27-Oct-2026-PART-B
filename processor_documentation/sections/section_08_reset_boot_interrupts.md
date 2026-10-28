# Part VIII: Reset, Boot, Interrupts, and Exceptions

## 8.1 Power-On Reset Deassertion Sequencing & Clock Domain Handshake

The reset infrastructure of TITAN-X is architected to guarantee deterministic initialization of all sequential elements without metastability, runt clock pulses, or race conditions.

```mermaid
flowchart TD
    ExtRST["External Reset Pin<br/>rst_n (Active-Low)"] --> ResetSync["reset_sync<br/>Asynchronous Assert<br/>Synchronous Deassert"]
    SysClk["System Clock<br/>clk (100 MHz)"] --> ResetSync
    
    ResetSync --> SecBootGate{"Secure Boot Passed<br/>or Bypass Active?"}
    SecBootGate -->|Yes| CoreRstN["core_rst_n Released<br/>CPU Cluster Active"]
    SecBootGate -->|No (Authentication)| HoldRst["Hold CPU in Reset<br/>Execute SHA-256 Auth"]
    
    ResetSync --> BusRstN["bus_rst_n Released<br/>Crossbar & APB Active"]
    ResetSync --> DDRRstN["ddr_reset_n Released<br/>PHY Calibration"]
```

### 1. Reset Synchronizer Architecture
Implemented in [`common/reset_sync/reset_sync.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/common/reset_sync/reset_sync.v):
- **Asynchronous Assertion**: When `rst_n` transitions low, output reset asserts within gate propagation delay ($pprox 0.2 	ext{ ns}$ in SkyWater 130nm), driving all pipeline registers, FSMs, and arbiters to known defaults.
- **Synchronous Deassertion**: When `rst_n` transitions high, a 2-stage D flip-flop shift register clocked by the local domain clock synchronizes the rising edge, ensuring all registers leave reset synchronously on the rising clock edge with zero setup/hold timing violations.

---

## 8.2 Hardware Root-of-Trust Secure Boot & BootROM Zero-Stage Loader

### 1. Secure Boot Engine (`secure_boot`)
Located at [`security/secure_boot/secure_boot.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/security/secure_boot/secure_boot.v):
1. **Power-On Hold**: Upon power-on reset, `core_rst_n` remains held low while `bus_rst_n` is released.
2. **Digest Computation**: The hardware engine reads the 64KB boot image from BootROM ([`top/axi_rom/axi_rom.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/axi_rom/axi_rom.v)) and computes its SHA-256 digest via [`sha256_engine.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/sha256_engine/sha256_engine.v).
3. **ECDSA Verification**: The digest is checked against the authoritative public key stored in embedded OTP fuses ([`envm_ctrl.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/security/envm_ctrl/envm_ctrl.v)) using the elliptic curve accelerator ([`ecdsa_engine.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/security/ecdsa_engine/ecdsa_engine.v)).
4. **Core Release**: If valid, `boot_pass` asserts, releasing `core_rst_n` and allowing Core 0 to begin execution at vector `0x1000_0000`.

### 2. Zero-Stage Bootloader Flow (`firmware/bootrom.S`)
The authoritative zero-stage boot assembly firmware executes the following initialization sequence:
```assembly
# SMVDU TITAN-X Zero-Stage Boot Sequence (bootrom.S)
.section .text.init
.globl _start
_start:
    csrr  t0, mhartid           # Query Hardware Thread ID
    bnez  t0, park_secondary    # Park Cores 1..3 in WFI loop
    
    # 1. Initialize Stack Pointer in On-Chip SRAM (0x2000_3FF0)
    la    sp, _stack_top
    
    # 2. Configure Trap Vector Base Address
    la    t1, early_trap_handler
    csrw  mtvec, t1
    
    # 3. Initialize UART0 at 0x4000_0000 (115200 Baud, 8N1)
    li    t2, 0x40000000        # UART0 Base Address
    li    t3, 0x83              # LCR = DLAB | 8-bit
    sb    t3, 3(t2)
    li    t3, 54                # DLL = 54 (100MHz / (16 * 115200))
    sb    t3, 0(t2)
    li    t3, 0x03              # LCR = 8-bit, 1 stop bit, no parity
    sb    t3, 3(t2)
    
    # 4. Transmit Boot Banner over UART0
    la    a0, boot_banner_msg
    jal   ra, uart_puts
    
    # 5. Jump to DDR4 System RAM (0x8000_0000)
    li    t4, 0x80000000
    jr    t4

park_secondary:
    wfi                         # Wait For Interrupt (Software IPI from Core 0)
    j     park_secondary
```

---

## 8.3 Core-Local Interruptor (CLINT)

The Core-Local Interruptor ([`clint.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/clint/clint.v)) is mapped at `0x0200_0000` to manage real-time timer interrupts and inter-processor software interrupts (IPIs):

### Register Memory Map
| Offset | Register Name | Width | Access | Functional Role |
| :---: | :--- | :---: | :---: | :--- |
| `0x0000` - `0x000C` | `msip[0]` - `msip[3]` | 32 | R/W | Machine Software Interrupt Pending for Cores 0..3 (Bit 0 drives `MSIP`) |
| `0x0010` | `msip[4]` | 32 | R/W | Software Interrupt Pending for Security Monitor Core |
| `0x4000` - `0x4018` | `mtimecmp[0]` - `mtimecmp[3]`| 64 | R/W | 64-bit Timer Compare values for Cores 0..3 |
| `0x4020` | `mtimecmp[4]` | 64 | R/W | 64-bit Timer Compare value for Monitor Core |
| `0xBFF8` | **`mtime`** | 64 | R/W | Free-running 64-bit hardware real-time cycle counter |

### Timer Interrupt Trigger Rule
The timer interrupt line `mtip[c]` drives bit 7 of the core's `mip` CSR:
```verilog
assign mtip[c] = (mtime >= mtimecmp[c]);
```

---

## 8.4 Platform-Level Interrupt Controller (PLIC)

The Platform-Level Interrupt Controller ([`plic.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/plic/plic.v)) is mapped at `0x0C00_0000`. It arbitrates 186 external device interrupt sources across 10 target contexts (5 harts x Machine & Supervisor modes):

```mermaid
flowchart TD
    subgraph Sources["186 External Interrupt Sources"]
        UART_IRQ["UART 0..4 (IRQ 20..24)"]
        CAN_IRQ["CAN 0..1 (IRQ 25..26)"]
        ETH_IRQ["GbE MAC (IRQ 27)"]
        USB_IRQ["USB OTG (IRQ 28)"]
        MIPI_IRQ["MIPI / Video (IRQ 29..31)"]
        SEC_IRQ["Crypto Enclave (IRQ 10..13)"]
    end

    subgraph PLIC_Core["PLIC Arbitration Core"]
        Prio["Priority Registers (3-bit, 0..7)<br/>0x0000_0004 - 0x0000_02EC"]
        Pend["Pending Array (186-bit)"]
        Enables["Context Enable Bitmasks<br/>0x0000_2000 - 0x0000_2238"]
        Arbiter["Priority Encoder & Threshold Comparator"]
    end

    subgraph Targets["Core Contexts"]
        Core0_M["Core 0 Machine (MEIP)"]
        Core0_S["Core 0 Supervisor (SEIP)"]
        CoreN["Cores 1..4 (M / S)"]
    end

    Sources --> Pend
    Prio --> Arbiter
    Pend --> Arbiter
    Enables --> Arbiter
    Arbiter --> Core0_M
    Arbiter --> Core0_S
    Arbiter --> CoreN
```

### Atomic Claim / Complete Handshake Flow
1. **Interrupt Assertion**: When a peripheral asserts an interrupt, the corresponding bit in the PLIC `pending` register is set.
2. **Arbitration**: The PLIC priority encoder identifies the highest-priority enabled interrupt that exceeds the context's `threshold`. It asserts `meip` to the targeted core.
3. **Claim**: The CPU interrupt service routine reads the `claim` register at offset `0x0020_0004 + context * 0x1000`. This atomically returns the active interrupt ID and clears the pending bit.
4. **Completion**: Upon finishing servicing, the CPU writes the serviced interrupt ID back to the `claim/complete` register, signaling the PLIC that the line is ready for subsequent requests.

---

## 8.5 Trap Entry, Exception Vectoring & MRET State Restoration

When an exception (e.g., illegal instruction, load page fault, ecall) or an unmasked interrupt occurs:
1. `mepc` captures the PC of the trapped instruction (or next sequential PC for ecall).
2. `mcause` records the exception/interrupt cause code (Bit 63 = 1 for interrupts).
3. `mtval` captures exception-specific diagnostic data (e.g., bad virtual address on page faults).
4. `mstatus.MPIE` captures current `mstatus.MIE`, and `mstatus.MIE` is cleared to disable interrupts.
5. `mstatus.MPP` preserves the prior privilege mode (User, Supervisor, or Machine).
6. PC is vectored to `mtvec.BASE`. If `mtvec.MODE == 1` (vectored) and the trap is an interrupt, $PC \leftarrow mtvec.BASE + 4 	imes cause$.
7. **MRET Instruction**: Restores $PC \leftarrow mepc$, $mstatus.MIE \leftarrow mstatus.MPIE$, and drops privilege level back to `mstatus.MPP`.
