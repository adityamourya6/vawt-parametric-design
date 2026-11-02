import fs from 'node:fs/promises';
import path from 'node:path';
import { FileBlob, PresentationFile } from 'file:///C:/Users/adity/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
const root='C:/Projects/vertical axis windmill cad generator/output/presentations/VAWT_academic_12_ppt169_20261101';
const exports=await fs.readdir(path.join(root,'exports'));
const input=exports.filter(f=>f.endsWith('.pptx') && !f.startsWith('~')).sort().at(-1);
const p=await PresentationFile.importPptx(await FileBlob.load(path.join(root,'exports',input)));
await fs.mkdir(path.join(root,'validation','rendered'),{recursive:true});
console.log('Imported PPTX:',input,'slides:',p.slides.items.length);
for(let i=0;i<p.slides.items.length;i++) {
 const slide=p.slides.items[i];
 const png=await p.export({slide,format:'png',scale:1});
 await fs.writeFile(path.join(root,'validation','rendered',`slide_${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await png.arrayBuffer()));
 console.log('Rendered slide',i+1);
}

