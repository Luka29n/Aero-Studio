import numpy as np, vtk
from vtk.util.numpy_support import vtk_to_numpy as arr
from pathlib import Path
import math,sys,struct
def rot(axis,angle):
 a=math.radians(angle);c=math.cos(a);s=math.sin(a)
 M=np.eye(3);i=(axis+1)%3;j=(axis+2)%3
 M[i,i]=M[j,j]=c;M[i,j]=-s;M[j,i]=s
 return M
def matrices(cfg,angle):
 d=dict(cfg);d[cfg['axis']]=angle
 X=lambda a:rot(0,a)
 Y=lambda a:rot(1,a)
 Z=lambda a:rot(2,a)
 part=Z(d['yaw'])@Y(d['pitch']-d['tilt'])@X(d['roll'])
 v=Z(d['wz'])@Y(d['wy'])@X(d['wx'])@Z(d['az'])@Y(-d['el'])@np.array([1.,0.,0.])
 a=math.atan2(v[1],v[0]) if np.hypot(*v[:2])>1e-9 else math.radians(d['az'])
 w=np.array([-math.sin(a),math.cos(a),0])
 wind=np.array([v,w,np.cross(v,w)])
 return wind@part@Y(d['offset']),{'wind':np.eye(3),'world':wind.T,'body':part.T@wind.T}[d['basis']]
def geometry(file):
 reader=vtk.vtkSTLReader();reader.SetFileName(str(file));reader.Update()
 poly=reader.GetOutput()
 if not 4<=poly.GetNumberOfCells()<=200000:raise ValueError('geometry')
 edges=vtk.vtkFeatureEdges();edges.SetInputData(poly);edges.FeatureEdgesOff();edges.ManifoldEdgesOff();edges.Update()
 if edges.GetOutput().GetNumberOfCells():raise ValueError('open')
 p=arr(poly.GetPoints().GetData()).astype(float)
 if not np.isfinite(p).all():raise ValueError('geometry')
 pts=p[arr(poly.GetPolys().GetConnectivityArray()).reshape(-1,3)]
 return pts-(p.max(0)+p.min(0))/2
def stl(pts):
 f=np.zeros(len(pts),dtype=[('n','<f4',3),('p','<f4',(3,3)),('tag','<u2')])
 n=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
 lens=np.linalg.norm(n,axis=1)
 if np.min(lens)<=0:raise ValueError('geometry')
 f['n']=n/lens[:,None];f['p']=pts
 return bytes(80)+struct.pack('<I',len(pts))+f.tobytes()
def section(folder,scale):
 reader=vtk.vtkOpenFOAMReader();reader.SetFileName(str(folder/'drone.foam'));reader.UpdateInformation()
 reader.SetDecomposePolyhedra(True)
 reader.SetTimeValue(reader.GetTimeValues().GetRange()[1]);reader.Update()
 mesh=reader.GetOutput().GetBlock(0)
 grid=vtk.vtkImageData();grid.SetDimensions(241,141,1);grid.SetSpacing(.006*scale,.006*scale,1);grid.SetOrigin(-.56*scale,-.42*scale,0)
 transform=vtk.vtkTransform();transform.RotateX(90)
 filt=vtk.vtkTransformFilter();filt.SetInputData(grid);filt.SetTransform(transform)
 probe=vtk.vtkProbeFilter();probe.SetCellLocatorPrototype(vtk.vtkStaticCellLocator());probe.SetInputConnection(filt.GetOutputPort());probe.SetSourceData(mesh);probe.Update()
 pd=probe.GetOutput().GetPointData()
 u=arr(pd.GetArray('U')).copy();u[arr(pd.GetArray('vtkValidPointMask'))==0]=np.nan
 assert np.isfinite(u).any()
 return u.astype('<f4').tobytes()
