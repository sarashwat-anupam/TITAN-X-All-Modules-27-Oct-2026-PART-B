# Part XIV: Diagram Engineering Requirements

## 14.1 Mermaid Architecture & Vector Graphic Palette Tokens

To ensure publication-grade visual clarity in both digital PDF viewing and physical monochrome printing, all architecture diagrams in this handbook adhere to the following visual tokens:

```
+-----------------------------------------------------------------------------------------------+
|                                 DIAGRAM TOKEN SPECIFICATIONS                                  |
+---------------------+-------------------+-----------------------------------------------------+
| Semantic Element    | Hex Color Code    | Visual Role / Usage                                 |
+---------------------+-------------------+-----------------------------------------------------+
| Background (Canvas) | `#FFFFFF`         | Pure white high-contrast background                 |
| Primary Box Fill    | `#F8FAFC`         | Subtle light gray fill for core modules             |
| Primary Box Border  | `#334155`         | Deep slate 1.5px solid border                       |
| Highlight / Cluster | `#E0F2FE`         | Soft ice blue for multi-core compute cluster        |
| Highlight Border    | `#0284C7`         | Cyan-blue emphasis border                           |
| Interconnect Matrix | `#FEF3C7`         | Amber warm tone for crossbar and bus fabrics        |
| Memory Hierarchy    | `#F0FDF4`         | Mint green tone for caches and DDR4 memory          |
| Security Enclave    | `#FEE2E2`         | Soft rose tone for cryptographic root-of-trust      |
| Text / Labels       | `#0F172A`         | Near-black high-legibility sans-serif typography    |
| Bus Width Annotation| `[AW-1:0]`        | Formal bus notation inside parentheses              |
+---------------------+-------------------+-----------------------------------------------------+
```

### Diagram Design Rules:
1. **Zero Text Truncation**: All node labels use explicit wrapping `<br/>` tags to prevent label clipping across page margins.
2. **Deterministic Layouts**: Top-to-bottom (`flowchart TB`) or Left-to-right (`flowchart LR`) layouts are used exclusively to maintain readability.
3. **Formal Port & Signal Mapping**: Signal flows across subsystems include directional arrows with exact bus names and widths annotated on connecting edges.

---

## 14.2 Structural Legend & Bus Syntax Notation

- **Thick Solid Arrows (`-->`)**: Primary synchronous data busses (e.g., AXI4 64-bit data, APB 32-bit registers).
- **Dashed Arrows (`-.->`)**: Asynchronous control, interrupt strobes, and MESI coherency invalidation probes.
- **Bi-directional Arrows (`<-->`)**: Coherent interfaces and dual-clock asynchronous FIFO handshake channels.
