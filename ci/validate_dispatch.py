#!/usr/bin/env python3
import json, os, re, sys
from pathlib import Path
OWNER="lm846802297-bit"
SHA=re.compile(r"^[0-9a-fA-F]{40}$")
def main():
    try:
        event=json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
        name=os.environ["GITHUB_EVENT_NAME"]
        p=event.get("client_payload",{}) if name=="repository_dispatch" else event.get("inputs",{})
        repo=p.get("repository") or os.environ.get("REPOSITORY_INPUT","")
        sha=p.get("sha") or os.environ.get("SHA_INPUT","")
        if name not in ("repository_dispatch","workflow_dispatch"): raise ValueError("unsupported event")
        if not isinstance(repo,str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repo) or repo.split("/")[0].lower()!=OWNER: raise ValueError("invalid repository")
        if not isinstance(sha,str) or not SHA.fullmatch(sha): raise ValueError("full commit SHA required")
        reg=json.loads(Path("ci/repositories.json").read_text())
        public=reg["repositories"]
        private=json.loads(os.environ.get("PRIVATE_ALLOWLIST","[]") or "[]")
        if isinstance(private,dict): private=private.get("repositories",[])
        if name=="workflow_dispatch" and repo not in public: raise ValueError("manual dispatch for private projects disabled")
        if repo in public: entry=public[repo]; visibility="public"
        else:
            found=[x for x in private if x.get("repository")==repo]
            if not found: raise ValueError("repository not registered")
            entry=found[0]; visibility="private"
        if visibility=="private" and name!="repository_dispatch": raise ValueError("private dispatch must originate in source repository")
        profiles=entry["allowed_profiles"]; timeout=entry.get("max_timeout_minutes",45)
        if entry.get("visibility",visibility)!=visibility or not isinstance(profiles,list) or not profiles or not isinstance(timeout,int) or not 1<=timeout<=120: raise ValueError("invalid registry entry")
        with open(os.environ["GITHUB_OUTPUT"],"a") as f:
            f.write(f"repository={repo}\nsha={sha.lower()}\nvisibility={visibility}\nprofiles={','.join(profiles)}\ntimeout={timeout}\n")
    except Exception as e:
        print("Central CI request rejected: "+str(e),file=sys.stderr); raise SystemExit(2)
if __name__=="__main__": main()