# SMVDU TITAN-X Release Deliverables & Cryptographic Checksums

**Release Date:** November 3, 2026  
**Git Commit / Branch:** `audit/master-execution-v7`  
**Standard:** SHA-256 Cryptographic Digest Verification  

---

## 1. Master Publication Deliverables

| Deliverable Description | Local Path / Filename | Size (Bytes) | SHA-256 Cryptographic Checksum |
| :--- | :--- | :---: | :--- |
| Official Publication PDF Handbook (Master Render) | `TITAN_X_Technical_Handbook.pdf` | 7,884,983 | `bfbb71bd9622a290691601cc3adba4547a0010cf4c13a8684c451a5fbe42f809` |
| Official Publication Word Handbook (Full Justification & Seamless Header/Footer) | `TITAN_X_Technical_Handbook.docx` | 10,171,420 | `6c6cb7743fe2892fddf8f7b22377b8c0cc5bdb2807a6ad1406b6c7b6e1e4061a` |
| God's-Eye Master Architectural Blueprint A1 Vector PDF | `TITAN_X_Master_Architecture_Poster_A1.pdf` | 205,757 | `f10c8093184d4c5a65548b86b63bede41b0976fe74bc54028cefecb69ae69000` |
| God's-Eye Master Architectural Blueprint A1 300 DPI High-Res Image | `TITAN_X_Master_Architecture_Poster_A1_300dpi.png` | 3,727,638 | `96013400410b404a736573e3656738ae5ada43bd2489e25e303a20cc99d4be1b` |
| Complete 4-in-1 Master Deliverables Zip Archive | `TITAN_X_Final_Deliverables_Bundle.zip` | 18,740,944 | `d724a60eae5c529ef93c4d04087c4a078f8ae454d1da33cb635cd1da91db6300` |
| Machine-Readable Module Inventory (JSON, 72 modules) | `module_instance_inventory.json` | 71,632 | `1e628004b140285a6b42ba290ee4bfa41f247eeca7962aa2055d1cfd9f39b4e2` |
| Machine-Readable Module Inventory (CSV, 72 modules) | `module_instance_inventory.csv` | 24,532 | `87f778e8dc6166b1f44e924ed6ef6168749a3cdb32ded149fbf6b3838db4d2d8` |
| Top-Level Port & Pin Inventory (JSON, 34 ports, 143 physical pins) | `top_port_inventory.json` | 8,330 | `7f1bfda043da7bc6fc3d94f145e92fbce250ad65071ff4132c58d18ca1c1a7a3` |
| Top-Level Port & Pin Inventory (CSV, 34 ports, 143 physical pins) | `top_port_inventory.csv` | 3,842 | `23bc486c86a04828f05a6d2a69d68a885ffaac68b102ac3674be5dfb0728102b` |
| Interconnect Master/Slave & Peripheral Map (JSON) | `interface_inventory.json` | 10,926 | `8c6d11006d3e08a16ffe7e9f2a947cf5d4be685ebc6a715ed577b9cda96da1db` |
| Interconnect Master/Slave & Peripheral Map (CSV) | `interface_inventory.csv` | 5,519 | `8f531b26fa237f428f23002ed890fc8dbc7ecbe5125dd7502ea7fdd51e6c216d` |
| End-to-End System Datapath & Control Traces (6 primary flows) | `system_datapath_traces.md` | 18,965 | `db992441cc5b6f5f4786f8b1c2d8646c8bd2179d9320c8b26afd8d60bdea63de` |
| Authoritative Discrepancy & Root-Cause Register (D01-D14) | `discrepancy_register.md` | 16,620 | `6e44ffd91816b11c36922cdb4babe3221f7acab7603c0fd47487924af03aa08b` |
| Claim-to-Evidence Matrix (CLM-01 to CLM-20) | `claim_to_evidence_matrix.md` | 13,310 | `a402e27eba4dd512ab74ea3b3517145551f62adf98675b7a4fe4711af3925b77` |
| Visual ASCII System Hierarchy Tree | `hierarchy_tree.md` | 9,461 | `84316dcad54c9fe9892d06225e2e33ccbb6db0162de09e5963a0c8406dc59ff6` |
| Repository Baseline Inventory & Toolchain Verification | `repo_baseline_inventory.md` | 11,944 | `998219fee650f5701108b7e9bd8d4f81a119552f6d2accaf8cff2c5bff3ba8bb` |

---

## 2. Integrity Verification Instructions

To verify the cryptographic integrity of any downloaded deliverable, run:
```bash
sha256sum <filename>
```
Compare the printed 64-character hexadecimal hash with the authoritative checksum above. Any mismatch indicates file corruption or an unauthorized modification.
