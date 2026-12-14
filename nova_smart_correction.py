def correction(verdict):
    checks=verdict.get("checks",{})
    failed={k for k,v in checks.items() if v=="fail"}
    guidance=[]
    for key,tip in (
        ("identity","Restore exact original character proportions and facial features."),
        ("wardrobe","Preserve original clothing, accessories and colors."),
        ("environment","Preserve established decor and background layout."),
        ("lighting","Match established lighting direction and color."),
        ("artifacts","Simplify motion and avoid overlapping limbs or objects."),
        ("composition","Use a stable camera and clear subject framing.")):
        if key in failed:guidance.append(tip)
    return {"original_reference":bool(failed & {"identity","wardrobe"}),"guidance":" ".join(guidance)}
