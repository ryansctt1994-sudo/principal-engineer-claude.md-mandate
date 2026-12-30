"""Limited format checks only; not agent execution or full spec validation."""
from pathlib import Path
import json,re,yaml
ROOT=Path(__file__).resolve().parents[2]/"SKILLS"
def shape(text,directory):
    parts=text.split("---",2)
    if len(parts)!=3 or parts[0].strip() or not parts[2].strip():return False
    meta=yaml.safe_load(parts[1])
    if not isinstance(meta,dict):return False
    name=meta.get("name");desc=meta.get("description")
    return (isinstance(name,str) and name==directory and len(name)<=64
            and bool(re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*",name))
            and isinstance(desc,str) and 0<len(desc.strip())<=1024)
def scan():
    return {p.parent.name:shape(p.read_text(),p.parent.name) for p in sorted(ROOT.glob("*/SKILL.md"))}
if __name__=="__main__":
    print(json.dumps({"checks":scan(),"yaml_version":yaml.__version__},sort_keys=True,indent=2))
