#!/usr/bin/env python3
import json, os, platform, re, shutil, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
def inside(root, rel):
    p=(root/rel).resolve()
    if not p.is_relative_to(root) or not p.is_dir(): raise ValueError("working directory escapes repository or does not exist")
    return p
def main():
    source=Path(os.environ["SOURCE"]).resolve(); out=Path(os.environ["RUNNER_TEMP"])/"central-ci-results"; out.mkdir(parents=True,exist_ok=True)
    private=os.environ["VISIBILITY"]=="private"; logs=out/"logs"; logs.mkdir(exist_ok=True)
    steps=[]; start=time.monotonic(); status="failed"; profile="unknown"
    try:
        m=json.loads((source/".central-ci.json").read_text())
        if m.get("schema_version")!=1: raise ValueError("unsupported manifest schema")
        profile=m["profile"]; allowed=set(os.environ["PROFILES"].split(","))
        if profile not in allowed: raise ValueError("profile not centrally allowed")
        limit=int(os.environ["MAX_TIMEOUT"]); total=m.get("timeout_minutes",limit)
        if not isinstance(total,int) or not 1<=total<=limit: raise ValueError("timeout exceeds central limit")
        commands=m["steps"]
        if not isinstance(commands,list) or not 1<=len(commands)<=20: raise ValueError("invalid step count")
        if sum(s.get("timeout_minutes",min(10,total)) for s in commands)>total: raise ValueError("step timeout sum exceeds total")
        for i,s in enumerate(commands,1):
            cwd=inside(source,s.get("working_directory","."))
            timeout=s.get("timeout_minutes",min(10,total))
            if not isinstance(timeout,int) or not 1<=timeout<=total: raise ValueError("invalid step timeout")
            env={"PATH":os.environ.get("PATH","/usr/bin:/bin"),"HOME":str(out/"home"),"CI":"true","LANG":"C.UTF-8","TMPDIR":str(out/"tmp")}
            (out/"home").mkdir(exist_ok=True); (out/"tmp").mkdir(exist_ok=True)
            for k,v in s.get("env",{}).items():
                if not re.fullmatch(r"[A-Z_][A-Z0-9_]{0,63}",k) or k.startswith(("GITHUB_","ACTIONS_","RUNNER_","CENTRAL_CI_")) or not isinstance(v,str): raise ValueError("unsafe env entry")
                env[k]=v
            log=logs/f"step-{i:02d}.log"
            try:
                with log.open("w") as f: result=subprocess.run(["bash","-euo","pipefail","-c",s["run"]],cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=timeout*60)
                code=result.returncode; state="passed" if code==0 else "failed"
            except subprocess.TimeoutExpired: code=124; state="timed_out"
            item={"index":i,"name":s["name"] if not private else f"step-{i}","status":state,"exit_code":code}
            if not private: item["log_file"]=f"logs/{log.name}"; print(log.read_text(errors="replace"))
            else: print(f"Private central CI step {i}: {state}")
            steps.append(item)
            if state!="passed": break
        status="passed" if len(steps)==len(commands) and all(s["status"]=="passed" for s in steps) else "failed"
        if status=="passed" and not private:
            for pattern in m.get("artifacts",[]):
                if Path(pattern).is_absolute() or ".." in Path(pattern).parts: raise ValueError("unsafe artifact pattern")
                for item in source.glob(pattern):
                    if item.is_file():
                        dest=out/"artifacts"/item.relative_to(source); dest.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(item,dest)
    except Exception as e:
        print("Private central CI setup failed" if private else f"Central CI setup failed: {e}")
    summary={"schema_version":1,"status":status,"started_at":datetime.now(timezone.utc).isoformat(),"duration_seconds":round(time.monotonic()-start,3),"environment":{"python":platform.python_version(),"platform":platform.platform()},"steps":steps}
    if not private: summary.update({"profile":profile,"source_commit":os.environ["SOURCE_SHA"]})
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    with open(os.environ["GITHUB_OUTPUT"],"a") as f: f.write(f"status={status}\n")
    with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as f: f.write(f"## Central CI\n\nStatus: **{status.upper()}**\n")
    raise SystemExit(0 if status=="passed" else 1)
if __name__=="__main__": main()