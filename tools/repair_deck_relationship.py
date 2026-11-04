from pathlib import Path
import zipfile
import posixpath
import xml.etree.ElementTree as E
root=Path(__file__).resolve().parents[1]/'output/presentations'
with zipfile.ZipFile('C:/Users/adity/Downloads/VAWT_design_proposal_fixed_envelope.pptx') as z, zipfile.ZipFile(root/'VAWT_parameters_20261102/source_compatible.pptx','w',zipfile.ZIP_DEFLATED) as o:
    for n in z.namelist():
        b=z.read(n)
        if n.endswith('.rels'):
            r=E.fromstring(b)
            for rel in r:
                t=rel.get('Target','')
                if t.startswith('/'):
                    base=posixpath.dirname(posixpath.dirname(n))
                    rel.set('Target',posixpath.relpath(t.lstrip('/'),base or '.'))
            b=E.tostring(r,encoding='utf-8',xml_declaration=True)
        o.writestr(n,b)
