"""Bounded QBlade ASCII polar/graph readers for independent code comparisons."""
from pathlib import Path
import numpy as np
from aero.polars import PolarUnavailable


def read_graph(path):
    """Return all exported x/y pairs, preserving END-terminated short curves."""
    lines=Path(path).read_text().splitlines()
    if len(lines)<4:raise ValueError('Incomplete QBlade graph export')
    labels=lines[2].split('\t')
    if len(labels)%2:raise ValueError('Expected paired graph columns')
    curves=[[] for _ in range(len(labels)//2)]
    ended=[False]*len(curves)
    for line in lines[3:]:
        cells=line.split()
        if len(cells)!=len(labels):raise ValueError('Malformed graph row')
        for j,curve in enumerate(curves):
            pair=cells[2*j:2*j+2]
            if pair==['END','END']:ended[j]=True;continue
            if ended[j] or 'END' in pair:raise ValueError('Data after END or partial pair')
            values=list(map(float,pair))
            if not np.all(np.isfinite(values)):raise ValueError('Nonfinite graph data')
            curve.append(values)
    return {'labels':labels,'curve_labels':lines[1].split('\t'),
        'curves':[np.asarray(c,dtype=float) for c in curves]}


class QBladePolar:
    """Read exported multi-Re tables. Interpolation choice is explicit.

    Using identical tables does not establish identical solver interpolation.
    Both linear-Re and log-Re are available for a documented sensitivity check.
    """
    def __init__(self,path,re_interpolation='linear'):
        if re_interpolation not in ['linear','log']:raise ValueError('Unknown Re interpolation')
        self.path=Path(path);self.re_interpolation=re_interpolation
        lines=self.path.read_text().splitlines()
        re_line=next(line for line in lines if line.strip().startswith('REYNOLDS'))
        numbers=[]
        for token in re_line.split()[1:]:
            try:numbers.append(float(token))
            except ValueError:break
        self.reynolds=np.array(numbers)
        decomposed=next(line for line in lines if 'ISDECOMPOSED' in line).split()[0].lower()=='true'
        self.stride=6 if decomposed else 3
        table=[]
        for line in lines:
            tokens=line.split()
            try:values=list(map(float,tokens))
            except ValueError:continue
            if values:table.append(values)
        self.table=np.array(table)
        if len(numbers)<1 or np.any(np.diff(self.reynolds)<=0) or np.any(self.reynolds<=0):raise ValueError('Invalid Reynolds grid')
        if self.table.ndim!=2 or self.table.shape[1]!=1+self.stride*len(numbers) or not np.all(np.isfinite(self.table)) or np.any(np.diff(self.table[:,0])<=0):raise ValueError('Invalid polar grid')
        if np.any(self.table[:,2::self.stride]<0):raise ValueError('Negative drag in source polar')

    def lookup(self,alpha_deg,reynolds):
        if not np.all(np.isfinite([alpha_deg,reynolds])):raise PolarUnavailable('Nonfinite polar query')
        if not self.table[0,0]<=alpha_deg<=self.table[-1,0] or not self.reynolds[0]<=reynolds<=self.reynolds[-1]:raise PolarUnavailable('Query outside QBlade reference table')
        coordinate=np.log(self.reynolds) if self.re_interpolation=='log' else self.reynolds
        query=np.log(reynolds) if self.re_interpolation=='log' else reynolds
        result={}
        for k,key in enumerate(['cl','cd','cm']):
            values=[np.interp(alpha_deg,self.table[:,0],self.table[:,1+j*self.stride+k]) for j in range(len(self.reynolds))]
            result[key]=float(np.interp(query,coordinate,values))
        return result
