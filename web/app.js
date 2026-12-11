"use strict";
const el=id=>document.getElementById(id);
let latestJob=null,pipelineResult=null;
let project=null,series={},generated=null,busy=false;
const show=(id,data)=>{el(id).textContent=JSON.stringify(data,null,2)};
async function api(path,method="GET",body){
 const res=await fetch(path,{method,headers:{"Content-Type":"application/json"},...(body===undefined?{}:{body:JSON.stringify(body)})});
 const data=await res.json();if(!res.ok)throw Error(typeof data.detail==="string"?data.detail:JSON.stringify(data.detail));return data;
}
function action(id,fn){el(id).addEventListener("click",async()=>{if(busy)return;busy=true;const buttons=[...document.querySelectorAll("button")];buttons.forEach(b=>b.disabled=true);el("status").textContent="Working…";try{await fn();el("status").textContent="Completed";}catch(e){el("status").textContent="Error: "+e.message;}finally{busy=false;buttons.forEach(b=>b.disabled=false);el("apply").disabled=!generated;}});}
function requireProject(){if(!project)throw Error("Save a project first");return "/projects/"+project.id;}
let storyboard=[];
function clearResults(){el("shortPreview").removeAttribute("src");el("shortPreview").load();el("shortDownload").hidden=true;el("shortCaptions").hidden=true;el("highlightList").replaceChildren();el("shortState").textContent="";el("regenerateScene").value=0;el("thumbPreview").hidden=true;el("thumbDownload").hidden=true;el("thumbState").textContent="";el("analysisResults").replaceChildren();el("analysisState").textContent="";storyboard=[];creativeJob=null;el("sceneEditor").replaceChildren();el("creativeState").textContent="";videoJob=null;clearVideo();latestJob=null;pipelineResult=null;for(const id of ['jobState','evidenceList','seriesList','originalDraft','correctedDraft','pipelineAudit'])el(id).textContent='';series={};generated=null;for(const id of ["statistics","result","history"])el(id).textContent="";el("sources").value="[]";el("bindings").value="[]";}
function load(p){project=p;el("transition").value=p.transition||"cut";el("musicEnabled").checked=!!p.music;el("musicLevel").value=p.music_level??0.15;el("voiceMode").value=p.voice_mode||"standard";el("voiceSpeed").value=p.narration_speed||150;el("videoFormat").value=p.format||"landscape";el("topic").value=p.topic;el("duration").value=p.duration_seconds;el("script").value=p.script;el("aesthetic").value=p.aesthetic||"documentary";el("creativeBrief").value=p.creative_brief||"";storyboard=p.storyboard||[];renderScenes(storyboard);}
async function saveProject(){const body={topic:el("topic").value.trim(),duration_seconds:Number(el("duration").value),script:el("script").value,aesthetic:el("aesthetic").value.trim()||"documentary",creative_brief:el("creativeBrief").value,storyboard:storyboard,transition:el("transition").value,music:el("musicEnabled").checked,music_level:Number(el("musicLevel").value),voice_mode:el("voiceMode").value,narration_speed:Number(el("voiceSpeed").value),format:el("videoFormat").value};if(body.storyboard.length&&body.storyboard.map(s=>s.narration).join("\n\n")!==body.script)body.storyboard=[];if(!body.topic)throw Error("Enter a video topic first");load(await api(project?requireProject()+"?revision="+project.revision:"/projects",project?"PUT":"POST",body));generated=null;pipelineResult=null;await refresh();}
async function ensureSaved(){if(!project||el("transition").value!==project.transition||el("musicEnabled").checked!==project.music||Number(el("musicLevel").value)!==project.music_level||el("voiceMode").value!==project.voice_mode||Number(el("voiceSpeed").value)!==project.narration_speed||el("videoFormat").value!==project.format||el("topic").value!==project.topic||Number(el("duration").value)!==project.duration_seconds||el("script").value!==project.script||el("aesthetic").value!==project.aesthetic||el("creativeBrief").value!==project.creative_brief)await saveProject();}
async function refresh(){const rows=await api("/projects");el("projects").replaceChildren(new Option("New project",""));for(const p of rows)el("projects").add(new Option(p.topic,p.id));if(project)el("projects").value=project.id;}
action("open",async()=>{const id=el("projects").value;if(!id)throw Error("Select a saved project");const p=await api("/projects/"+id);clearResults();load(p);});
action("new",async()=>{project=null;clearResults();el("transition").value="cut";el("videoFormat").value="landscape";el("musicEnabled").checked=false;el("musicLevel").value=0.15;el("voiceMode").value="standard";el("voiceSpeed").value=150;el("topic").value="";el("duration").value=600;el("script").value="";el("aesthetic").value="documentary";el("creativeBrief").value="";el("projects").value="";});
action("save",saveProject);
action("research",async()=>{const data=await api(requireProject()+"/research","POST",{model:el("model").value});show("result",data);const sources=new Map();for(const t of data.report.tool_results||[])if(t.status==="ok"&&t.tool==="research")for(const s of t.result.sources||[])if(s.id)sources.set(s.id,s);if(sources.size)el("sources").value=JSON.stringify([...sources.values()],null,2);});
action("stats",async()=>{const data=await api("/statistics","POST",{provider:el("provider").value,country:el("country").value,indicator:el("indicator").value,start:Number(el("start").value),end:Number(el("end").value)});series[data.sha256]=data;show("statistics",series);});
action("draft",async()=>{generated=null;const data=await api(requireProject()+"/draft","POST",{sources:JSON.parse(el("sources").value),model:el("model").value});show("result",data);const scenes=data.report.draft?.scenes;if(Array.isArray(scenes))generated=scenes.map(s=>s.narration).join("\n\n");});
action("apply",async()=>{if(generated&&(!el("script").value||confirm("Replace current editor text with generated narration?")))el("script").value=generated;});
action("audit",async()=>{if(project&&el("script").value!==project.script)throw Error("Save script edits before auditing");show("result",await api(requireProject()+"/audit","POST",{bindings:JSON.parse(el("bindings").value),series}));});
action("reports",async()=>show("history",await api(requireProject()+"/reports")));
refresh().catch(e=>{el("status").textContent="Error: "+e.message;});

