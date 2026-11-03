#!/usr/bin/env python3
import hashlib
import os

REPO_ROOT = "/home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B"

DELIVERABLES = [
    ("/home/anupam-sarashwat/Downloads/TITAN_X_Technical_Handbook.pdf", "Official Publication PDF Handbook (Master Render)"),
    ("/home/anupam-sarashwat/Downloads/TITAN_X_Technical_Handbook.docx", "Official Publication Word Handbook (Full Justification & Seamless Header/Footer)"),
    ("/home/anupam-sarashwat/Downloads/TITAN_X_Master_Architecture_Poster_A1.pdf", "God's-Eye Master Architectural Blueprint A1 Vector PDF"),
    ("/home/anupam-sarashwat/Downloads/TITAN_X_Master_Architecture_Poster_A1_300dpi.png", "God's-Eye Master Architectural Blueprint A1 300 DPI High-Res Image"),
    (os.path.join(REPO_ROOT, "processor_documentation/release/inventories/module_instance_inventory.json"), "Machine-Readable Module Inventory (JSON, 72 modules)"),
    (os.path.join(REPO_ROOT, "processor_documentation/release/inventories/module_instance_inventory.csv"), "Machine-Readable Module Inventory (CSV, 72 modules)"),
    (os.path.join(REPO_ROOT, "processor_documentation/release/inventories/top_port_inventory.json"), "Top-Level Port & Pin Inventory (JSON, 34 ports, 143 physical pins)"),
    (os.path.join(REPO_ROOT, "processor_documentation/release/inventories/top_port_inventory.csv"), "Top-Level Port & Pin Inventory (CSV, 34 ports, 143 physical pins)"),
    (os.path.join(REPO_ROOT, "processor_documentation/release/inventories/interface_inventory.json"), "Interconnect Master/Slave & Peripheral Map (JSON)"),
    (os.path.join(REPO_ROOT, "processor_documentation/release/inventories/interface_inventory.csv"), "Interconnect Master/Slave & Peripheral Map (CSV)"),
    (os.path.join(REPO_ROOT, "processor_documentation/audit/system_datapath_traces.md"), "End-to-End System Datapath & Control Traces (6 primary flows)"),
    (os.path.join(REPO_ROOT, "processor_documentation/audit/discrepancy_register.md"), "Authoritative Discrepancy & Root-Cause Register (D01-D14)"),
    (os.path.join(REPO_ROOT, "processor_documentation/audit/claim_to_evidence_matrix.md"), "Claim-to-Evidence Matrix (CLM-01 to CLM-20)"),
    (os.path.join(REPO_ROOT, "processor_documentation/audit/hierarchy_tree.md"), "Visual ASCII System Hierarchy Tree"),
    (os.path.join(REPO_ROOT, "processor_documentation/audit/repo_baseline_inventory.md"), "Repository Baseline Inventory & Toolchain Verification")
]

def sha256_file(filepath):
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def main():
    lines = [
        "# SMVDU TITAN-X Release Deliverables & Cryptographic Checksums",
        "",
        "**Release Date:** November 3, 2026  ",
        "**Git Commit / Branch:** `audit/master-execution-v7`  ",
        "**Standard:** SHA-256 Cryptographic Digest Verification  ",
        "",
        "---",
        "",
        "## 1. Master Publication Deliverables",
        "",
        "| Deliverable Description | Local Path / Filename | Size (Bytes) | SHA-256 Cryptographic Checksum |",
        "| :--- | :--- | :---: | :--- |"
    ]

    for fpath, desc in DELIVERABLES:
        bname = os.path.basename(fpath)
        if not os.path.exists(fpath):
            lines.append(f"| {desc} | `{bname}` | **MISSING** | **MISSING** |")
            continue
        sz = os.path.getsize(fpath)
        chk = sha256_file(fpath)
        lines.append(f"| {desc} | `{bname}` | {sz:,} | `{chk}` |")

    lines.extend([
        "",
        "---",
        "",
        "## 2. Integrity Verification Instructions",
        "",
        "To verify the cryptographic integrity of any downloaded deliverable, run:",
        "```bash",
        "sha256sum <filename>",
        "```",
        "Compare the printed 64-character hexadecimal hash with the authoritative checksum above. Any mismatch indicates file corruption or an unauthorized modification."
    ])

    out_file = os.path.join(REPO_ROOT, "processor_documentation/release/checksums.md")
    os.makedirs(os.path.dirname(out_file), exist_ok=True)
    with open(out_file, 'w') as f:
        f.write("\n".join(lines) + "\n")
    print(f"Generated release checksums manifest: {out_file}")

if __name__ == "__main__":
    main()
