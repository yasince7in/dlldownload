"""Studio capability registry; planned adapters are never advertised as ready."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Mode:
    engine: str
    execution: str
    integrated: bool

MODES = {
    "cinema": Mode("wan", "gpu", True),
    "fire_asset": Mode("blender_fire", "local", True),
    "live": Mode("mediapipe", "local", False),
    "portrait": Mode("liveportrait", "gpu", False),
    "story": Mode("hyperframes", "local", False),
    "education": Mode("manim", "local", False),
    "music": Mode("ace_step", "gpu", False),
}

def capabilities(available):
    return {name: {"engine": mode.engine, "execution": mode.execution,
                   "status": ("planned" if not mode.integrated else
                              "ready" if available.get(mode.engine) else "unavailable")}
            for name, mode in MODES.items()}

def select_mode(name, available):
    if name not in MODES:
        raise ValueError("Unknown studio mode: " + str(name))
    mode = MODES[name]
    if not mode.integrated:
        raise RuntimeError("Adapter not integrated: " + mode.engine)
    if not available.get(mode.engine):
        raise RuntimeError("Engine unavailable: " + mode.engine)
    return mode.engine