function savedConfig(){requireProject();if(el("topic").value!==project.topic||Number(el("duration").value)!==project.duration_seconds||el("script").value!==project.script)throw Error("Save edits before starting");}
function renderJob(job){
 latestJob=job;pipelineResult=null;
 el("jobState").textContent=job.status+(job.result?.stage?" — "+job.result.stage:"")+(job.stale?" — outdated project revision":"")+(job.error?" — "+job.error:"");
 for(const id of ["evidenceList","seriesList","originalDraft","correctedDraft","pipelineAudit"])el(id).textContent="";
 if(job.status!=="completed"||!job.result)return;
 const result=job.result;
 if(!job.stale)pipelineResult=result;
 if(result.recovery){const errors=Object.entries(result.recovery.provider_errors||{}).map(([k,v])=>k+": "+v);el("jobState").textContent+=" — Direct research recovery"+(errors.length?" ("+errors.join(", ")+")":"");}
 el("jobState").textContent+=" — "+result.status+(result.status==="needs_evidence"?" — No usable source excerpts were retrieved. Try a narrower topic, retry research, or enter your own reviewed script.":"");
 for(const s of result.sources||[]){
  const details=document.createElement("details"),summary=document.createElement("summary"),p=document.createElement("p");
  summary.textContent=s.title||s.id;p.textContent=(s.url||"")+"\n"+(s.excerpt||"No excerpt");
  details.append(summary,p);el("evidenceList").append(details);
 }
 for(const [id,s] of Object.entries(result.series||{})){
  const heading=document.createElement("h4");heading.textContent=s.provider+" — "+s.indicator+" — "+s.country;
  const table=document.createElement("table");
  for(const values of [["Year","Value","Unit"],...s.observations.map(r=>[r.year,r.value??"Missing",r.unit||"Unknown"])]){
   const tr=document.createElement("tr");for(const v of values){const td=document.createElement("td");td.textContent=v;tr.append(td);}table.append(tr);
  }
  el("seriesList").append(heading,table);
 }
 if(result.fictional)el("jobState").textContent+=" — Fictional draft; review before use";
 el("originalDraft").textContent=result.script||"No draft available";
 el("correctedDraft").textContent=result.correction?.candidate?.script||"No improved candidate";
 show("pipelineAudit",{original:result.audit,correction:result.correction?.candidate?.audit});
 if(!job.stale){series=result.series||{};el("sources").value=JSON.stringify(result.sources||[],null,2);}
}
async function poll(id){
 for(let i=0;i<300;i++){
  const job=await api("/jobs/"+id);renderJob(job);
  if(job.status==="failed")throw Error("AI job failed: "+(job.error||"Unknown error")+". Retry failed job or use your own script.");if(job.status==="completed"){if(job.result?.status==="needs_evidence")throw Error("Research returned no usable evidence; no script generated.");return;}
  await new Promise(resolve=>setTimeout(resolve,2000));
 }
 el("jobState").textContent="Still processing. Refresh latest job to resume.";
}
action("pipeline",async()=>{await ensureSaved();const job=await api(requireProject()+"/jobs/pipeline","POST",{model:el("model").value,content_mode:el("contentMode").value});await poll(job.id);});
action("resume",async()=>{const jobs=await api(requireProject()+"/jobs");const job=jobs.find(j=>j.kind==="pipeline");if(!job)throw Error("No pipeline job found");await poll(job.id);});
action("retryJob",async()=>{if(!latestJob||latestJob.status!=="failed"||latestJob.stale)throw Error("Select a current failed job");await api("/jobs/"+latestJob.id+"/retry","POST");await poll(latestJob.id);});
function useDraft(text){if(!pipelineResult||!latestJob||latestJob.revision!==project?.revision||!text)throw Error("No current draft available");if(el("script").value&&!confirm("Replace editor text?"))return;el("script").value=text;}
action("useOriginal",async()=>useDraft(pipelineResult?.script));
action("useCorrection",async()=>useDraft(pipelineResult?.correction?.candidate?.script));

