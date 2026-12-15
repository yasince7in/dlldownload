"""Local-only Nova Studio. Start after ComfyUI and model installation."""
import json
from nova_camera import apply_camera, PRESETS
import base64
import tempfile
from nova_production import upload_reference
import threading
import uuid
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from nova_ai_video import VideoEngine
from nova_wan_generate import graph,compatible_graph

ROOT=Path.home()/"NovaVideos"
from nova_projects import Projects
PROJECTS=Projects(ROOT/"projects")
from nova_cast_store import CastStore
CAST=CastStore(ROOT/"cast")
JOBS={}
LOCK=threading.Lock()
MODEL_JOB={"status":"Hazır"}
PAGE="""<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Nova Studio</title><style>header{display:flex;justify-content:space-between;align-items:center;margin-bottom:48px}.brand{font-weight:800;letter-spacing:3px}.local{color:#a6b6a8;font-size:12px}h1{font-size:clamp(28px,5vw,48px);letter-spacing:-2px}#archive{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}#archive p{background:#202230;padding:16px;border-radius:12px;overflow-wrap:anywhere}body{background:#11121a;color:#eee;font:16px system-ui;max-width:760px;margin:60px auto;padding:20px}textarea,select,button{font:inherit;padding:14px;border-radius:12px;border:1px solid #444;background:#202230;color:white;box-sizing:border-box}textarea{width:100%;min-height:140px}button{background:#7054dc;cursor:pointer}video{width:100%;margin-top:20px}small{color:#aaa}</style><header><span class="brand">NOVA / STUDIO</span><span class="local">Yerel çalışma alanı</span></header><h1>Hayalindeki sahneyi oluştur.</h1><p>Film üretim stüdyosu · Yerel video motoru</p><section><input id="projectTitle" placeholder="Yeni film adı"><button id="newProject">Proje oluştur</button><select id="project"><option value="">Bağımsız video</option></select><div id="scenes"></div></section><details><summary>Otomatik yönetmen</summary><textarea id="story" placeholder="Filmin hikayesini yaz"></textarea><input id="directorModel" placeholder="Kurulu Ollama model adı"><button id="plan">Sahneleri planla</button><div id="planResult"></div></details><details open><summary>Model Merkezi ve ilk kurulum</summary><p>İlk kullanımda aşağıdaki kontrolü çalıştırın. Eksik modeller kurulmadan video üretimi doğrulanmış sayılmaz.</p><p><a style="color:#b7a5ff" href="https://github.com/yasince7in/dlldownload" target="_blank" rel="noopener noreferrer">Kurulum belgeleri</a></p><button id="modelCheck">Kurulu modelleri kontrol et</button><button id="modelInstall">Wan modellerini kur / devam et</button><progress id="modelBar" max="100" value="0"></progress><pre id="modelInstallStatus" role="status"></pre><pre id="modelReport" style="white-space:pre-wrap"></pre></details><section><h2>Nova Autopilot</h2><label>Film kadrosu <select id="filmCast" multiple size="4"></select></label><input id="reviewModel" placeholder="Kurulu görsel Ollama modeli"><label>Film kalitesi <select id="filmQuality"><option value="fast">Smart Fast</option><option value="balanced" selected>Balanced</option><option value="cinema">Cinema</option></select></label><label><input type="checkbox" id="filmLipRepair"> Deneysel dudak onarım adayı (yerel modeller gerekli)</label><button id="autoFilm">Hikayeden film oluştur</button><pre id="autoProgress" style="white-space:pre-wrap"></pre></section><input type="hidden" id="previous"><textarea id="prompt" placeholder="Bir sahne hayal et… Karakter, ortam, hareket ve kamera açısını tarif et."></textarea><p><label>Karakter referansı (PNG): <input id="reference" type="file" accept="image/png"></label></p><details><summary>Karakter kütüphanesi</summary><p><select id="cast"><option value="">Karakter seçilmedi</option></select></p><input id="castName" placeholder="Karakter adı"><textarea id="appearance" placeholder="Fiziksel görünüm"></textarea><input id="wardrobe" placeholder="Kıyafet"><input id="personality" placeholder="Kişilik"><input id="dialect" placeholder="Şive"><input id="voice" placeholder="Ses profili"><button id="saveCast">Yukarıdaki PNG ile karakter kaydet</button></details><p><label>Karakter diyaloğu (isteğe bağlı)</label><textarea id="dialogue" placeholder="Karakterin söyleyeceği sözler"></textarea><label><input type="checkbox" id="lipSync"> Dudak senkronizasyonu (yerel model gerekli)</label></p><p><label>Kamera: <select id="camera"><option value="static">Sabit</option><option value="orbit">Yörünge</option><option value="dolly_in">Yaklaşma</option><option value="dolly_out">Uzaklaşma</option><option value="tracking">Takip</option><option value="crane">Vinç</option><option value="pan">Panorama</option><option value="handheld">El kamerası</option><option value="product">Ürün çekimi</option><option value="fpv">Drone</option></select></label></p><p><select id="quality"><option value="preview">Hafif ön izleme</option><option value="standard">Standart</option></select> <button id="go">Sahne oluştur</button></p><p id="status" role="status"></p><video id="video" controls hidden></video><h2>Video arşivi</h2><div id="archive"></div><small>İlk üretim model yükleme nedeniyle uzun sürebilir.</small><script>
const go=document.querySelector('#go'),status=document.querySelector('#status'),video=document.querySelector('#video');
document.querySelector('#autoFilm').onclick=async()=>{let b=document.querySelector('#autoFilm'),p=document.querySelector('#autoProgress');b.disabled=true;go.disabled=true;try{let r=await fetch('/autopilot',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({story:document.querySelector('#story').value,model:document.querySelector('#directorModel').value,review_model:document.querySelector('#reviewModel').value,quality_mode:document.querySelector('#filmQuality').value,experimental_lip_repair:document.querySelector('#filmLipRepair').checked,cast_ids:Array.from(document.querySelector('#filmCast').selectedOptions,o=>o.value),lip_sync:document.querySelector('#lipSync').checked})}),j=await r.json();if(!r.ok)throw Error(j.error);while(true){await new Promise(r=>setTimeout(r,2000));let s=await(await fetch('/jobs/'+j.id)).json();p.textContent=s.error||s.status;if(s.progress){for(let scene of s.progress.scenes||[]){p.textContent+='\\nSahne '+(scene.index+1)+': '+scene.attempts.map(a=>(a.accepted?'Kabul edildi':a.feedback)+(a.quality_metrics?.lip_repair?' | Dudak onarımı: '+({candidate_available:'Aday hazır',original_retained:'Orijinal korundu',failed:'Başarısız'}[a.quality_metrics.lip_repair.status]||'Belirsiz'):'')).join(' / ')}}if(s.status==='Tamamlandı'){video.src='/video/'+j.id;video.hidden=false;await archive();break}if(s.status==='Hata')break}}catch(e){p.textContent=e.message}finally{b.disabled=false;go.disabled=false}};
document.querySelector('#modelCheck').onclick=async()=>{let p=document.querySelector('#modelReport');try{let r=await fetch('/models'),data=await r.json();if(!r.ok)throw Error(data.error);p.textContent=data.wan.map(x=>x.path+' : '+x.status).join('\\n')+'\\nOllama: '+data.ollama_models.join(', ')+'\\nBoş disk: '+(data.disk_free_bytes/1073741824).toFixed(1)+' GiB\\nPiper: '+(data.piper_executable?'Var':'Yok')+'\\nSes profilleri: '+data.voice_profiles.join(', ')+'\\nLip sync yapılandırması: '+(data.lipsync_config_present?'Var':'Yok')+'\\nYüz modeli: '+(data.face_landmark_present?'Var':'Yok')+'\\n'+Object.entries(data.local_dependencies||{}).map(([k,v])=>k+': '+(v?'Var':'Yok')).join('\\n');p.textContent+='\\nTürkçe konuşma doğrulaması: '+(data.whisper_ready?'Yerel model hazır':(data.whisper_error||'Yapılandırılmadı'));let h=data.hardware;if(h){let missing=Object.entries(h.tools||{}).filter(([k,v])=>!v).map(([k])=>k);p.textContent+='\\n\\nPATH üzerinde bulunamayan araçlar: '+(missing.join(', ')||'Yok')+'\\nNot: Özel klasöre kurulmuş araçlar bu listede eksik görünebilir.';p.textContent+='\\n\\nDonanım: '+h.platform+' | Python '+h.python+'\\nRAM: '+(h.ram_total_bytes==null?'Bilinmiyor':(h.ram_total_bytes/1073741824).toFixed(1)+' GiB')+'\\nGPU: '+(h.nvidia_gpus.map(g=>g.name+' | '+g.free_mib+'/'+g.total_mib+' MiB boş').join(', ')||'Algılanmadı')+'\\nSürücü: '+(h.gpu_driver_version||'Bilinmiyor')+'\\nTahmini profiller: '+(h.production_recommendation.profiles.map(p=>p.width+'×'+p.height).join(', ')||'Bilinmiyor')+'\\nGerçek üretim testi gerekli.'}}catch(e){p.textContent=e.message}};
const installButton=document.querySelector('#modelInstall');
async function modelPoll(){
  try{
    let r=await fetch('/models/install'),j=await r.json();
    if(!r.ok)throw Error(j.error);
    installButton.disabled=j.status==='İndiriliyor';
    let p=j.progress||{},pct=p.overall_total?100*p.overall_bytes/p.overall_total:0;
    document.querySelector('#modelBar').value=j.status==='Tamamlandı'?100:pct;
    document.querySelector('#modelInstallStatus').textContent=[j.status,p.path,p.status,p.overall_total?pct.toFixed(1)+'%':'',p.overall_total?(p.overall_bytes/1073741824).toFixed(2)+' / '+(p.overall_total/1073741824).toFixed(2)+' GiB':'',j.status==='İndiriliyor'&&p.status==='downloading'&&p.bytes_per_second!=null?(p.bytes_per_second/1048576).toFixed(2)+' MiB/sn':'',j.status==='İndiriliyor'&&p.status==='downloading'&&p.eta_seconds!=null?'Tahmini '+Math.ceil(p.eta_seconds/60)+' dk':'',j.error].filter(Boolean).join(' | ');
  }catch(e){document.querySelector('#modelInstallStatus').textContent=e.message}
}
installButton.onclick=async()=>{
  if(!confirm('Wan modelleri internet üzerinden indirilecek ve disk alanı kullanılacak. Devam edilsin mi?'))return;
  installButton.disabled=true;
  try{
    let r=await fetch('/models/install',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({confirm:true})}),j=await r.json();
    if(!r.ok)throw Error(j.error);
    await modelPoll();
  }catch(e){document.querySelector('#modelInstallStatus').textContent=e.message;installButton.disabled=false}
};
modelPoll();setInterval(modelPoll,2000);
async function casts(){let el=document.querySelector('#cast'),old=el.value;el.replaceChildren(new Option('Karakter seçilmedi',''));let multi=document.querySelector('#filmCast'),selected=new Set(Array.from(multi.selectedOptions,o=>o.value));multi.replaceChildren();for(let p of await(await fetch('/cast')).json()){el.add(new Option(p.name,p.id));multi.add(new Option(p.name,p.id,false,selected.has(p.id)))}el.value=old}
casts().catch(e=>status.textContent=e.message);
document.querySelector('#saveCast').onclick=async()=>{try{let file=document.querySelector('#reference').files[0];if(!file||file.size>8*1024*1024)throw Error('PNG seçin (en fazla 8 MB)');let reference=await new Promise((resolve,reject)=>{let reader=new FileReader();reader.onload=()=>resolve(reader.result.split(',')[1]);reader.onerror=reject;reader.readAsDataURL(file)});let profile={name:document.querySelector('#castName').value,appearance:document.querySelector('#appearance').value,wardrobe:document.querySelector('#wardrobe').value,personality:document.querySelector('#personality').value,dialect:document.querySelector('#dialect').value,voice_id:document.querySelector('#voice').value};let r=await fetch('/cast',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({profile,reference})}),p=await r.json();if(!r.ok)throw Error(p.error);await casts();document.querySelector('#cast').value=p.id;document.querySelector('#reference').value='';status.textContent='Karakter kaydedildi'}catch(e){status.textContent=e.message}};
document.querySelector('#plan').onclick=async()=>{let b=document.querySelector('#plan');b.disabled=true;try{let r=await fetch('/director',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({story:document.querySelector('#story').value,model:document.querySelector('#directorModel').value,cast:document.querySelector('#cast').value})}),p=await r.json();if(!r.ok)throw Error(p.error);let el=document.querySelector('#planResult');el.replaceChildren();for(let [i,s] of p.scenes.entries()){let box=document.createElement('section'),h=document.createElement('h3'),t=document.createElement('p'),use=document.createElement('button');h.textContent='Sahne '+(i+1)+' · '+s.seconds+' sn (hedef)';t.textContent=[s.visual,s.camera,s.lighting,...(s.dialogue||[]).map(d=>d.character+': '+d.text)].join(' | ');use.textContent='Sahneyi üretim alanına aktar';use.onclick=()=>{document.querySelector('#prompt').value=s.visual+' Camera: '+s.camera+' Lighting: '+s.lighting;document.querySelector('#dialogue').value=(s.dialogue||[]).map(d=>d.text).join(' ');document.querySelector('#prompt').focus()};box.append(h,t,use);el.append(box)}}catch(e){status.textContent=e.message}finally{b.disabled=false}};
async function projects(){let items=await(await fetch('/projects')).json(),el=document.querySelector('#project'),old=el.value;el.replaceChildren(new Option('Bağımsız video',''));for(let p of items)el.add(new Option(p.title,p.id));el.value=old;await scenes()}
async function scenes(){let id=document.querySelector('#project').value,el=document.querySelector('#scenes');el.replaceChildren();if(!id)return;let p=await(await fetch('/projects/'+id)).json();for(let s of p.scenes){let row=document.createElement('p');row.textContent=s.prompt;for(let id of s.clips){let v=document.createElement('video');v.src='/video/'+id;v.controls=true;v.preload='metadata';row.append(v);let b=document.createElement("button");b.textContent="Buradan devam et";b.onclick=()=>{document.querySelector("#previous").value=id;document.querySelector("#prompt").focus();status.textContent="Önceki videonun son karesinden devam edilecek"};row.append(b)}el.append(row)}}
document.querySelector("#project").onchange=()=>{document.querySelector("#previous").value="";scenes()};
document.querySelector('#newProject').onclick=async()=>{try{let r=await fetch('/projects',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title:document.querySelector('#projectTitle').value})}),p=await r.json();if(!r.ok)throw Error(p.error);await projects();document.querySelector('#project').value=p.id;await scenes()}catch(e){status.textContent=e.message}};
projects().catch(e=>status.textContent=e.message);
async function archive(){let items=await(await fetch('/archive')).json();let el=document.querySelector('#archive');el.replaceChildren();for(let item of items){let p=document.createElement('p'),a=document.createElement('a');a.href='/video/'+item.id;let clip=document.createElement('video');clip.src='/video/'+item.id;clip.controls=true;clip.preload='metadata';p.append(clip);a.textContent='Videoyu indir';a.style.color='#b9aaff';a.download=item.id+'.mp4';p.append(a);el.append(p)}}archive().catch(()=>{});
go.onclick=async()=>{go.disabled=true;video.hidden=true;try{let file=document.querySelector('#reference').files[0];if(file&&file.size>8*1024*1024)throw Error('Görsel en fazla 8 MB olabilir');let reference=file?await new Promise((resolve,reject)=>{let reader=new FileReader();reader.onload=()=>resolve(reader.result.split(',')[1]);reader.onerror=reject;reader.readAsDataURL(file)}):null;let r=await fetch('/jobs',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:document.querySelector('#prompt').value,camera:document.querySelector('#camera').value,lip_sync:document.querySelector("#lipSync").checked,dialogue:document.querySelector("#dialogue").value,cast:document.querySelector("#cast").value,previous:document.querySelector("#previous").value,project:document.querySelector("#project").value,quality:document.querySelector('#quality').value,reference})});let j=await r.json();if(!r.ok)throw Error(j.error);document.querySelector("#previous").value="";while(true){await new Promise(r=>setTimeout(r,2000));let s=await(await fetch('/jobs/'+j.id)).json();status.textContent=s.error||s.status;if(s.status==='Tamamlandı'){video.src='/video/'+j.id;video.hidden=false;archive().catch(()=>{});scenes().catch(()=>{});break}if(s.status==='Hata')break}}catch(e){status.textContent=e.message}finally{go.disabled=false}};
</script></html>"""

