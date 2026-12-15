"""Rank eligible profiles using local render history, not visual quality claims."""
def select_profiles(eligible,history,mode="balanced"):
    if mode not in ("fast","balanced","cinema"):
        raise ValueError("Unknown quality mode")
    profiles=sorted(set(tuple(p) for p in eligible),key=lambda p:p[0]*p[1],reverse=True)
    if not profiles:raise ValueError("No eligible profiles")
    records={(r["width"],r["height"]):r for r in history}
    def unreliable(p):
        r=records.get(p,{})
        attempts=r.get("attempts",0)
        oom=r.get("oom_attempts",0)
        return (oom>=2 and oom*2>=attempts) or (attempts>=3 and r.get("rendered",0)*2<attempts)
    import math
    def measured_time(p):
        r=records.get(p,{})
        t=r.get("mean_seconds")
        return t if r.get("rendered",0)>=3 and isinstance(t,(int,float)) and math.isfinite(t) and t>0 else None
    times=[measured_time(p) for p in profiles]
    comparable=all(t is not None for t in times)
    baseline=min(times) if comparable else 1
    def rank(p):
        r=records.get(p,{})
        area=p[0]*p[1]
        if mode=="fast":return (unreliable(p),measured_time(p) if comparable else area,area)
        reviewed=r.get("reviewed",0)
        quality=(r.get("accepted",0)+3)/(reviewed+3) if reviewed>=3 else 1
        if mode=="cinema":return (unreliable(p),-area*quality**2)
        rate=(r.get("rendered",0)+2)/(r.get("attempts",0)+2)
        cost=max(1,measured_time(p)/baseline)**0.5 if comparable else 1
        return (unreliable(p),-area*rate*quality**2/cost)
    return sorted(profiles,key=rank)
