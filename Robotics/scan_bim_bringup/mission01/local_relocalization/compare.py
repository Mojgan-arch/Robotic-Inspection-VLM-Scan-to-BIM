"""Offline comparison for the selected probe only."""
import sys, math, json, shutil, tempfile
import numpy as np
import probe as p
here=p.Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'inspection_resume'))
import recovery
root=here.parents[4]/'outputs/robotics/unitree_go2'
path=p.Path(sys.argv[1])
d=np.load(path,allow_pickle=False)
if str(d['episode'])!=p.EP or str(d['source_sha'])!=p.SHA:
 raise ValueError('Wrong episode')
a=p.world(*p.reference(root))
bs=[p.world(d['xyz'+str(i)],d['lidar'+str(i)]) for i in range(5)]
def index(q,h=.12):
 key=lambda p:np.floor(p/h).astype(int)@np.array([1000000,1000,1])
 shifts=np.indices((3,3,3)).reshape(3,-1).T-1
 idx=np.repeat(np.arange(len(q)),27)
 keys=(key(q)[:,None]+shifts@[1000000,1000,1]).ravel()
 ix=keys.argsort(); keys=keys[ix]; idx=idx[ix]
 def nearest(x):
  k=key(x); l=np.searchsorted(keys,k);n=np.searchsorted(keys,k,'right')-l
  i=np.repeat(np.arange(len(x)),n); j=idx[np.repeat(l-n.cumsum()+n,n)+np.arange(len(i))]
  ds=((x[i]-q[j])**2).sum(1)
  return i,j,ds
 return nearest
def make(a,h):
 f=index(a,h);i,j,ds=f(a);ok=ds<h*h;i,j=i[ok],j[ok]
 cnt=np.bincount(i)
 def avg(y):return np.stack([np.bincount(i,weights=r)/cnt for r in y.T],1)
 mu=avg(a[j]);diff=a[j]-mu[i]
 cov=avg((diff[:,:,None]*diff[:,None,:]).reshape(-1,9)).reshape(-1,3,3)
 e,v=np.linalg.eigh(cov)
 good=(cnt>=5)&(e[:,0]<.06*e[:,1])&(e[:,1]>.00008)&(abs(v[:,2,0])<.45)
 print('surface',sum(good))
 return a[good],v[good,:,0],index(a[good],.10)
def fit(b,m,init=(0,0,0),cut=.08):
 q,n,f=m;origin=np.array([17.2914,12.305,0]);r=b-origin
 t=np.array(init,float)
 for step in range(12):
  c,s=np.cos(t[2]),np.sin(t[2]);x=r@np.array([[c,s,0],[-s,c,0],[0,0,1]])+origin+[*t[:2],0]
  i,j,ds=f(x);near=np.full(len(x),1.);np.minimum.at(near,i,ds);mask=(ds==near[i])&(ds<cut**2)
  i,j=i[mask],j[mask];nx,ny=n[j,:2].T
  res=((q[j]-x[i])*n[j]).sum(1);J=np.stack([nx,ny,ny*(x[i,0]-origin[0])-nx*(x[i,1]-origin[1])],1)
  w=1/np.sqrt(1+(res/.018)**2)
  delta=np.linalg.lstsq(J*w[:,None],res*w,rcond=None)[0];t+=delta
  if np.linalg.norm(delta)<1e-6:break
 return np.round([t[0],t[1],np.degrees(t[2]),len(i),np.median(abs(res))],6)

with tempfile.TemporaryDirectory() as t:
 tmp=p.Path(t);(tmp/p.EP).mkdir();shutil.copy(root/p.EP/'onboard.zip',tmp/p.EP)
 initial=recovery.anchor(recovery.restore(tmp),(.29115,.0475,.0765,0),(19.85,18.2,np.pi))
q=np.array(json.loads((here.parent/'inspection_v3/memory.json').read_bytes())['trail'])
v=np.diff(q,axis=0)
u=np.pi-initial[2];c,s=np.cos(u),np.sin(u)
def calc(x):
 xy=(x-np.array(initial[:2]))@np.array([[c,s],[-s,c]])+[19.85,18.2]
 t=np.clip(((xy-q[:-1])*v).sum(1)/(v*v).sum(1),0,1)
 return dict(xy=xy.tolist(),waypoint_m=float(np.linalg.norm(q-xy,axis=1).min()),segment_m=float(np.linalg.norm(q[:-1]+t[:,None]*v-xy,axis=1).min()))
rows=[]
for i,b in enumerate(bs):
 body=d[f'body{i}']
 if d[f'odom_ns{i}']!=d['stamp_ns'][i]:raise ValueError('Not synchronous')
 rows.append(dict(stamp=int(d['stamp_ns'][i]),body=body.tolist(),raw=calc(body[:2]),coarse=p.match(a,b).tolist(),fits=[]))
for h in [.13,.16,.24]:
 m=make(a,h)
 for i,b in enumerate(bs):
  for seed in [(0,0,0),(.04,-.04,.012),(-.04,.04,-.012)]:
   r=fit(b,m,seed)
   body=d[f'body{i}'][:2];delta=body-[17.2914,12.305]
   angle=math.radians(r[2]);co,si=math.cos(angle),math.sin(angle)
   adj=body+r[:2]+delta@np.array([[co-1,si],[-si,co-1]])
   rows[i]['fits'].append(dict(radius=h,seed=seed,fit=r.tolist(),**calc(adj)))
for name in ['waypoint_m','segment_m']:
 print(name,np.percentile([r['raw'][name] for r in rows],[0,100]),np.percentile([f[name] for r in rows for f in r['fits']],[0,100]))
print(np.percentile([f['fit'] for r in rows for f in r['fits']],[0,100],axis=0))
(root/(path.stem+'_comparison.json')).write_text(json.dumps(rows,indent=2,allow_nan=False))

