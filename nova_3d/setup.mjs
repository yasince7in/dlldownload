import {mkdir,copyFile} from 'node:fs/promises';
await mkdir('vendor',{recursive:true});
for(const name of ['three.module.js','three.core.js']) {
 try {await copyFile('node_modules/three/build/'+name,'vendor/'+name)} catch(e){if(name!=='three.core.js'||e.code!=='ENOENT')throw e}
}
await copyFile('node_modules/three/LICENSE','vendor/LICENSE');

import {cp,writeFile} from 'node:fs/promises';
await cp('node_modules/three/examples/jsm','vendor/addons',{recursive:true});
