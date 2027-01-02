import re,sys,json,glob,pyarrow.parquet as pq
D,E=sys.argv[1:3];z=lambda s:s.replace("\u200b","").replace("\u17D2\u178A","\u17D2\u178F")
W=set()
rac=[r['word'] or '' for r in pq.read_table(D+"/rac.parquet").to_pylist()]
for w in rac:
    for q in re.split(r"[ ,/()]+",z(w)):
        if q:W.add(q)
kk=set(z(w) for w in re.findall(r'"t_main": "([^"]+)"',open(D+"/kk.json",encoding="utf8").read()))
seen=set()
for f in sorted(glob.glob(E+"/scenes[1-5].cjs")):
    s=re.sub(r"//.*","",open(f,encoding="utf8").read())
    for q in re.findall(r'["\']([^"\']*[\u1780-\u17b3][^"\']*)["\']',s):
        for t in re.findall(r"[\u1780-\u17d3\u17d7\u17dd]+",q):
            if t in seen:continue
            seen.add(t);u=z(t);n=len(u);best=[(0,[])]+[None]*n
            for i in range(n):
                if best[i] is None:continue
                for j in range(i+1,n+1):
                    w=u[i:j];nx=u[j:j+1]
                    if nx and ('\u17b4'<=nx<='\u17d3'):continue
                    if w and '\u17b4'<=w[0]<='\u17d3':continue
                    ok=w in W;k2=w in kk
                    c=best[i][0]+(1 if ok else 1.2 if k2 else 50+5*len(w));v=(c,best[i][1]+[w if ok else w+"(kk)" if k2 else "【"+w+"】"])
                    if best[j] is None or c<best[j][0]:best[j]=v
            b=best[n];print("NG" if b[0]>=50 else "ok",t,"→"," | ".join(b[1]))
