"""Compare original extraction with a fresh export of the rebuilt native copy."""
from analyze_iges_baseline import IGES, OUT
import hashlib, json

def fingerprint(p):
    return {'path':str(p), 'bytes':p.stat().st_size,
            'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}

def main():
    old=OUT/'rotor_exact.igs'
    fresh=OUT/'source_sketches/rotor_recheck.igs'
    a,b=IGES(old),IGES(fresh)
    blades=[63,101,751,789,887,925]
    rows=[]
    for sid in blades:
        ea,eb=a.e[sid],b.e[sid]
        same=ea==eb
        rows.append({'surface_id':sid,'all_parsed_entity_fields_identical':same,
                     'parameter_count':len(ea['values'])})
    same_entities=[k for k in a.e if k in b.e and a.e[k]==b.e[k]]
    result={'old_export':fingerprint(old),'fresh_export':fingerprint(fresh),
            'old_entity_count':len(a.e),'fresh_entity_count':len(b.e),
            'identical_parsed_entities':len(same_entities),'blade_surfaces':rows,
            'blade_geometry_matches':all(r['all_parsed_entity_fields_identical'] for r in rows),
            'scope':'Verifies exported surface definition (knots, weights, control points, domains and transforms). Does not establish that the loft is the intended aerodynamic design.'}
    (OUT/'source_sketches/rebuilt_rotor_verification.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
    assert result['blade_geometry_matches']

if __name__=='__main__':main()
