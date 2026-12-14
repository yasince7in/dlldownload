"""Prompt-based Wan camera control; upstream reference clips are not Wan inputs."""
import re
from pathlib import Path

PRESETS={
"orbit":("Yörünge","Smooth camera orbit around the subject, stable subject scale"),
"dolly_in":("Yaklaşma","Slow physical dolly forward, natural parallax, no digital zoom"),
"dolly_out":("Uzaklaşma","Smooth backward dolly revealing the environment"),
"tracking":("Takip","Side tracking shot matching the subject's walking speed"),
"crane":("Vinç","Smooth rising crane shot revealing the surrounding set"),
"pan":("Panorama","Slow horizontal pan revealing the scene"),
"static":("Sabit","Locked tripod shot, fixed framing"),
"handheld":("El kamerası","Subtle natural handheld movement, stable framing"),
"product":("Ürün çekimi","Slow orbit around the product, consistent studio lighting"),
"fpv":("Drone","Continuous forward aerial camera flight, smooth trajectory"),
}
def apply_camera(prompt,key):
    if key not in PRESETS: raise ValueError("Unknown camera preset")
    return prompt.strip()+". Camera direction: "+PRESETS[key][1]+". Single continuous shot, no abrupt cuts."

def reference_catalog(root):
    """Read installed upstream template directories without executing their code."""
    templates=Path(root)/"templates"
    result=[]
    for p in sorted(templates.iterdir()):
        if p.is_dir() and re.fullmatch(r"[A-Z]+[0-9]+-[A-Za-z0-9_-]+",p.name) and (p/"template.ts").is_file():
            result.append({"id":p.name,"reference_clip":(p/"pill.mp4").is_file(),"preview":(p/"preview.gif").is_file()})
    return result
