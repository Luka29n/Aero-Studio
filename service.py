from solver import *
import threading,concurrent.futures as cf,secrets,http.server
from functools import lru_cache
port=8766
host='127.0.0.1:8766'
token=secrets.token_hex(24)
default=dict(speed=25,rho=1.2,steps=200,level=4,start=0,end=90,delta=10,unit=.001,mu=18.1,ti=2,length=.02,sx=0,sy=0,sz=0,roll=0,pitch=0,yaw=0,tilt=0,offset=0,az=0,el=0,wx=0,wy=0,wz=0,basis='wind',axis='pitch',model='',scale=1)

active=''
lock=threading.Lock()
stop=threading.Event()
def read(p):return p.read_text(errors='replace') if p.exists() else ''
def angles(c):
 a,b=c['start'],c['end']
 delta=c['delta']*(1 if a<b else -1)
 n=math.ceil(abs((b-a)/delta)-1e-8)
 if n>360:raise ValueError('limit')
 return [round(a+i*delta,5) for i in range(n)]+[b]
def config(folder):return {**default,**json.loads(read(folder/'config.json') or '{}')}
def status(folder,a,c):
 path=folder/str(a)
 m=read(path/'checkMesh.log')
 cells=re.search(r'cells:\s+(\d+)',m)
 log=read(path/'foamRun.log')
 end=log.strip().endswith('End')
 err=read(path/'error.txt')
 state='solve' if log else 'mesh' if path.exists() else 'wait'
 d=dict(angle=a,n=0,cells=int(cells[1]) if cells else None,state=state)
 if err:return dict(d,state='cancel' if err=='cancel' else 'error',error=err)
 if not end and folder.name!=active:d['state']='interrupted'
 def coeff(name):
  f=next(path.glob('postProcessing/'+name+'/*/*.dat'),None)
  if not f:return []
  values=[]
  for line in read(f).splitlines():
   if line.startswith('#'):continue
   try:t,cm,x,z,_,_=map(float,line.split())
   except ValueError:continue
   values.append((x,z))
  return values
 xz=coeff('forceCoeffs')
 if not xz:return d
 d['n']=len(xz)-1
 res={}
 for key,v in re.findall(r'Solving for (Ux|Uy|Uz|p|k|omega), Initial residual = ([0-9.eE+-]+),',log[-6000:]):
  res[key]=float(v)
 if len(res)==6 and all(map(math.isfinite,res.values())):d['res']=max(res.values())
 if end and 'Mesh OK.' in m and len(xz)>=c['steps']:
  side=coeff('sideForce')
  if (folder/'model.stl').exists() and len(side)!=len(xz):return dict(d,state='error',error='sideForce')
  _,proj=matrices(c,a)
  raw=np.array([[x,side[i][1] if side else 0,z] for i,(x,z) in enumerate(xz)])*.006526
  areas=np.array([c['sx'],c['sy'],c['sz']])
  history=raw@proj.T/areas
  if not np.isfinite(history).all() or abs(raw).max()>1e6*max(areas):return dict(d,state='error',error='divergence')
  tail=history[-40:];avg=tail.mean(0)
  drift=float(np.max(abs(tail[:20].mean(0)-tail[20:].mean(0))/np.maximum(.1,abs(avg))))
  forces=avg*areas*.5*c['rho']*c['speed']**2
  d.update(drift=drift,state='ok' if drift<.02 and d.get('res',1)<.001 else 'check')
  for i,key in enumerate('xyz'):
   if i!=1 or side:d['c'+key]=avg[i];d['f'+key]=forces[i]
 return d
def snapshot(folder):
 c=config(folder)
 return dict(name=folder.name,config=c,active=active,rows=[status(folder,a,c) for a in angles(c)])
def execute(folder,c):
 global active
 def calc(a):
  path=folder/str(a)
  try:
   if stop.is_set():raise ValueError('cancel')
   run(path,a,c,stop)
  except Exception as e:
   path.mkdir(exist_ok=True)
   write(path/'error.txt',str(e)[:100])
 try:
  with cf.ThreadPoolExecutor(2 if c['level']==5 else 4) as pool:list(pool.map(calc,angles(c)))
 finally:active='';lock.release()
