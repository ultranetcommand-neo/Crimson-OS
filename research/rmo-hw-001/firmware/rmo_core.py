"""Rev A offline demonstration policy. No operational authority."""
import json
SCHEMA = "crimson.rmo.demo.v1"
FALLBACK = ("No approved demo loaded.", "Connect USB for lab setup.")
MAX_BYTES = 4096

def parse_packet(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("size")
    obj = json.loads(raw)
    if not isinstance(obj, dict) or set(obj) != {"schema", "mode", "directives"}:
        raise ValueError("schema")
    if obj["schema"] != SCHEMA or obj["mode"] not in ("SYNTHETIC_DEMO", "UNVERIFIED_LOCAL_NOTE"):
        raise ValueError("mode")
    directives = obj["directives"]
    if not isinstance(directives, list) or not 1 <= len(directives) <= 12:
        raise ValueError("count")
    for s in directives:
        if not isinstance(s, str) or not 1 <= len(s) <= 84 or any(ord(c)<32 or ord(c)>126 for c in s):
            raise ValueError("directive")
    return obj["mode"], tuple(directives)

def parse_demo(raw):
    mode, directives = parse_packet(raw)
    if mode != "SYNTHETIC_DEMO":
        raise ValueError("not a demo packet")
    return directives

def led_ports(layer):
    """Layer 1..12 selects one LED; zero means all OFF."""
    if type(layer) is not int or not 0 <= layer <= 12:
        raise ValueError("layer")
    if layer == 0:
        return 0, 0
    return (1 << (6-layer), 0) if layer <= 6 else (0, 1 << (12-layer))

def wrapped(s, width=20):
    return [s[i:i+width] for i in range(0,len(s),width)]
