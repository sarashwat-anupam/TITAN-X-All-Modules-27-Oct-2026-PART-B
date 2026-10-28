import re
import json

def clean_ports(raw_code):
    # Strip comments
    code = re.sub(r'//.*', '', raw_code)
    code = re.sub(r'/\*.*?\*/', '', code, flags=re.DOTALL)
    
    ports = []
    # Find module declaration header
    mod_match = re.search(r'\bmodule\s+[a-zA-Z0-9_]+(?:\s*#\s*\([^)]*\))?\s*\((.*?)\);', code, flags=re.DOTALL)
    if mod_match:
        port_block = mod_match.group(1)
        # Match each port line
        for line in port_block.split(','):
            line = line.strip()
            if not line:
                continue
            m = re.match(r'(input|output|inout)\s+(reg|wire)?\s*(signed)?\s*(\[[^\]]+\])?\s*([a-zA-Z0-9_]+)', line)
            if m:
                ports.append({
                    'direction': m.group(1),
                    'type': m.group(2) or 'wire',
                    'width': m.group(4) or '[0:0]',
                    'name': m.group(5)
                })
    return ports

print("Port cleaner logic defined.")
