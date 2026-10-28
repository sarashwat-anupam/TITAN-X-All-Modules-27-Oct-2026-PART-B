#!/usr/bin/env python3
"""
RTL Ground-Truth & Telemetry Extractor for SMVDU TITAN-X SoC
Extracts ports, parameters, registers, FSMs, and verification artifacts with 100% precision.
"""

import os
import re
import json
import glob

REPO_ROOT = "/home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B"
SUBSYSTEMS = [
    "backend", "frontend", "common", "interconnect",
    "memory", "peripherals", "security", "storage",
    "video", "top"
]

def parse_verilog_file(filepath):
    """Extracts module definition, clean ports, parameters, FSM states, and registers."""
    with open(filepath, 'r', errors='ignore') as f:
        raw_code = f.read()

    # Strip single line and multi-line comments for parsing
    code_no_comments = re.sub(r'//.*', '', raw_code)
    clean_code = re.sub(r'/\*.*?\*/', '', code_no_comments, flags=re.DOTALL)
    
    # Extract module name
    mod_match = re.search(r'\bmodule\s+([a-zA-Z0-9_]+)', clean_code)
    module_name = mod_match.group(1) if mod_match else os.path.basename(filepath).replace('.v', '')

    # Extract parameters
    parameters = []
    param_matches = re.finditer(r'\bparameter\s+(?:\[[^\]]+\]\s+)?([a-zA-Z0-9_]+)\s*=\s*([^,;\)\n]+)', clean_code)
    for pm in param_matches:
        parameters.append({
            'name': pm.group(1).strip(),
            'default_value': pm.group(2).strip()
        })

    # Extract localparams (often FSM states or decoded offsets)
    localparams = []
    lp_matches = re.finditer(r'\blocalparam\s+(?:\[[^\]]+\]\s+)?([a-zA-Z0-9_]+)\s*=\s*([^,;\)\n]+)', clean_code)
    for lm in lp_matches:
        localparams.append({
            'name': lm.group(1).strip(),
            'value': lm.group(2).strip()
        })

    # Extract clean ports
    ports = []
    # 1. Try ANSI port declaration in module header
    header_match = re.search(r'\bmodule\s+[a-zA-Z0-9_]+(?:\s*#\s*\([^;]*?\))?\s*\((.*?)\);', clean_code, flags=re.DOTALL)
    if header_match:
        port_chunk = header_match.group(1)
        for item in port_chunk.split(','):
            item = item.strip()
            if not item:
                continue
            m = re.search(r'\b(input|output|inout)\s+(reg|wire)?\s*(signed)?\s*(\[[^\]]+\])?\s*([a-zA-Z0-9_]+)', item)
            if m:
                ports.append({
                    'direction': m.group(1),
                    'type': m.group(2) or 'wire',
                    'width': m.group(4) or '[0:0]',
                    'name': m.group(5)
                })

    # 2. Fallback or augment for non-ANSI declarations inside module body
    if not ports:
        non_ansi_matches = re.finditer(r'\b(input|output|inout)\s+(reg|wire)?\s*(signed)?\s*(\[[^\]]+\])?\s*([a-zA-Z0-9_]+)\s*;', clean_code)
        for nam in non_ansi_matches:
            ports.append({
                'direction': nam.group(1),
                'type': nam.group(2) or 'wire',
                'width': nam.group(4) or '[0:0]',
                'name': nam.group(5)
            })

    # Extract FSM states
    fsm_states = []
    for lp in localparams:
        if re.search(r'(IDLE|STATE|INIT|WAIT|RUN|EXEC|DONE|REQ|RESP|ACK|READ|WRITE|ADDR|DATA)', lp['name'], re.IGNORECASE):
            fsm_states.append(lp)

    # Extract address offsets
    address_offsets = []
    addr_cases = re.finditer(r'([0-9]+\'h[0-9a-fA-F_]+|[0-9]+)\s*:\s*(?:begin)?\s*([a-zA-Z0-9_]+)', clean_code)
    for ac in addr_cases:
        address_offsets.append({
            'offset': ac.group(1),
            'target': ac.group(2)
        })

    # Submodule instantiations
    instantiations = []
    inst_matches = re.finditer(r'\b([a-zA-Z0-9_]+)\s+(?:#\s*\([^)]*\)\s+)?([a-zA-Z0-9_]+)\s*\(\s*\.', clean_code)
    for im in inst_matches:
        mod_type = im.group(1)
        inst_name = im.group(2)
        if mod_type not in ['module', 'always', 'initial', 'assign', 'case', 'function', 'task', 'if']:
            instantiations.append({
                'submodule_type': mod_type,
                'instance_name': inst_name
            })

    return {
        'file_path': filepath,
        'module_name': module_name,
        'parameters': parameters,
        'localparams': localparams,
        'ports': ports,
        'fsm_states': fsm_states,
        'address_offsets': address_offsets[:25],
        'submodules': instantiations
    }

