"use strict";
const el=id=>document.getElementById(id);
let project=null,series={},generated=null,busy=false;
const show=(id,data)=>{el(id).textContent=JSON.stringify(data,null,2)};
async function api(path,method="GET",body){
 const res=await fetch(path,{method,headers:{"Content-Type":"application/json"},...(body===undefined?{}:{body:JSON.stringify(body)})});
 const data=await res.json();if(!res.ok)throw Error(typeof data.detail==="string"?data.detail:JSON.stringify(data.detail));return data;
}
function action(id,fn){el(id).addEventListener("click",async()=>{if(busy)return;busy=true;const buttons=[...document.querySelectorAll("button")];buttons.forEach(b=>b.disabled=true);el("status").textContent="Working…";try{await fn();el("status").textContent="Completed";}catch(e){el("status").textContent="Error: "+e.message;}finally{busy=false;buttons.forEach(b=>b.disabled=false);el("apply").disabled=!generated;}});}
function requireProject(){if(!project)throw Error("Save a project first");return "/projects/"+project.id;}
function clearResults(){series={};generated=null;for(const id of ["statistics","result","history"])el(id).textContent="";el("sources").value="[]";el("bindings").value="[]";}
function load(p){project=p;el("topic").value=p.topic;el("duration").value=p.duration_seconds;el("script").value=p.script;}
async function refresh(){const rows=await api("/projects");el("projects").replaceChildren(new Option("New project",""));for(const p of rows)el("projects").add(new Option(p.topic,p.id));if(project)el("projects").value=project.id;}
action("open",async()=>{const id=el("projects").value;if(!id)throw Error("Select a saved project");const p=await api("/projects/"+id);clearResults();load(p);});
action("new",async()=>{project=null;clearResults();el("topic").value="";el("duration").value=600;el("script").value="";el("projects").value="";});
action("save",async()=>{const body={topic:el("topic").value,duration_seconds:Number(el("duration").value),script:el("script").value};load(await api(project?requireProject()+"?revision="+project.revision:"/projects",project?"PUT":"POST",body));generated=null;await refresh();});
action("research",async()=>{const data=await api(requireProject()+"/research","POST",{model:el("model").value});show("result",data);const sources=new Map();for(const t of data.report.tool_results||[])if(t.status==="ok"&&t.tool==="research")for(const s of t.result.sources||[])if(s.id)sources.set(s.id,s);if(sources.size)el("sources").value=JSON.stringify([...sources.values()],null,2);});
action("stats",async()=>{const data=await api("/statistics","POST",{provider:el("provider").value,country:el("country").value,indicator:el("indicator").value,start:Number(el("start").value),end:Number(el("end").value)});series[data.sha256]=data;show("statistics",series);});
action("draft",async()=>{generated=null;const data=await api(requireProject()+"/draft","POST",{sources:JSON.parse(el("sources").value),model:el("model").value});show("result",data);const scenes=data.report.draft?.scenes;if(Array.isArray(scenes))generated=scenes.map(s=>s.narration).join("\n\n");});
action("apply",async()=>{if(generated&&(!el("script").value||confirm("Replace current editor text with generated narration?")))el("script").value=generated;});
action("audit",async()=>{if(project&&el("script").value!==project.script)throw Error("Save script edits before auditing");show("result",await api(requireProject()+"/audit","POST",{bindings:JSON.parse(el("bindings").value),series}));});
action("reports",async()=>show("history",await api(requireProject()+"/reports")));
refresh().catch(e=>{el("status").textContent="Error: "+e.message;});
