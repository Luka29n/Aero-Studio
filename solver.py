import os,math,struct,shutil,re,subprocess,json,time,sys,statistics
from pathlib import Path
src=Path(__file__).resolve().parent
root=Path.home()/'AeroCFD'
root.mkdir(exist_ok=True)
def write(p,t):
 tmp=p.with_suffix('.tmp')
 tmp.write_text(t)
 tmp.replace(p)
from model import geometry,stl,matrices,section,np
def make(path,ang,cfg):
 speed,rho,steps,level=[cfg[k] for k in ('speed','rho','steps','level')]
 shutil.copytree(Path(os.environ['FOAM_TUTORIALS'])/'incompressibleFluid/motorBikeSteady',path)
 def edit(f,*pairs):
  p=path/f;t=p.read_text()
  for a,b in pairs:
   t,n=re.subn(a,b,t)
   assert n,(f,a)
  p.write_text(t)
 pts=geometry(path.parent/'model.stl')*cfg['unit']
 matrix,_=matrices(cfg,ang)
 (path/'constant/geometry/drone.stl').write_bytes(stl(pts@matrix.T))
 edit('system/blockMeshDict',(r'(?s)vertices.*?blocks','''vertices
(
 (-1.024 -0.832 -0.832) (2.176 -0.832 -0.832) (2.176 0.832 -0.832) (-1.024 0.832 -0.832)
 (-1.024 -0.832 0.832) (2.176 -0.832 0.832) (2.176 0.832 0.832) (-1.024 0.832 0.832)
);
blocks'''),(r'20 8 8','50 26 26'),('type wall','type patch'))
 edit('system/surfaceFeaturesDict',('motorBike.obj','drone.stl'))
 edit('system/snappyHexMeshDict',('motorBike.obj','drone.stl'),('motorBike.eMesh','drone.eMesh'),(r'min \(-1.0.*?;', 'min (-0.22 -0.25 -0.22);'),(r'max \( 8.0.*?;', 'max (0.55 0.25 0.22);'),(r'level 6;',f'level {level};'),(r'level \(5 6\);',f'level ({level} {level});'),(r'level   4;', 'level   2;'),(r'insidePoint .*?;', 'insidePoint (-0.731 0.213 0.191);'),(r'addLayers +true;', 'addLayers false;'))
 (path/'0/U.orig').rename(path/'0/U')
 for f in ['U','p','omega','nut','k']:
  edit('0/'+f,(r'(?s)lowerWall\s*\{.*?\}', 'lowerWall { type slip; }' if f!='nut' else 'lowerWall { type calculated; value uniform 0; }'))
 ke=1.5*(speed*cfg['ti']/100)**2
 edit('0/include/initialConditions',(r'\(20 0 0\)',f'({speed} 0 0)'),('0.24;',f'{ke};'),('1.78;',f'{ke**.5/(.09**.25*cfg["length"])};'))
 edit('constant/physicalProperties',('1.5e-05',str(cfg['mu']*1e-6/rho)))
 edit('system/controlDict',(r'endTime +500;',f'endTime {steps};'),(r'writeInterval +100;',f'writeInterval {steps};'))
 edit('system/functions',(r'#includeFunc (cutPlane|streamlines)',''))
 edit('system/forceCoeffs',(r'rhoInf +1;',f'rhoInf {rho};'),(r'magUInf +20;',f'magUInf {speed};'),(r'Aref +0.75;','Aref 0.006526;'),(r'CofR +\(.*?\);','CofR (0 0 0);'))
 edit('system/fvSolution',(r'U +0.9;', 'U 0.72;'))

 scale=cfg['scale']
 edit('system/blockMeshDict',('vertices',f'scale {scale};\nvertices'))
 def resize(m):
  return m[1]+' ('+' '.join(str(float(i)*scale) for i in m[2].split())+');'
 edit('system/snappyHexMeshDict',(r'(min|max|insidePoint) \(([^)]+)\);',resize))
 with (path/'system/meshQualityDict').open('a') as f:f.write('\nmaxBoundarySkewness 3.8;\n')
 fc=(path/'system/forceCoeffs').read_text()
 with (path/'system/functions').open('a') as f:
  f.write('\nsideForce\n{\n'+fc.replace('(0 0 1)','(0 1 0)').replace('pitchAxis       (0 1 0)','pitchAxis       (0 0 1)')+'\n}\n')
 (path/'drone.foam').touch()
def run(path,a,c,stop):
 make(path,a,c)
 for cmd in ['surfaceFeatures','blockMesh','snappyHexMesh','checkMesh','foamRun']:
  if stop.is_set():raise ValueError('cancel')
  with (path/(cmd+'.log')).open('w') as f:
   proc=subprocess.Popen([cmd],cwd=path,stdout=f,stderr=subprocess.STDOUT)
   while proc.poll() is None:
    if stop.wait(.5):
     proc.terminate();proc.wait();raise ValueError('cancel')
   if proc.returncode:raise ValueError(cmd)
  if cmd=='checkMesh':
   m=(path/'checkMesh.log').read_text()
   if 'Mesh OK.' not in m or not re.search(r'Number of regions:\s+1\b',m) or not re.search(r'motorBike\s+[1-9]',m):raise ValueError('checkMesh')
