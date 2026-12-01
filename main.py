import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL unset")
F="abcdefgh"
ST=[];JP=[]
for q in range(32):
 r,f=q>>2,(q&3)*2+(q>>2&1);s=[];j=[]
 for dr,df in((1,-1),(1,1),(-1,-1),(-1,1)):
  a,b=r+dr,f+df
  s.append(a*4+(b>>1) if 0<=a<8 and 0<=b<8 else -1)
  a,b=r+2*dr,f+2*df
  j.append(a*4+(b>>1) if 0<=a<8 and 0<=b<8 else -1)
 ST.append(s);JP.append(j)
def nm(q):return F[(q&3)*2+(q>>2&1)]+str((q>>2)+1)
def dirs(p):return range(4) if p&3==2 else (range(2) if p<4 else range(2,4))
def crown(p,q):return p&3==1 and (q>=28 if p<4 else q<4)
def jumps(b,q,p,path,cap,out):
 any_=False
 for d in dirs(p):
  l=JP[q][d]
  if l<0 or b[l]:continue
  m=ST[q][d];x=b[m]
  if not x or (x<4)==(p<4):continue
  any_=True;b[m]=0;path.append(l);cap.append(m)
  if crown(p,l):out.append((tuple(path),tuple(cap),True))
  else:jumps(b,l,p,path,cap,out)
  cap.pop();path.pop();b[m]=x
 if not any_ and cap:out.append((tuple(path),tuple(cap),False))
def gen(b,side):
 out=[]
 for q in range(32):
  p=b[q]
  if not p or (p<4)!=(side==0):continue
  b[q]=0;jumps(b,q,p,[q],[],out);b[q]=p
 if out:return out
 for q in range(32):
  p=b[q]
  if not p or (p<4)!=(side==0):continue
  for d in dirs(p):
   t=ST[q][d]
   if t>=0 and not b[t]:out.append(((q,t),(),crown(p,t)))
 return out
def apply(b,mv):
 path,cap,cr=mv;n=list(b);p=n[path[0]];n[path[0]]=0
 for c in cap:n[c]=0
 if cr:p+=1
 n[path[-1]]=p;return n
# piece-square values from Black's view (white mirrored by 31-q)
MP=[(q>>2)*5+(5 if (q&3) in(1,2) else 0) for q in range(32)]
KP=[6+(6 if (q&3) in(1,2) and 1<(q>>2)<6 else 0) for q in range(32)]
def ev(b,side):
 s=0
 for q in range(32):
  p=b[q]
  if not p:continue
  if p<4:v=(300+KP[q]) if p&3==2 else (100+MP[q]);s+=v
  else:v=(300+KP[31-q]) if p&3==2 else (100+MP[31-q]);s-=v
 return s if side==0 else -s
N=[0];TT={}
def search(b,side,depth,alpha,beta,quiet):
 N[0]+=1
 if quiet>=40:return 0
 if depth<=0:return qsearch(b,side,alpha,beta,quiet,0)
 key=(bytes(b),side)
 hit=TT.get(key)
 if hit and hit[0]>=depth:return hit[1]
 moves=gen(b,side)
 if not moves:return -100000-depth
 moves.sort(key=lambda m:(-len(m[1]),m[0]))
 best=-10**9
 for mv in moves:
  v=-search(apply(b,mv),1-side,depth-1,-beta,-alpha,0 if mv[1] else quiet+1)
  if v>best:best=v
  if v>alpha:alpha=v
  if alpha>=beta or N[0]>60000:break
 if alpha<beta:TT[key]=(depth,best)
 return best
def qsearch(b,side,alpha,beta,quiet,ply):
 N[0]+=1
 if quiet>=40:return 0
 stand=ev(b,side)
 if ply>10:return stand
 if stand>=beta:return stand
 if stand>alpha:alpha=stand
 moves=[m for m in gen(b,side) if m[1]]
 if not moves:
  return stand if gen(b,side) else -100000
 for mv in moves:
  v=-qsearch(apply(b,mv),1-side,-beta,-alpha,0,ply+1)
  if v>=beta:return v
  if v>alpha:alpha=v
  if N[0]>60000:break
 return alpha
def choose(pos,legal):
 parts=pos.split();sq=parts[0];side=0 if parts[1]=="b" else 1;quiet=int(parts[2])
 b=[{".":0,"b":1,"B":2,"w":5,"W":6}[c] for c in sq]
 legal=set(legal);moves=[]
 for mv in gen(b,side):
  s="".join(nm(q) for q in mv[0])
  if s in legal:moves.append((s,mv))
 if not moves:return legal.pop()
 TT.clear();best=None;bs=-10**18
 for depth in(6,7,8):
  N[0]=0;cur=None;cs=-10**18
  for s,mv in moves:
   v=-search(apply(b,mv),1-side,depth-1,-10**9,10**9,0 if mv[1] else quiet+1)
   if v>cs:cs,cur=v,s
   if N[0]>60000:break
  best,bs=cur,cs
  if N[0]<=60000:moves.sort(key=lambda t:t[0]!=best)
 return best
def post(path,body):
 req=urllib.request.Request(U+path,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(req) as r:return json.load(r)
 except urllib.error.HTTPError as e:sys.exit(f"{path}: HTTP {e.code} {e.read().decode(errors='replace')}")
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
 print(g["game"],g["outcome"],file=sys.stderr)
print("done",g.get("wins"),g.get("draws"),g.get("losses"),file=sys.stderr)
