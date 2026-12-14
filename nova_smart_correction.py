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
    motion=(verdict.get("motion") or {}) if verdict.get("failure_kind")=="motion" else {}
    if motion.get("freeze_seconds",0)>=1:
        guidance.append("Maintain continuous subtle subject movement throughout the shot.")
    if motion.get("abrupt_changes_seconds"):
        guidance.append("Use one uninterrupted shot with smooth camera and subject motion.")
    if motion.get("brightness_reversals",0)>=3:
        guidance.append("Keep exposure and illumination stable; avoid unintended flicker.")
    return {"original_reference":bool(failed & {"identity","wardrobe"}),"guidance":" ".join(guidance)}
