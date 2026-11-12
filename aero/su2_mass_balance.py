"""Conservative trapezoidal mass-flux audit on a closed 2D far-field boundary."""
import json
from pathlib import Path
import numpy as np
from aero.su2_wall_probe import read_surface


def read_edges(path):
    tokens=Path(path).read_text().split();i=tokens.index('CELLS');count=int(tokens[i+1]);i+=3;edges=[]
    for _ in range(count):
        n=int(tokens[i]);i+=1
        if n!=2:raise ValueError('Expected two-node boundary line cells')
        edges.append(list(map(int,tokens[i:i+2])));i+=2
    return np.asarray(edges,dtype=int)


def boundary_flux(points,edges,momentum):
    points=np.asarray(points,dtype=float);momentum=np.asarray(momentum,dtype=float);edges=np.asarray(edges)
    if points.ndim!=2 or points.shape[1] not in (2,3) or momentum.shape!=points.shape or not np.all(np.isfinite([points,momentum])):
        raise ValueError('Matching finite point and momentum vectors required')
    if points.shape[1]==3 and (np.ptp(points[:,2])>1e-10 or np.max(np.abs(momentum[:,2]))>1e-10):
        raise ValueError('Only planar 2D flow is supported')
    if edges.ndim!=2 or edges.shape[1]!=2 or not np.issubdtype(edges.dtype,np.integer) or np.any(edges<0) or np.any(edges>=len(points)):
        raise ValueError('Invalid boundary connectivity')
    adjacent=[[] for _ in points]
    for a,b in edges:
        if a==b:raise ValueError('Degenerate boundary edge')
        adjacent[a].append(int(b));adjacent[b].append(int(a))
    if any(len(neighbors)!=2 for neighbors in adjacent):raise ValueError('Boundary must be a closed ring')
    order=[0];previous=-1;current=0
    while True:
        following=next(n for n in adjacent[current] if n!=previous)
        if following==0:break
        if following in order:raise ValueError('Repeated node in boundary ring')
        order.append(following);previous,current=current,following
    if len(order)!=len(points):raise ValueError('Disconnected boundary rings')
    p=points[order,:2];q=np.roll(p,-1,axis=0);m=momentum[order,:2]
    area=.5*np.sum(p[:,0]*q[:,1]-p[:,1]*q[:,0])
    if abs(area)<1e-12:raise ValueError('Degenerate boundary area')
    delta=q-p
    normal_area=np.sign(area)*np.column_stack([delta[:,1],-delta[:,0]])
    flux=np.sum(.5*(m+np.roll(m,-1,axis=0))*normal_area,axis=1)
    incoming=float(-sum(flux[flux<0]));outgoing=float(sum(flux[flux>0]))
    scale=.5*(incoming+outgoing)
    if scale<=0:raise ValueError('Nonzero throughflow required')
    return {'inflow_in_input_momentum_units':incoming,'outflow_in_input_momentum_units':outgoing,
        'signed_net_outflow_in_input_momentum_units':outgoing-incoming,
        'relative_mass_imbalance':abs(outgoing-incoming)/scale,
        'normalization':'abs(out-in) / (0.5*(in+out)); common nondimensional scale cancels',
        'boundary_nodes':len(points),'mass_balance_accepted':False,'aerodynamic_validated':False}


def analyze(folder):
    folder=Path(folder);path=folder/'surface_flow.vtk';points,fields=read_surface(path)
    result=boundary_flux(points,read_edges(path),fields['Momentum'])
    result['scope']='Farfield-only closed-boundary diagnostic; checkpoint plus one steady update, no converged-flow acceptance'
    (folder/'mass_balance.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':
    import sys
    print(json.dumps(analyze(sys.argv[1]),indent=2))
