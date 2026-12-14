CHECKS=("identity","wardrobe","environment","lighting","artifacts","composition")

def instruction(roles):
    return ("Inspect images in this exact order: "+", ".join(roles)+
    ". Compare candidate frames with the same-speaker reference when supplied. "
    "Compare preceding shot only for intended continuity, not identity across different speakers. "
    "Ignore intentional camera changes. Never infer audio or lip sync from stills. "
    "Return JSON with accepted boolean, feedback string, and checks object. "
    "Every check must be pass, fail, or unknown: "+", ".join(CHECKS)+
    ". Use unknown if evidence is insufficient. Any fail requires rejection and concrete feedback.")

def validate(verdict):
    if type(verdict.get("accepted")) is not bool or not isinstance(verdict.get("feedback"),str):
        raise ValueError("Invalid visual review")
    checks=verdict.get("checks")
    if not isinstance(checks,dict) or set(checks)!=set(CHECKS) or any(v not in ("pass","fail","unknown") for v in checks.values()):
        raise ValueError("Invalid visual check results")
    failed=[k for k,v in checks.items() if v=="fail"]
    if failed:
        verdict["accepted"]=False
        verdict["feedback"]="Failed visual checks: "+", ".join(failed)+". "+verdict["feedback"]
    return verdict