def worker(job,prompt,quality,reference=None,project=None,scene=None,previous=None,dialogue="",voice=None,lip_sync=False):
    try:
        engine=VideoEngine()
        w,h,f=(384,256,17) if quality=="preview" else (640,384,49)
        with tempfile.TemporaryDirectory() as tmp:
            name=None
            if previous:
                from nova_scene_continuity import final_frame
                path=Path(tmp)/"last.png"
                final_frame(ROOT/(previous+".mp4"),path)
                name=upload_reference(engine,path)
            elif reference:
                path=Path(tmp)/"reference.png"
                path.write_bytes(reference)
                name=upload_reference(engine,path)
            target=ROOT/(job+".mp4")
            raw=Path(tmp)/"silent.mp4" if dialogue else target
            engine.generate(compatible_graph(engine,graph(prompt,reference=name,width=w,height=h,frames=f)),raw,timeout=7200)
            if dialogue:
                from nova_voice_lock import speak
                sync=None
                if lip_sync:
                    from nova_lipsync_local import configured_sync
                    sync=configured_sync(engine,ROOT/"lipsync.json")
                speak(raw,target,dialogue,voice,ROOT/"voices",tmp,sync=sync)
        if project: PROJECTS.attach_clip(project,scene,job)
        with LOCK: JOBS[job]={"status":"Tamamlandı"}
    except Exception as exc:
        with LOCK: JOBS[job]={"status":"Hata","error":str(exc)}