def validate(c):
 limits=dict(speed=(.1,100),rho=(.1,20),steps=(100,1500),delta=(.01,360),mu=(1,500),ti=(.01,30),length=(.00001,50))
 for k in ['sx','sy','sz']:limits[k]=(1e-12,1e8)
 axes='tilt roll pitch yaw az el wx wy wz'.split()
 for k in axes+['start','end','offset']:limits[k]=(-180,180)
 for k,(lo,hi) in limits.items():
  if type(c[k]) not in (int,float) or not lo<=c[k]<=hi:raise ValueError('parameters')
 if c['axis'] not in axes or c['basis'] not in ['body','wind','world'] or c['unit'] not in [.001,.01,.0254,1] or type(c['steps'])!=int or c['level'] not in [3,4,5] or type(c['level'])!=int:raise ValueError('parameters')
 if max(0,abs(c['el']),*(abs(c[k]) for k in ['start','end'] if c['axis']=='el'))>90:raise ValueError('parameters')
 c['model']=re.sub(r'[^\w. ()-]','_',c['model'])[:80]
 angles(c)
@lru_cache(maxsize=3)
def slice_data(path,scale):return section(path,scale)
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def reply(self,b,m='application/octet-stream',code=200):
  self.send_response(code);self.send_header('Content-Type',m);self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.send_header('X-Frame-Options','DENY');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(b)
 def js(self,obj,code=200):self.reply(json.dumps(obj,allow_nan=False).encode(),'application/json',code)
 def do_GET(self):
  if self.headers.get('Host')!=host:return self.send_error(403)
  if self.path=='/':return self.reply((src/'index.html').read_bytes().replace(b'KEYHERE',token.encode()),'text/html; charset=utf-8')
  if self.path=='/list':return self.js(dict(active=active,default=default,names=sorted([p.name for p in root.glob('serie*') if ((p/'model.stl').exists()) and re.fullmatch('serie[0-9]+',p.name)],reverse=True)))
  m=re.fullmatch(r'/(data|mesh|slice)/(serie[0-9]+)(?:/(\d+))?',self.path)
  if not m or not (root/m[2]).is_dir():return self.send_error(404)
  folder=root/m[2]
  if m[1]=='data':return self.js(snapshot(folder))
  if m[1]=='mesh':return self.reply((folder/'model.stl').read_bytes())
  c=config(folder);a=angles(c)[int(m[3])]
  if 'cx' not in status(folder,a,c):return self.send_error(404)
  try:self.reply(slice_data(folder/str(a),c['scale']))
  except Exception:self.send_error(422)
 def do_POST(self):
  global active
  if self.headers.get('Host')!=host or self.headers.get('Origin')!='http://'+host or self.headers.get('X-Aero')!=token:return self.send_error(403)
  if self.path=='/stop':
   if active:stop.set()
   return self.js(True)
  if self.path!='/run':return self.send_error(404)
  if not lock.acquire(False):return self.js('busy',409)
  try:
   n=int(self.headers['Content-Length'])
   if n<284 or n>10000084:raise ValueError('geometry')
   c=json.loads(self.headers['X-Config'])
   if set(c)!=set(default):raise ValueError('parameters')
   validate(c)
   raw=self.rfile.read(n)
   if len(raw)!=n or struct.unpack('<I',raw[80:84])[0]*50+84!=n:raise ValueError('geometry')
   import tempfile
   with tempfile.TemporaryDirectory() as tmp:
    file=Path(tmp)/'model.stl';file.write_bytes(bytes(80)+raw[80:])
    if not np.isfinite(np.frombuffer(raw[84:],dtype='3f,(3,3)f,u2')['f1']).all():raise ValueError('geometry')
    pts=geometry(file);data=stl(pts)
   size=2*np.linalg.norm(pts,axis=2).max()*c['unit']
   c['scale']=float(size/.48)
   if not .0001<size<1000:raise ValueError('geometry')
   folder=root/('serie'+time.strftime('%Y%m%d%H%M%S'))
   folder.mkdir();(folder/'model.stl').write_bytes(data);write(folder/'config.json',json.dumps(c))
   active=folder.name;stop.clear();threading.Thread(target=execute,args=(folder,c)).start()
  except Exception as e:
   lock.release();return self.js(str(e)[:60],400)
  self.js(folder.name)
if __name__=='__main__':http.server.ThreadingHTTPServer((os.getenv('AERO_BIND','127.0.0.1'),port),Handler).serve_forever()

