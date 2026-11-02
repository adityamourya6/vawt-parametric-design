"""Station-wise thickness and descriptive rate correlations; no population inference."""
from analyze_iges_baseline import *
import verify_section_shape_variation as sec
from scipy.stats import pearsonr, spearmanr
from functools import lru_cache
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SPEC=json.loads((OUT/'blade_nurbs_baseline.json').read_text())['surfaces']
@lru_cache(maxsize=30000)
def vcurve(sid,u):
    d=SPEC[str(sid)];w=np.array(d['weights']);p=np.array(d['control_points_mm'])
    homogeneous=np.concatenate([p*w[:,:,None],w[:,:,None]],axis=2)
    c=BSpline(d['knots_u'],homogeneous,d['degree_u'],axis=0)(u)
    return BSpline(d['knots_v'],c,d['degree_v'],axis=0)
def fast_surface(sid,u,v):
    d=SPEC[str(sid)]
    assert d['source_transform_id']==0
    p=vcurve(sid,float(u))(v)
    return p[:3]/p[3]
sec.surface=fast_surface

def write_csv(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    # Verify accelerated evaluator against the independently used tensor implementation.
    err=max(np.linalg.norm(fast_surface(sid,u,v)-sec.G.nurbs_surface(sid,u=[u],vv=[v])[0][0,0]) for sid,us in [(101,[0,.2,sec.SPLIT]),(63,[sec.SPLIT,.7,1])] for u in us for v in [.13,.53,.91])
    assert err<1e-8,err
    span=list(csv.DictReader((OUT/'blade_sections_101_stations.csv').open()))[:101]
    rows=[]
    for mode in [False,True]:
        for percent in range(0,101,5):
            s=percent/100;f=span[percent]
            r={'plane':'local_midpoint_normal' if mode else 'shaft_normal','height_percent':percent,'height_mm':410*s,'status':'complete','thickness_mm':None,'chord_mm':None,'thickness_chord_ratio':None,'pitch_proxy_deg':float(f['pitch_proxy_deg']),'midpoint_radius_mm':float(f['midpoint_radius_mm']),'max_plane_error_mm':None}
            v=sec.brentq(lambda v:sec.midpoint(v)[1]-410*s,0,1) if 0<s<1 else 1-s
            h=1e-4;va=max(0,v-h);vb=min(1,v+h);vm=(va+vb)/2
            d1=(sec.midpoint(vb)-sec.midpoint(va))/(vb-va)
            d2=(sec.midpoint(vb)-2*sec.midpoint(vm)+sec.midpoint(va))/((vb-va)/2)**2
            r['midpoint_curvature_per_mm']=float(np.linalg.norm(np.cross(d1,d2))/np.linalg.norm(d1)**3)
            try:
                p,q,c,pe=sec.section(s,mode,n=1001)
                t=sec.thickness(q,c)
                r.update(thickness_mm=t,chord_mm=c,thickness_chord_ratio=t/c,max_plane_error_mm=pe)
            except ValueError as ex:
                r['status']='incomplete_side_surface_cut_at_end'
                r['error']=str(ex)
            rows.append(r)
        print('Finished',rows[-1]['plane'],flush=True)
    for r in rows:r.setdefault('error','')
    write_csv('thickness_every_5_percent.csv',rows)
    rates=[]
    for mode in ['shaft_normal','local_midpoint_normal']:
        rr=[r for r in rows if r['plane']==mode]
        for a,b in zip(rr,rr[1:]):
            if a['status']!='complete' or b['status']!='complete':continue
            dz=b['height_mm']-a['height_mm'];dt=b['thickness_mm']-a['thickness_mm']
            rates.append({'plane':mode,'from_percent':a['height_percent'],'to_percent':b['height_percent'],'mid_percent':(a['height_percent']+b['height_percent'])/2,'delta_thickness_mm':dt,'thickness_rate_mm_per_mm_height':dt/dz,'chord_rate_mm_per_mm_height':(b['chord_mm']-a['chord_mm'])/dz,'pitch_rate_deg_per_mm_height':(b['pitch_proxy_deg']-a['pitch_proxy_deg'])/dz,'radius_rate_mm_per_mm_height':(b['midpoint_radius_mm']-a['midpoint_radius_mm'])/dz,'mean_curvature_per_mm':(a['midpoint_curvature_per_mm']+b['midpoint_curvature_per_mm'])/2,'mean_chord_mm':(a['chord_mm']+b['chord_mm'])/2,'mean_pitch_proxy_deg':(a['pitch_proxy_deg']+b['pitch_proxy_deg'])/2})
    write_csv('thickness_5_percent_rates.csv',rates)
    correlations=[];fits=[]
    for mode in ['shaft_normal','local_midpoint_normal']:
        rr=[r for r in rows if r['plane']==mode and r['status']=='complete'];dr=[r for r in rates if r['plane']==mode]
        for target,predictors,data in [('thickness_mm',['height_percent','chord_mm','pitch_proxy_deg','midpoint_radius_mm','midpoint_curvature_per_mm'],rr),('thickness_rate_mm_per_mm_height',['mid_percent','chord_rate_mm_per_mm_height','pitch_rate_deg_per_mm_height','radius_rate_mm_per_mm_height','mean_curvature_per_mm'],dr)]:
            for pred in predictors:
                x=np.array([r[pred] for r in data]);y=np.array([r[target] for r in data]);correlations.append({'plane':mode,'target':target,'predictor':pred,'n':len(data),'pearson_r':float(pearsonr(x,y).statistic),'spearman_rho':float(spearmanr(x,y).statistic)})
        x=np.array([r['height_percent']/100 for r in rr]);y=np.array([r['thickness_mm'] for r in rr])
        for degree in range(1,6):
            c=np.polyfit(x,y,degree);pred=np.polyval(c,x);cv=[]
            for i in range(len(x)):
                use=np.arange(len(x))!=i;ci=np.polyfit(x[use],y[use],degree);cv.append(np.polyval(ci,x[i])-y[i])
            fits.append({'plane':mode,'polynomial_degree':degree,'r_squared':float(1-np.sum((y-pred)**2)/np.sum((y-y.mean())**2)),'train_rmse_mm':float(np.sqrt(np.mean((y-pred)**2))),'leave_one_station_out_rmse_mm':float(np.sqrt(np.mean(np.array(cv)**2))),'coefficients_descending_in_s':c.tolist()})
    write_csv('thickness_correlations.csv',correlations)
    result={'evaluator_agreement_mm':float(err),'station_rows':rows,'correlations':correlations,'polynomial_fits':fits,'interpretation':'Descriptive correlations along one deterministic CAD blade. Adjacent stations are dependent. No p-values, causal claim, new-design generalization or optimum is inferred. Rates are per axial reference height, not per local arc length. Local cuts missing at ends are not extrapolated.'}
    (OUT/'thickness_5_percent_analysis.json').write_text(json.dumps(result,indent=2))
    fig,axs=plt.subplots(3,1,figsize=(11,10),sharex=True)
    for mode,label,color in [('shaft_normal','Perpendicular to shaft','#2768a6'),('local_midpoint_normal','Perpendicular to local midpoint path','#b36a21')]:
        rr=[r for r in rows if r['plane']==mode and r['status']=='complete'];dr=[r for r in rates if r['plane']==mode]
        axs[0].plot([r['height_percent'] for r in rr],[r['thickness_mm'] for r in rr],'-o',label=label,color=color,markersize=4)
        axs[1].plot([r['mid_percent'] for r in dr],[r['delta_thickness_mm'] for r in dr],'-o',color=color,markersize=4)
        axs[2].plot([r['height_percent'] for r in rr],[100*r['thickness_chord_ratio'] for r in rr],'-o',color=color,markersize=4)
    for ax in axs:ax.grid(alpha=.25);ax.set_xticks(range(0,101,5))
    axs[0].set_ylabel('Maximum section thickness (mm)');axs[0].legend()
    axs[1].set_ylabel('Thickness change per 5% (mm)');axs[1].axhline(0,color='black',lw=.7)
    axs[2].set(ylabel='Geometric thickness / chord (%)',xlabel='Reference height along blade (%)')
    fig.suptitle('Thickness sampled every 5% of the 410 mm blade height')
    fig.tight_layout();fig.savefig(OUT/'thickness_every_5_percent.png',dpi=160)
    print(json.dumps({'local_stations':[{k:r[k] for k in ['height_percent','status','thickness_mm']} for r in rows if r['plane']=='local_midpoint_normal'],'correlations':correlations,'fits':fits},indent=2))
if __name__=='__main__':main()
