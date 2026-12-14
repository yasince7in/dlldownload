"""Local Studio launcher."""
import subprocess
import sys
import time
import webbrowser
from pathlib import Path
from urllib.request import urlopen

def main():
    root=Path(__file__).resolve().parent
    url="http://127.0.0.1:8765/"
    child=subprocess.Popen([sys.executable,str(root/"nova_studio.py")],cwd=root)
    try:
        deadline=time.monotonic()+30
        while time.monotonic()<deadline:
            if child.poll() is not None:
                return child.returncode or 1
            try:
                with urlopen(url,timeout=1) as response:
                    ready=b"NOVA / STUDIO" in response.read(65536)
            except OSError:
                ready=False
            if ready and child.poll() is None:
                webbrowser.open(url)
                return child.wait()
            time.sleep(.5)
        print("Studio readiness timed out.",file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    finally:
        if child.poll() is None:
            child.terminate()
            try:child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()

if __name__=="__main__":
    sys.exit(main())
