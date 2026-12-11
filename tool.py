# Created and owned by Shoukhin.
"""Audit compatibility of explicitly normalized API contracts."""
import argparse,json,re
METHODS={"GET","POST","PUT","PATCH","DELETE","HEAD","OPTIONS","TRACE"}
LOCATIONS={"path","query","header","cookie","body"}
TYPES={"string","integer","number","boolean","array","object","null"}
def text(x):
    if not isinstance(x,str) or not x.strip() or len(x)>256:raise ValueError("invalid identifier")
    return x
def normalize(rows):
    if not isinstance(rows,list) or len(rows)>10000:raise ValueError("invalid operation list")
    out={};count=0
    for x in rows:
        if not isinstance(x,dict):raise ValueError("invalid operation")
        path=text(x.get("path"));method=text(x.get("method")).upper()
        if not path.startswith("/") or "?" in path or "#" in path or method not in METHODS:raise ValueError("invalid method or template")
        k=(path,method)
        if k in out:raise ValueError("duplicate operation")
        params=x.get("parameters");success=x.get("success")
        if not isinstance(params,list) or len(params)>1000 or not isinstance(success,list) or not success:raise ValueError("invalid operation fields")
        count+=len(params)
        if count>100000:raise ValueError("too many parameters")
        if any(type(v) is not int or not 200<=v<=299 for v in success) or len(set(success))!=len(success):raise ValueError("invalid success status")
        table={}
        for p in params:
            if not isinstance(p,dict):raise ValueError("invalid parameter")
            loc=text(p.get("in"));n=text(p.get("name"));t=text(p.get("type"));r=p.get("required")
            if loc not in LOCATIONS or t not in TYPES or type(r) is not bool or (loc=="path" and not r):raise ValueError("invalid parameter declaration")
            n=n.lower() if loc=="header" else n;pk=(loc,n)
            if pk in table:raise ValueError("duplicate parameter")
            table[pk]=(t,r)
        out[k]=(table,set(success))
    return out
def audit(d):
    if not isinstance(d,dict):raise ValueError("object required")
    old=normalize(d.get("baseline"));new=normalize(d.get("candidate"));findings=[]
    for path,method in sorted(old):
        k=(path,method)
        def add(code,**kw):findings.append(dict(path=path,method=method,code=code,**kw))
        if k not in new:add("operation_removed");continue
        op,os=old[k];np,ns=new[k]
        for loc,n in sorted(set(op)|set(np)):
            pk=(loc,n);fields={"location":loc,"parameter":n}
            if pk not in np:add("parameter_removed",**fields);continue
            if pk not in op:
                if np[pk][1]:add("required_parameter_added",**fields)
                continue
            if op[pk][0]!=np[pk][0]:add("parameter_type_changed",**fields)
            if not op[pk][1] and np[pk][1]:add("parameter_became_required",**fields)
        for status in sorted(os-ns):add("success_status_removed",status=status)
    return {"baseline_operations":len(old),"candidate_operations":len(new),"added_operations":len(set(new)-set(old)),"findings":findings,"passed":not findings}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("file");a=p.parse_args()
    try:
        with open(a.file,encoding="utf-8") as f:r=audit(json.load(f))
        print(json.dumps(r,indent=2));return 0 if r["passed"] else 1
    except (OSError,ValueError):p.error("invalid normalized API contract")
if __name__=="__main__":raise SystemExit(main())
