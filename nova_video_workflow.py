"""Run an exported ComfyUI API workflow with explicit input bindings."""
import argparse
import copy
import json
from pathlib import Path
from nova_ai_video import VideoEngine

def bind_workflow(template,bindings,values):
    workflow=copy.deepcopy(template)
    if set(values)!=set(bindings): raise ValueError("Input bindings mismatch")
    for name,value in values.items():
        node,field=bindings[name]
        inputs=workflow[str(node)]["inputs"]
        if field not in inputs: raise ValueError("Unknown workflow input: "+field)
        if isinstance(inputs[field],list): raise ValueError("Cannot overwrite node connection")
        inputs[field]=value
    return workflow

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("manifest",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--endpoint",default="http://127.0.0.1:8188")
    args=parser.parse_args()
    spec=json.loads(args.manifest.read_text(encoding="utf-8"))
    workflow=bind_workflow(spec["workflow"],spec["bindings"],spec["values"])
    print(VideoEngine(args.endpoint).generate(workflow,args.output))
if __name__=="__main__": main()