def local_whisper_model():
    import os
    import importlib.util
    configured=os.environ.get("NOVA_WHISPER_MODEL")
    default=ROOT/"models"/"whisper"
    if not configured and not default.exists():
        return None
    path=Path(configured or default).expanduser().resolve()
    if not path.is_dir() or not (path/"model.bin").is_file():
        raise ValueError("NOVA_WHISPER_MODEL geçerli yerel Whisper klasörü olmalı")
    if importlib.util.find_spec("faster_whisper") is None:
        raise ValueError("Yerel konuşma doğrulaması için faster-whisper gerekli")
    return path

def auto_worker(job,spec,cast,references):
    try:
        from nova_director import direct
        from nova_autonomous_film import produce
        import shutil
        folder=ROOT/"autopilot"/job
        folder.mkdir(parents=True)
        refs={}
        for i,(person,data) in enumerate(zip(cast,references)):
            ref=folder/f"character_{i}.png";ref.write_bytes(data);refs[person["name"]]=ref
        ref=next(iter(refs.values()))
        plan=direct(spec["story"],{person["name"]:{k:person[k] for k in ("appearance","wardrobe","personality","dialect")} for person in cast},spec["model"])
        (folder/"plan.json").write_text(json.dumps(plan,ensure_ascii=False),encoding="utf-8")
        film=produce(plan,folder,spec["review_model"],ref,whisper_model=local_whisper_model(),voices={person["name"]:person["voice_id"] for person in cast},character_references=refs,lipsync_config=ROOT/"lipsync.json" if spec.get("lip_sync") else None,quality_mode=spec.get("quality_mode","balanced"),experimental_lip_repair=spec.get("experimental_lip_repair") is True)
        temp=ROOT/(job+".part");shutil.copyfile(film,temp);temp.replace(ROOT/(job+".mp4"))
        with LOCK:JOBS[job]={"status":"Tamamlandı"}
    except Exception as exc:
        with LOCK:JOBS[job]={"status":"Hata","error":str(exc)}

