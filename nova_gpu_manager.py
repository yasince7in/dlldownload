from nova_gpu import detect

PROFILES=((960,544),(640,384),(384,256))

def candidates(devices):
    free=max((d["free_mib"] for d in devices),default=0)
    return PROFILES if free>=24000 else PROFILES[1:] if free>=12000 else PROFILES[2:]

def is_oom(exc):
    message=str(exc).lower()
    return any(x in message for x in ("cuda out of memory","cuda error: out of memory","torch.outofmemoryerror","allocation on device"))

def render_with_fallback(render,devices=None,release=None,observe=None,history=None,mode="balanced"):
    from nova_quality_selection import select_profiles
    profiles=candidates(detect() if devices is None else devices)
    if history is not None:
        first=select_profiles(profiles,history,mode)[0]
        profiles=[first]+[p for p in profiles if p[0]*p[1]<first[0]*first[1]]
    for i,(width,height) in enumerate(profiles):
        if observe is None:
            try:return render(width,height)
            except RuntimeError as exc:
                if not is_oom(exc) or i==len(profiles)-1:raise
                if release:release()
            continue
        from nova_gpu_telemetry import Telemetry
        import time
        started=time.monotonic()
        outcome='failed'
        telemetry=Telemetry()
        try:
            with telemetry:
                result=render(width,height)
            outcome='rendered'
            return result
        except RuntimeError as exc:
            if is_oom(exc):outcome="oom"
            if not is_oom(exc) or i==len(profiles)-1:raise
            if release:release()
        finally:
            try:
                observe({"width":width,"height":height,"seconds":time.monotonic()-started,"outcome":outcome,"gpu":telemetry.report()})
            except Exception:
                import logging
                logging.getLogger(__name__).exception("GPU observation failed")
