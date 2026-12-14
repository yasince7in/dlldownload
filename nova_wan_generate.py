import argparse
from pathlib import Path
from nova_ai_video import VideoEngine
from nova_production import upload_reference

def graph(prompt,reference=None,width=640,height=384,frames=49,seed=42):
    if not prompt.strip(): raise ValueError("Prompt required")
    if not all(type(v) is int and 32<=v<=1280 and v%32==0 for v in (width,height)): raise ValueError("Dimensions must be multiples of 32")
    if type(frames) is not int or not 5<=frames<=121 or (frames-1)%4: raise ValueError("Frames must be 4n+1")
    g={}
    def node(i,kind,**inputs):
        g[str(i)]={"class_type":kind,"inputs":inputs}
        return [str(i),0]
    model=node(1,"UNETLoader",unet_name="wan2.2_ti2v_5B_fp16.safetensors",weight_dtype="default")
    clip=node(2,"CLIPLoader",clip_name="umt5_xxl_fp8_e4m3fn_scaled.safetensors",type="wan",device="default")
    vae=node(3,"VAELoader",vae_name="wan2.2_vae.safetensors")
    positive=node(4,"CLIPTextEncode",clip=clip,text=prompt)
    negative=node(5,"CLIPTextEncode",clip=clip,text="blurry, distorted face, flicker, watermark, text")
    model=node(6,"ModelSamplingSD3",model=model,shift=8)
    args={"vae":vae,"width":width,"height":height,"length":frames,"batch_size":1}
    if reference: args["start_image"]=node(7,"LoadImage",image=reference)
    latent=node(8,"Wan22ImageToVideoLatent",**args)
    sampled=node(9,"KSampler",model=model,positive=positive,negative=negative,latent_image=latent,seed=seed,steps=20,cfg=5,sampler_name="uni_pc",scheduler="simple",denoise=1)
    images=node(10,"VAEDecode",samples=sampled,vae=vae)
    video=node(11,"CreateVideo",images=images,fps=24)
    node(12,"SaveVideo",video=video,filename_prefix="video/Nova",format="mp4",codec="h264")
    return g

def main():
    p=argparse.ArgumentParser()
    p.add_argument("prompt")
    p.add_argument("output",type=Path)
    p.add_argument("--reference",type=Path)
    p.add_argument("--endpoint",default="http://127.0.0.1:8188")
    a=p.parse_args()
    engine=VideoEngine(a.endpoint)
    reference=upload_reference(engine,a.reference) if a.reference else None
    print(engine.generate(graph(a.prompt,reference),a.output,timeout=7200))
if __name__=="__main__": main()