let videoJob=null;
function clearVideo(){el("previewVideo").removeAttribute("src");el("previewVideo").load();for(const id of ["downloadVideo","downloadCaptions","downloadEvidence"])el(id).hidden=true;el("videoState").textContent="";el("measuredTimeline").replaceChildren();}
async function pollVideo(id){
 clearVideo();
 for(let i=0;i<300;i++){
  const j=await api("/jobs/"+id);videoJob=j;
  el("videoState").textContent=j.status+" "+(j.result?.stage||j.error||"")+(j.stale?" (older revision)":"");
  if(j.status==="completed"){
   const url="/jobs/"+id+"/media/";
   el("previewVideo").src=url+"video.mp4";
   for(const [key,name] of [["downloadVideo","video.mp4"],["downloadCaptions","captions.srt"],["downloadEvidence","visual-evidence.json"]]){el(key).href=url+name;el(key).hidden=false;}
   el("videoState").textContent+=" — reused "+(j.result.reused_visual_count??0)+" / "+j.result.scene_count+" visuals; reused "+(j.result.reused_audio_count??0)+" narration clips"+(j.result.production_wall_seconds?" — "+j.result.production_wall_seconds.toFixed(1)+"s production time":"");
   try{const report=await api(url+"audio.json");renderTimeline(report);}catch(e){el("videoState").textContent+=" — timeline unavailable";}
   return;
  }
  if(j.status==="failed")throw Error("Video generation failed: "+(j.error||"Unknown error"));
  await new Promise(r=>setTimeout(r,2000));
 }
 el("videoState").textContent="Still running; refresh video job later.";
}
action("produceVideo",async()=>{await ensureSaved();if(!project.script.trim())throw Error("Save reviewed narration");if(!confirm("Generate a preview from this reviewed script?"))return;const j=await api(requireProject()+"/jobs/video?revision="+project.revision,"POST");await pollVideo(j.id);});
action("resumeVideo",async()=>{const jobs=await api(requireProject()+"/jobs");const j=jobs.find(x=>x.kind==="video");if(!j)throw Error("No video job");await pollVideo(j.id);});
action("retryVideo",async()=>{if(!videoJob||videoJob.status!=="failed"||videoJob.stale)throw Error("No current failed video job");await api("/jobs/"+videoJob.id+"/retry","POST");await pollVideo(videoJob.id);});