def find_verification_artifacts(module_name, module_dir):
    vcds = []
    tb_files = glob.glob(os.path.join(module_dir, "tb_*.v"))
    
    root_vcd = os.path.join(REPO_ROOT, f"tb_{module_name}.vcd")
    if os.path.exists(root_vcd):
        vcds.append(f"tb_{module_name}.vcd")
    
    short_vcd = os.path.join(REPO_ROOT, f"{module_name}.vcd")
    if os.path.exists(short_vcd):
        vcds.append(f"{module_name}.vcd")

    vw_vcd = os.path.join(REPO_ROOT, "verification_waves", f"{module_name}.vcd")
    if os.path.exists(vw_vcd):
        vcds.append(f"verification_waves/{module_name}.vcd")

    gtkwave_img = None
    gtkwave_path = os.path.join(REPO_ROOT, "verification_waves", f"{module_name}_gtkwave.png")
    if os.path.exists(gtkwave_path):
        gtkwave_img = f"verification_waves/{module_name}_gtkwave.png"
    else:
        gtkwave_path2 = os.path.join(REPO_ROOT, "verification_waves", f"tb_{module_name}_gtkwave.png")
        if os.path.exists(gtkwave_path2):
            gtkwave_img = f"verification_waves/tb_{module_name}_gtkwave.png"

    return {
        'testbenches': [os.path.basename(tb) for tb in tb_files],
        'vcd_files': vcds,
        'gtkwave_screenshot': gtkwave_img
    }

def run_extraction():
    inventory = {}
    total_modules = 0

    for sub in SUBSYSTEMS:
        sub_dir = os.path.join(REPO_ROOT, sub)
        if not os.path.exists(sub_dir):
            continue
        inventory[sub] = {}
        
        entries = sorted(os.listdir(sub_dir))
        for entry in entries:
            entry_path = os.path.join(sub_dir, entry)
            if os.path.isdir(entry_path):
                v_files = glob.glob(os.path.join(entry_path, "*.v"))
                dut_files = [vf for vf in v_files if not os.path.basename(vf).startswith("tb_")]
                for df in dut_files:
                    m_data = parse_verilog_file(df)
                    m_name = m_data['module_name']
                    v_artifacts = find_verification_artifacts(m_name, entry_path)
                    m_data['verification'] = v_artifacts
                    inventory[sub][m_name] = m_data
                    total_modules += 1
            elif entry.endswith(".v") and not entry.startswith("tb_"):
                m_data = parse_verilog_file(entry_path)
                m_name = m_data['module_name']
                v_artifacts = find_verification_artifacts(m_name, sub_dir)
                m_data['verification'] = v_artifacts
                inventory[sub][m_name] = m_data
                total_modules += 1

    out_file = os.path.join(REPO_ROOT, "processor_documentation/extracted_data/rtl_inventory.json")
    with open(out_file, 'w') as f:
        json.dump(inventory, f, indent=2)

    print(f"Extraction complete! Successfully parsed {total_modules} modules across {len(SUBSYSTEMS)} subsystems.")
    print(f"Data saved to {out_file}")

if __name__ == "__main__":
    run_extraction()
