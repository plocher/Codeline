import sys, collections
import xml.etree.ElementTree as ET
SEG={"HORIZONTAL":("LEFT","RIGHT"),"VERTICAL":("TOP","BOTTOM"),"UPPERSLASH":("LEFT","TOP"),"LOWERSLASH":("RIGHT","BOTTOM"),"UPPERBACKSLASH":("RIGHT","TOP"),"LOWERBACKSLASH":("LEFT","BOTTOM")}
OPP={"LEFT":"RIGHT","RIGHT":"LEFT","TOP":"BOTTOM","BOTTOM":"TOP"}
D={"LEFT":(-1,0),"RIGHT":(1,0),"TOP":(0,-1),"BOTTOM":(0,1)}
def load(cats, jmri):
    r=ET.parse(cats).getroot(); j=ET.parse(jmri).getroot()
    user={}
    for e in j.iter():
        sn=e.find("systemName"); un=e.find("userName")
        if sn is not None and un is not None: user[sn.text]=un.text
    cells={}
    for s in r.find("TRACKPLAN").findall("SECTION"):
        x,y=int(s.get("X")),int(s.get("Y"))
        cells[(x,y)]={"s":s,"edges":{e.get("EDGE"):e for e in s.findall("SEC_EDGE")},
                      "tracks":[(t.text or "").strip() for t in s.findall("TRACKGROUP/TRACK")]}
    return r,cells,user
def ios(e,user):
    i=e.find("IOSPEC"); a=f'{i.get("JMRIPREFIX")}{i.get("DECADDR")}'
    return f'{a}({user.get(a, i.get("USER_NAME") or "-")}):{(i.text or "").strip()[0]}'
def blocks(cells):
    par={}
    def find(a):
        while par.setdefault(a,a)!=a: par[a]=par[par[a]]; a=par[a]
        return a
    def union(a,b): par[find(a)]=find(b)
    dangling=[]
    for (x,y),c in cells.items():
        for t in c["tracks"]:
            a,b=SEG[t]; union((x,y,a),(x,y,b))
        for en,e in c["edges"].items():
            sh=e.find("SHARED")
            if sh is not None: nx,ny=int(sh.get("X")),int(sh.get("Y"))
            else: nx,ny=x+D[en][0],y+D[en][1]
            n=cells.get((nx,ny))
            if n is None or OPP[en] not in n["edges"]:
                dangling.append((x,y,en,(nx,ny) if sh is not None else None)); continue
            if e.find("BLOCK") is None and n["edges"][OPP[en]].find("BLOCK") is None:
                union((x,y,en),(nx,ny,OPP[en]))
    name={}
    for (x,y),c in cells.items():
        for en,e in c["edges"].items():
            b=e.find("BLOCK")
            if b is not None and b.get("NAME"):
                name.setdefault(find((x,y,en)),[]).append(b)
    return find,name,dangling