class DownloadRate:
    def __init__(self):
        self.previous=None
        self.rate=None

    def update(self,event,now):
        result=dict(event)
        key=event["path"]
        count=event["bytes"]
        if event["status"]!="downloading":
            self.previous=None
            self.rate=None
        elif self.previous is None or self.previous[0]!=key or count<self.previous[1]:
            self.previous=(key,count,now)
            self.rate=None
        else:
            _,before,then=self.previous
            if now-then>=1:
                sample=(count-before)/(now-then)
                self.rate=sample if self.rate is None else 0.3*sample+0.7*self.rate
                self.previous=(key,count,now)
        result["bytes_per_second"]=self.rate
        result["eta_seconds"]=(event["overall_total"]-event["overall_bytes"])/self.rate if self.rate and self.rate>0 else None
        return result

def model_install_worker():
    try:
        import os
        from nova_wan_setup import setup
        root=Path(os.environ.get("NOVA_COMFY_ROOT") or str(Path(os.environ.get("NOVA_HOME",str(Path(os.environ.get("LOCALAPPDATA",str(Path.home())))/"NovaStudio")))/"ComfyUI"))
        import time
        rate=DownloadRate()
        def progress(event):
            with LOCK:
                now=time.monotonic()
                MODEL_JOB["progress"]=rate.update(event,now)
                MODEL_JOB["last_progress_at"]=now
        setup(root,resumable=True,progress=progress)
        with LOCK: MODEL_JOB["status"]="Tamamlandı"
    except Exception as exc:
        with LOCK: MODEL_JOB.update(status="Hata",error=str(exc))