let creativeJob=null;
function readScenes(){return [...el("sceneEditor").querySelectorAll("fieldset")].map(f=>Object.fromEntries([...f.querySelectorAll("textarea")].map(t=>[t.name,t.value.trim()])));}
function renderScenes(rows){el("sceneEditor").replaceChildren();rows.forEach((s,i)=>{const f=document.createElement("fieldset"),l=document.createElement("legend");l.textContent="Scene "+(i+1);f.append(l);for(const [label,delta] of [["Move earlier",-1],["Move later",1]]){const button=document.createElement("button");button.type="button";button.textContent=label;button.disabled=i+delta<0||i+delta>=rows.length;button.addEventListener("click",()=>{if(busy||i+delta<0||i+delta>=rows.length)return;const edited=readScenes();[edited[i],edited[i+delta]]=[edited[i+delta],edited[i]];renderScenes(edited);});f.append(button);}for(const key of ["purpose","visual_prompt","camera","narration"]){const label=document.createElement("label"),t=document.createElement("textarea");label.textContent=key.replace("_"," ");t.name=key;t.value=s[key]||"";t.rows=key==="narration"?4:2;label.append(t);f.append(label);}el("sceneEditor").append(f);});}
async function pollCreative(id){
 for(let i=0;i<300;i++){
  const j=await api("/jobs/"+id);creativeJob=j;
  el("creativeState").textContent=j.status+" "+(j.result?.stage||j.error||"")+(j.stale?" — older revision":"");
  if(j.status==="failed")throw Error("Creative planning failed: "+j.error);
  if(j.status==="completed"){
   const p=j.result;
   el("creativeState").textContent+=" — "+p.title+" | "+p.hook;renderScenes(p.scenes);
   return;
  }
  await new Promise(r=>setTimeout(r,2000));
 }
 el("creativeState").textContent="Still processing; refresh later.";
}
action("direct",async()=>{await ensureSaved();const j=await api(requireProject()+"/jobs/creative","POST",{model:el("model").value});await pollCreative(j.id);});
action("resumeCreative",async()=>{const jobs=await api(requireProject()+"/jobs");const j=jobs.find(x=>x.kind==="creative");if(!j)throw Error("No creative plan");await pollCreative(j.id);});
action("useCreative",async()=>{if(creativeJob&&(creativeJob.project_id!==project?.id||creativeJob.revision!==project?.revision))throw Error("Generate a current plan first");const rows=[...el("sceneEditor").querySelectorAll("fieldset")].map(f=>Object.fromEntries([...f.querySelectorAll("textarea")].map(t=>[t.name,t.value.trim()])));if(!rows.length||rows.some(s=>!s.narration||s.narration.split(/\s+/).length>120||/\n\s*\n/.test(s.narration)))throw Error("Each scene needs 1–120 words and no blank paragraphs");if(confirm("Apply storyboard and replace script? Review factual claims.")){storyboard=rows;el("script").value=rows.map(s=>s.narration).join("\n\n");await saveProject();creativeJob=null;}});

