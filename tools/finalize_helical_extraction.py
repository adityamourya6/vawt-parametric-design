from analyze_iges_baseline import *
import hashlib

def main():
    g=IGES(OUT/'assembly_exact.igs');instances=[]
    (OUT/'assembly_iges_entities.json').write_text(json.dumps({'units':'mm','entities':g.e},indent=2))
    for eid,e in g.e.items():
        if e['type']==408:
            definition=g.e[int(e['values'][1])]['values']
            matrix=np.array(g.e[e['transform']]['values'][1:13]).reshape(3,4)
            instances.append({'instance_id':eid,'component':definition[2].split('H',1)[1],'face_count':int(definition[3]),'rotation':matrix[:,:3].tolist(),'translation_mm':matrix[:,3].tolist(),'instance_scale':e['values'][5]})
    rotor,base=instances
    relative_y=rotor['translation_mm'][1]-base['translation_mm'][1]
    assembly={'instances':instances,'rotor_origin_above_base_origin_mm':relative_y,'blade_bottom_above_base_boss_top_mm':relative_y-45,'shaft_lower_end_above_base_origin_mm':relative_y-150,'assembly_axial_height_mm':relative_y+410,'rotor_azimuth_rotation_about_Y_deg':math.degrees(math.atan2(rotor['rotation'][0][2],rotor['rotation'][0][0])),'note':'Placement extracted from IGES instances after the assembly automatically rebuilt in memory on opening. Native assembly was not saved. Rotor azimuth is a free assembly degree of freedom.'}
    (OUT/'assembly_placement.json').write_text(json.dumps(assembly,indent=2))
    print(json.dumps(assembly,indent=2))
    # Decode NURBS into named arrays for a future generator, keeping exact source definitions.
    gp=IGES(OUT/'rotor_exact.igs');surfaces={}
    for sid in [63,101,751,789,887,925]:
        e=gp.e[sid];v=e['values'];k1,k2,m1,m2=map(int,v[1:5]);i=10
        ku=v[i:i+k1+m1+2];i+=k1+m1+2;kv=v[i:i+k2+m2+2];i+=k2+m2+2
        count=(k1+1)*(k2+1);weights=np.array(v[i:i+count]).reshape(k2+1,k1+1).T;i+=count
        cp=np.array(v[i:i+3*count]).reshape(k2+1,k1+1,3).transpose(1,0,2);i+=3*count
        surfaces[str(sid)]={'degree_u':m1,'degree_v':m2,'knots_u':ku,'knots_v':kv,'weights':weights.tolist(),'control_points_mm':cp.tolist(),'parameter_bounds':v[i:i+4],'source_transform_id':e['transform']}
    spec={'units':'mm','axis':'Y','blade_span_y_mm':[0,410],'construction_helix':{'radius_mm':125,'pitch_mm_per_turn':1200,'height_mm':410,'starting_angle_deg':15,'sweep_magnitude_deg':123,'clockwise':True,'reverse_direction':True},'loft':{'feature':'Loft2','ordered_profiles':['Sketch4','Sketch7','Sketch9'],'guide_curve':'Helix/Spiral1','start_constraint':'None','end_constraint':'None','guide_influence':'To Next Guide','merge_tangent_faces':True,'close_loft':False,'merge_result':False},'blade_surface_pairs':[[63,101],[751,789],[887,925]],'surfaces':surfaces,'section_frame_convention':'Planes perpendicular to rotor Y axis; chord proxy connects the joins of the two side patches. This is not an identified airfoil chord or a section perpendicular to the local helical span.','source_iges_sha256':hashlib.sha256((OUT/'rotor_exact.igs').read_bytes()).hexdigest()}
    (OUT/'blade_nurbs_baseline.json').write_text(json.dumps(spec,indent=2))
    # Arm face groups are explicitly retained so boundaries, positions and attachments can be revisited.
    arms=[]
    for index,ids in enumerate([[163,189,207,229],[255,281,299,321],[347,373,391,413],[439,465,483,505],[531,557,575,597],[623,649,667,689]],1):
        p=np.concatenate([gp.curve(c,601) for f in ids for c in gp.boundary_curves(f)])
        center=(p.min(0)+p.max(0))/2
        arms.append({'arm':index,'source_faces':ids,'bounds_min_mm':p.min(0).tolist(),'bounds_max_mm':p.max(0).tolist(),'axial_extent_mm':float(np.ptp(p[:,1])),'bounding_center_y_mm':center[1],'sampled_radius_min_mm':float(np.linalg.norm(p[:,[0,2]],axis=1).min()),'sampled_radius_max_mm':float(np.linalg.norm(p[:,[0,2]],axis=1).max()),'note':'Sampled boundary bounds; not nominal sketch dimensions or a certified connection overlap measurement.'})
    (OUT/'support_arm_measurements.json').write_text(json.dumps(arms,indent=2))
    fingerprints=json.loads((OUT/'source_cad_fingerprints.json').read_text())
    comparison={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==r['sha256'] for p,r in fingerprints.items() if not Path(p).name.startswith('~$')}
    (OUT/'native_files_final_check.json').write_text(json.dumps({'unchanged_since_mid_extraction_fingerprint':comparison},indent=2))
if __name__=='__main__':main()