class Handler(BaseHTTPRequestHandler):
    def send(self,data,status=200,kind="application/json"):
        if not isinstance(data,bytes): data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status);self.send_header("Content-Type",kind);self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data)
    def do_GET(self):
        if self.path=="/": return self.send(PAGE.encode(),kind="text/html; charset=utf-8")
        if self.path=="/models/install":
            import time
            with LOCK: result=dict(MODEL_JOB)
            last=result.pop("last_progress_at",None)
            if result["status"]=="İndiriliyor" and last is not None and time.monotonic()-last>10:
                p=dict(result.get("progress",{}))
                p.update(bytes_per_second=None,eta_seconds=None)
                if p.get("status")=="downloading":p["status"]="Bağlantı / veri bekleniyor"
                result["progress"]=p
            return self.send(result)
        if self.path=="/models":
            try:
                import os
                from nova_model_center import inventory
                root=Path(os.environ.get("NOVA_COMFY_ROOT") or str(Path(os.environ.get("NOVA_HOME",str(Path(os.environ.get("LOCALAPPDATA",str(Path.home())))/"NovaStudio")))/"ComfyUI"))
                from nova_preflight import inspect
                data=inventory(root)
                data["hardware"]=inspect(root)
                try:
                    data["whisper_ready"]=local_whisper_model() is not None
                except ValueError as exc:
                    data["whisper_ready"]=False
                    data["whisper_error"]=str(exc)
                return self.send(data)
            except (OSError,ValueError,KeyError) as exc:return self.send({"error":str(exc)},400)
        if self.path=="/cast": return self.send(CAST.list())
        if self.path=="/projects": return self.send(PROJECTS.list())
        if self.path.startswith("/projects/"):
            try: return self.send(PROJECTS.load(self.path.split("/")[-1]))
            except (ValueError,OSError): return self.send({"error":"Proje bulunamadı"},404)
        if self.path=="/archive":
            return self.send([{"id":p.stem,"name":p.name} for p in sorted(ROOT.glob("*.mp4"),key=lambda p:p.stat().st_mtime,reverse=True) if len(p.stem)==32 and all(ch in "0123456789abcdef" for ch in p.stem)])
        parts=self.path.split("/")
        if len(parts)==3 and parts[1]=="video" and len(parts[2])==32 and all(ch in "0123456789abcdef" for ch in parts[2]):
            path=ROOT/(parts[2]+".mp4")
            if path.is_file():
                with LOCK: active=JOBS.get(parts[2],{}).get("status")=="Üretiliyor"
                if not active:
                    self.send_response(200)
                    self.send_header("Content-Type","video/mp4")
                    self.send_header("Content-Length",str(path.stat().st_size))
                    self.end_headers()
                    with path.open("rb") as source:
                        import shutil
                        shutil.copyfileobj(source,self.wfile)
                    return
        if len(parts)==3 and parts[2] in JOBS:
            job=parts[2]
            if parts[1]=="jobs":
                with LOCK: result=dict(JOBS[job])
                progress=ROOT/"autopilot"/job/"progress.json"
                if progress.is_file():
                    try:result["progress"]=json.loads(progress.read_text(encoding="utf-8"))
                    except (OSError,ValueError):pass
                return self.send(result)
            if parts[1]=="video" and JOBS[job]["status"]=="Tamamlandı":
                return self.send((ROOT/(job+".mp4")).read_bytes(),kind="video/mp4")
        self.send({"error":"Bulunamadı"},404)
    def do_POST(self):
        if self.path=="/models/install":
            if self.headers.get("Origin")!="http://127.0.0.1:8765":return self.send({"error":"İstek reddedildi"},403)
            try:
                size=int(self.headers.get("Content-Length",0))
                if not 0<size<=1024 or json.loads(self.rfile.read(size))!={"confirm":True}:raise ValueError("Kurulum onayı gerekli")
            except (ValueError,TypeError):return self.send({"error":"Kurulum onayı gerekli"},400)
            with LOCK:
                if MODEL_JOB["status"]=="İndiriliyor" or any(j["status"]=="Üretiliyor" for j in JOBS.values()):return self.send({"error":"Başka işlem devam ediyor"},409)
                MODEL_JOB.clear();MODEL_JOB["status"]="İndiriliyor"
            try: threading.Thread(target=model_install_worker,daemon=True).start()
            except Exception as exc:
                with LOCK: MODEL_JOB.update(status="Hata",error=str(exc))
                return self.send({"error":"Kurulum başlatılamadı"},500)
            return self.send({"status":"İndiriliyor"},202)
        if self.path=="/autopilot" and self.headers.get("Origin")=="http://127.0.0.1:8765":
            try:
                size=int(self.headers.get("Content-Length",0))
                if not 0<size<=100000:raise ValueError("Geçersiz istek")
                spec=json.loads(self.rfile.read(size))
                local_whisper_model()
                if spec.get("quality_mode","balanced") not in ("fast","balanced","cinema"):raise ValueError("Geçersiz film kalitesi")
                for key in ("story","model","review_model"):
                    if not isinstance(spec[key],str) or not spec[key].strip():raise ValueError("Hikaye ve modeller gerekli")
                ids=spec.get("cast_ids") or [spec.get("cast")]
                if not isinstance(ids,list) or not 1<=len(ids)<=6 or any(not isinstance(key,str) for key in ids) or len(set(ids))!=len(ids):raise ValueError("1–6 farklı karakter seçin")
                loaded=[CAST.load(key) for key in ids]
                cast=[item[0] for item in loaded];reference=[item[1] for item in loaded]
                if len({p["name"] for p in cast})!=len(cast):raise ValueError("Karakter adları benzersiz olmalı")
                if type(spec.get("experimental_lip_repair",False)) is not bool:raise ValueError("Geçersiz onarım ayarı")
                if spec.get("experimental_lip_repair"):
                    import os,importlib.util
                    if not spec.get("lip_sync"):raise ValueError("Onarım için dudak senkronizasyonunu açın")
                    landmark=os.environ.get("NOVA_FACE_LANDMARK_MODEL")
                    if not landmark or not Path(landmark).is_file():raise ValueError("Yerel yüz modeli gerekli: NOVA_FACE_LANDMARK_MODEL")
                    if any(importlib.util.find_spec(m) is None for m in ("mediapipe","cv2")):raise ValueError("MediaPipe ve OpenCV gerekli")
                if spec.get("lip_sync") and not (ROOT/"lipsync.json").is_file():raise ValueError("Lip sync yapılandırması gerekli")
            except (ValueError,KeyError,TypeError,OSError) as exc:return self.send({"error":str(exc)},400)
            with LOCK:
                if MODEL_JOB["status"]=="İndiriliyor" or any(j["status"]=="Üretiliyor" for j in JOBS.values()):return self.send({"error":"Üretim zaten devam ediyor"},409)
                job=uuid.uuid4().hex;JOBS[job]={"status":"Üretiliyor"}
            threading.Thread(target=auto_worker,args=(job,spec,cast,reference),daemon=True).start()
            return self.send({"id":job},202)
        if self.path=="/director" and self.headers.get("Origin")=="http://127.0.0.1:8765":
            try:
                size=int(self.headers.get("Content-Length",0))
                if not 0<size<=100000: raise ValueError("Geçersiz istek")
                spec=json.loads(self.rfile.read(size))
                from nova_director import direct
                cast=CAST.load(spec["cast"])[0]
                model=spec["model"].strip()
                if not model or len(model)>200: raise ValueError("Yerel Ollama modeli seçin")
                return self.send(direct(spec["story"],{cast["name"]:{k:cast[k] for k in ("appearance","wardrobe","personality","dialect")}},model))
            except (ValueError,KeyError,TypeError,AttributeError,OSError) as exc: return self.send({"error":str(exc)},400)
        if self.path=="/cast" and self.headers.get("Origin")=="http://127.0.0.1:8765":
            try:
                size=int(self.headers.get("Content-Length",0))
                if not 0<size<=12*1024*1024: raise ValueError("Geçersiz istek")
                spec=json.loads(self.rfile.read(size))
                return self.send(CAST.save(uuid.uuid4().hex,spec["profile"],base64.b64decode(spec["reference"],validate=True)),201)
            except (ValueError,KeyError,TypeError,AttributeError) as exc: return self.send({"error":str(exc)},400)
        if self.path=="/projects" and self.headers.get("Origin")=="http://127.0.0.1:8765":
            try:
                size=int(self.headers.get("Content-Length",0))
                if not 0<size<=4096: raise ValueError("Geçersiz istek")
                return self.send(PROJECTS.create(json.loads(self.rfile.read(size))["title"]),201)
            except (ValueError,KeyError,TypeError) as exc: return self.send({"error":str(exc)},400)
        if self.path!="/jobs" or self.headers.get("Origin")!="http://127.0.0.1:8765": return self.send({"error":"İstek reddedildi"},403)
        try:
            size=int(self.headers.get("Content-Length",0))
            if not 0<size<=12*1024*1024: raise ValueError("Geçersiz istek")
            spec=json.loads(self.rfile.read(size))
            prompt=spec["prompt"].strip();quality=spec["quality"]
            reference=base64.b64decode(spec["reference"],validate=True) if spec.get("reference") else None
            if reference and (len(reference)>8*1024*1024 or not reference.startswith(b"\x89PNG\r\n\x1a\n")): raise ValueError("Geçersiz PNG")
            if not prompt or len(prompt)>4000 or quality not in ("preview","standard"): raise ValueError("Geçersiz ayarlar")
        except (ValueError,KeyError,TypeError,AttributeError) as exc: return self.send({"error":str(exc)},400)
        try:
            dialogue=spec.get("dialogue","")
            if not isinstance(dialogue,str) or len(dialogue)>5000: raise ValueError("Geçersiz diyalog")
            dialogue=dialogue.strip();voice=None
            lip_sync=spec.get("lip_sync",False)
            if type(lip_sync) is not bool: raise ValueError("Geçersiz senkron ayarı")
            if lip_sync and (not dialogue or not (ROOT/"lipsync.json").is_file()): raise ValueError("Dudak senkronu için diyalog ve yerel model yapılandırması gerekli")
            cast=spec.get("cast") or None
            if dialogue:
                if not cast: raise ValueError("Diyalog için karakter seçin")
                from nova_voice_lock import profile
                voice=CAST.load(cast)[0]["voice_id"]
                profile(ROOT/"voices",voice)
            if cast:
                if reference: raise ValueError("Karakter veya ayrı PNG seçin")
                prompt,cast_reference=CAST.scene(cast,prompt)
                if not spec.get("previous"): reference=cast_reference
        except (ValueError,OSError,TypeError) as exc: return self.send({"error":str(exc)},400)
        try: prompt=apply_camera(prompt,spec.get("camera","static"))
        except ValueError as exc: return self.send({"error":str(exc)},400)
        with LOCK:
            if MODEL_JOB["status"]=="İndiriliyor" or any(j["status"]=="Üretiliyor" for j in JOBS.values()): return self.send({"error":"Üretim zaten devam ediyor"},409)
            project=spec.get("project") or None;scene=None
            previous=spec.get("previous") or None
            if previous:
                import re
                if not project or reference or not isinstance(previous,str) or not re.fullmatch("[0-9a-f]{32}",previous): return self.send({"error":"Geçersiz devam kaynağı"},400)
                try:
                    if not any(previous in s["clips"] for s in PROJECTS.load(project)["scenes"]) or not (ROOT/(previous+".mp4")).is_file(): raise ValueError("Kaynak video bulunamadı")
                except (ValueError,OSError,TypeError) as exc: return self.send({"error":str(exc)},400)
            if project:
                try: scene=PROJECTS.add_scene(project,spec["prompt"],spec.get("camera","static"),previous=previous,character=cast)["id"]
                except (ValueError,OSError,TypeError) as exc: return self.send({"error":str(exc)},400)
            job=uuid.uuid4().hex;JOBS[job]={"status":"Üretiliyor"}
        threading.Thread(target=worker,args=(job,prompt,quality,reference,project,scene,previous,dialogue,voice,lip_sync),daemon=True).start()
        self.send({"id":job},202)

if __name__=="__main__":
    ROOT.mkdir(parents=True,exist_ok=True)
    print("Nova Studio: http://127.0.0.1:8765",flush=True)
    ThreadingHTTPServer(("127.0.0.1",8765),Handler).serve_forever()