async function pollShort(id){
 el("shortDownload").hidden=true;el("shortCaptions").hidden=true;el("shortPreview").removeAttribute("src");el("shortPreview").load();
 for(let i=0;i<300;i++){
  const j=await api("/jobs/"+id);
  el("shortState").textContent=j.status+" "+(j.result?.stage||j.error||"");
  if(j.status==="failed")throw Error("Short export failed: "+j.error);
  if(j.status==="completed"){const url="/jobs/"+id+"/media/video.mp4";el("shortPreview").src=url;el("shortDownload").href=url;el("shortDownload").hidden=false;el("shortCaptions").href="/jobs/"+id+"/media/captions.srt";el("shortCaptions").hidden=false;return;}
  await new Promise(r=>setTimeout(r,2000));
 }
 el("shortState").textContent="Still processing; refresh later.";
}
action("makeShort",async()=>{if(!videoJob||videoJob.project_id!==project?.id||videoJob.status!=="completed")throw Error("Open a completed video preview first");const j=await api(requireProject()+"/jobs/short","POST",{source_job:videoJob.id,start:Number(el("shortStart").value),end:Number(el("shortEnd").value),framing:el("shortFraming").value});await pollShort(j.id);});
action("resumeShort",async()=>{const jobs=await api(requireProject()+"/jobs");const j=jobs.find(x=>x.kind==="short");if(!j)throw Error("No Short found");await pollShort(j.id);});

action("findHighlights",async()=>{
 if(!videoJob||videoJob.project_id!==project?.id||videoJob.status!=="completed")throw Error("Open a completed video first");
 const source=videoJob.id,j=await api(requireProject()+"/jobs/highlights?source_job="+source,"POST",{model:el("model").value});
 for(let i=0;i<300;i++){
  const state=await api("/jobs/"+j.id);el("shortState").textContent=state.status+" "+(state.result?.stage||state.error||"");
  if(state.status==="failed")throw Error("Highlight selection failed: "+state.error);
  if(state.status==="completed"){
   el("highlightList").replaceChildren();
   for(const clip of state.result.clips){const button=document.createElement("button");button.textContent=clip.hook+" ("+clip.start.toFixed(1)+"–"+clip.end.toFixed(1)+"s) — "+clip.reason;button.addEventListener("click",()=>{if(videoJob?.id!==source)return;el("shortStart").value=clip.start;el("shortEnd").value=clip.end;});el("highlightList").append(button);}
   return;
  }
  await new Promise(r=>setTimeout(r,2000));
 }
 throw Error("Highlight job still processing");
});

function renderTimeline(report){
 const root=el("measuredTimeline");root.replaceChildren();
 const total=report.duration_seconds;
 for(const scene of report.scenes){
  const button=document.createElement("button");button.type="button";button.textContent="Scene "+scene.scene+" · "+scene.start_seconds.toFixed(1)+"–"+scene.end_seconds.toFixed(1)+"s";button.title=scene.narration;button.style.flexGrow=String(scene.duration_seconds/total);button.addEventListener("click",()=>{el("previewVideo").currentTime=scene.start_seconds;el("regenerateScene").value=scene.scene;});root.append(button);
 }
}

async function pollAnalysis(id){
 for(let i=0;i<300;i++){
  const j=await api("/jobs/"+id);el("analysisState").textContent=j.status+" "+(j.error||j.result?.stage||"")+(j.stale?" — older revision":"");
  if(j.status==="failed")throw Error("Editorial analysis failed: "+j.error);
  if(j.status==="completed"){
   const root=el("analysisResults");root.replaceChildren();if(!j.stale){el("thumbPrompt").value=j.result.thumbnail;el("thumbText").value=j.result.titles[0];}
   for(const key of ["titles","thumbnail","audience","hook","pacing","risks"]){
    const h=document.createElement("h3");h.textContent=key;root.append(h);
    for(const value of [].concat(j.result[key])){const p=document.createElement("p");p.textContent=value;root.append(p);}
   }
   return;
  }
  await new Promise(r=>setTimeout(r,2000));
 }
 throw Error("Analysis still processing");
}
action("analyzeVideo",async()=>{await ensureSaved();const j=await api(requireProject()+"/jobs/intelligence","POST",{model:el("model").value});await pollAnalysis(j.id);});
action("resumeAnalysis",async()=>{const jobs=await api(requireProject()+"/jobs");const j=jobs.find(x=>x.kind==="intelligence");if(!j)throw Error("No analysis found");await pollAnalysis(j.id);});

