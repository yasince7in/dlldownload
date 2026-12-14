import threading,time
from nova_gpu import detect

class Telemetry:
    def __init__(self,probe=detect,interval=1.0):
        if interval<=0:raise ValueError("Invalid sampling interval")
        self.probe=probe
        self.interval=interval
        self.samples=[]
        self.stop_event=threading.Event()
        self.thread=None
    def sample(self):
        devices=self.probe()
        self.samples.append({"seconds":time.monotonic()-self.started,"devices":devices})
    def loop(self):
        while not self.stop_event.wait(self.interval):
            self.sample()
    def __enter__(self):
        self.started=time.monotonic()
        self.sample()
        self.thread=threading.Thread(target=self.loop,daemon=True)
        self.thread.start()
        return self
    def __exit__(self,*args):
        self.stop_event.set()
        self.thread.join()
        self.sample()
    def report(self):
        peaks={}
        for sample in self.samples:
            for i,d in enumerate(sample["devices"]):
                key=f"{i}:{d['name']}"
                peaks[key]=max(peaks.get(key,0),d["total_mib"]-d["free_mib"])
        return {"sample_count":len(self.samples),"observed_device_used_mib":peaks,"available":bool(peaks)}
