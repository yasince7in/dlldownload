"""Rank eligible profiles using local render history, not visual quality claims."""
def select_profiles(eligible,history,mode="balanced"):
    if mode not in ("fast","balanced","cinema"):
        raise ValueError("Unknown quality mode")
    profiles=sorted(set(tuple(p) for p in eligible),key=lambda p:p[0]*p[1],reverse=True)
    if not profiles:raise ValueError("No eligible profiles")
    records={(r["width"],r["height"]):r for r in history}
    def unreliable(p):
        r=records.get(p,{})
        return r.get("attempts",0)>=3 and r.get("rendered",0)*2<r["attempts"]
    def rank(p):
        r=records.get(p,{})
        area=p[0]*p[1]
        if mode=="fast":return (unreliable(p),area)
        if mode=="cinema":return (unreliable(p),-area)
        rate=(r.get("rendered",0)+2)/(r.get("attempts",0)+2)
        return (unreliable(p),-area*rate)
    return sorted(profiles,key=rank)