action("checkRuntime",async()=>{const h=await api("/health");const m=await api("/media-readiness");el("runtimeState").textContent=[...Object.entries(h.tools).map(([k,v])=>k+": "+(v?"available":"missing")),"Ollama: "+(h.ollama_reachable?"reachable":"unreachable"),"Models: "+h.models.join(", "),"Research: "+(h.research_configured?"configured":"missing user agent"),"Voice: "+m.voice.status.replaceAll("_"," "),"Visual: "+m.visual.status.replaceAll("_"," "),"Music: "+(h.music_configured?"configuration present":"optional configuration missing"),"Actual AI generation: not verified by readiness check"].join("\n");});

async function pollThumbnail(id){
 for(let i=0;i<300;i++){
  const j=await api("/jobs/"+id);el("thumbState").textContent=j.status+" "+(j.error||j.result?.stage||"");
  if(j.status==="failed")throw Error(j.error);
  if(j.status==="completed"){const url="/jobs/"+id+"/media/thumbnail.jpg";el("thumbPreview").src=url;el("thumbPreview").hidden=false;el("thumbDownload").href=url;el("thumbDownload").hidden=false;return;}
  await new Promise(r=>setTimeout(r,2000));
 }
 throw Error("Thumbnail still processing");
}
action("makeThumbnail",async()=>{await ensureSaved();const j=await api(requireProject()+"/jobs/thumbnail","POST",{text:el("thumbText").value,prompt:el("thumbPrompt").value,layout:el("thumbLayout").value,ai:el("thumbAI").checked});await pollThumbnail(j.id);});
action("resumeThumbnail",async()=>{const jobs=await api(requireProject()+"/jobs");const j=jobs.find(x=>x.kind==="thumbnail");if(!j)throw Error("No thumbnail found");await pollThumbnail(j.id);});

action("regenerateVideo",async()=>{
 if(!videoJob||videoJob.project_id!==project?.id||videoJob.status!=="completed")throw Error("Open a completed video first");
 const source=videoJob.id,n=Number(el("regenerateScene").value);
 if(!Number.isInteger(n)||n<0||n>videoJob.result.scene_count)throw Error("Choose a valid scene number");
 await ensureSaved();
 if(!confirm("Rebuild video using eligible previous visual assets? Eligible standard narration may also be reused; final assembly will run again."))return;
 const j=await api(requireProject()+"/jobs/video?revision="+project.revision+"&source_job="+encodeURIComponent(source)+"&regenerate_scene="+n,"POST");
 await pollVideo(j.id);
});

action("loadChannel",async()=>{
 const root=el("channelResults");root.replaceChildren();el("channelState").textContent="Loading authorized channel data";
 try{
 const start=el("channelStart").value,end=el("channelEnd").value;
 if(!start||!end||start>end)throw Error("Choose a valid date range");
 const data=await api("/channel-analytics?"+new URLSearchParams({start,end}));
 if(!data.measured_analytics)throw Error("Unexpected analytics response");
 const rows=data.rows;el("channelState").textContent=rows.length?"Measured YouTube Analytics data":"No reported data for this period";
 if(!rows.length)return;
 const keys=["day","views","estimatedMinutesWatched","averageViewDuration","subscribersGained","subscribersLost"];
 const table=document.createElement("table");
 for(const values of [keys,...rows.map(r=>keys.map(k=>r[k]))]){
 const tr=document.createElement("tr");for(const value of values){const cell=document.createElement("td");cell.textContent=String(value??"Unavailable");tr.append(cell);}table.append(tr);
 }root.append(table);
 }catch(e){el("channelState").textContent=e.message;throw e;}
});

action("connectChannel",async()=>{const data=await api("/channel-auth/start","POST",{});const url=new URL(data.url);if(url.origin!=="https://accounts.google.com")throw Error("Unexpected authorization destination");location.assign(url.href);});
action("disconnectChannel",async()=>{await api("/channel-auth/disconnect","POST",{});el("channelResults").replaceChildren();el("channelState").textContent="Interactive authorization disconnected; configured environment credentials may remain active.";});
