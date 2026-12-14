"""Stable local benchmark identity without serial numbers or hostnames."""
import hashlib
import json
import platform

def fingerprint(devices, driver_version, ram_bytes=None, system=None):
    if not devices or not isinstance(driver_version,str) or not driver_version.strip():
        return None
    gpus=[]
    for device in devices:
        name=device.get("name")
        total=device.get("total_mib")
        if not isinstance(name,str) or not name.strip() or type(total) is not int or total<=0:
            return None
        gpus.append((name.strip(),total))
    payload={"schema":1,"gpus":gpus,"driver":driver_version.strip(),"ram":ram_bytes,"system":system or platform.system(),"architecture":platform.machine()}
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":")).encode()).hexdigest()
