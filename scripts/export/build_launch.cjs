// Run from the project root with Node.js, sharp and a Python with reportlab/pypdf/pypdfium2/Pillow.
const fs = require('node:fs');
const {join,dirname} = require('node:path');
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {createHash} = require('node:crypto');
const sharp = require('sharp');

const root = join(__dirname, '../..');
const src = join(root,'web/launch');
const proof = process.argv.includes('--proof');
const dst = join(root, proof ? 'web/dist/review' : 'web/dist');
const stage = join(root,proof ? 'tmp/launch-proof' : 'tmp/launch');
const final = join(root,'renders/final');
const preview = join(root,'renders/previews');
const media = join(stage,'images/campaign');
const sha = path => createHash('sha256').update(fs.readFileSync(path)).digest('hex');
const studio = sha(join(root,'blender/scenes/danskbot_studio_v6_7_1.blend'));
const scene = sha(join(root,'blender/scenes/danskbot_inside_v6_7_1.blend'));
function verified(file) {
  const info=JSON.parse(fs.readFileSync(file.replace(/\.[^.]+$/,'.json')));
  assert.equal(sha(file),info.sha256,file);
  if (info.base) assert.equal(info.base,studio);
  return info;
}
function campaign(name) {
  if (proof && !fs.existsSync(join(final,'campaign',name+'.json'))) return join(preview,'campaign',name+'.png');
  return join(final,'campaign',name+'.png');
}
async function build() {
  for (const dir of ['campaign','inside','v67']) fs.mkdirSync(join(stage,'images',dir),{recursive:true});
  for (const file of ['frames.js','gesture.js','greeting.js','app.js','style.css','index.html','flag.svg']) fs.copyFileSync(join(src,file),join(stage,file));
  execFileSync(process.execPath,['--check',join(stage,'app.js')]);
  execFileSync(process.execPath,['--check',join(stage,'greeting.js')]);
  for(const name of ['frames.js','gesture.js'])execFileSync(process.execPath,['--check',join(stage,name)]);
  const html=fs.readFileSync(join(stage,'index.html'),'utf8');
  for (const hash of html.matchAll(/href="#([^"]+)"/g)) assert(html.includes('id="'+hash[1]+'"'),hash[1]);
  const views=new Set(['profile','face',...Array.from(html.matchAll(/data-(?:view|photo)="([^"]+)"/g),m=>m[1])]);
  views.delete('board');
  for (const view of views) {
    const path=join(preview,'v6_7_1','danskbot_v6_7_'+view+'.png');
    const info=verified(path);
    assert.equal(info.view,view);
    await sharp(path).jpeg({quality:94, chromaSubsampling:'4:4:4'}).toFile(join(stage,'images/v67',view+'.jpg'));
  }
  let camera;
  for (const [i,name] of ['shell','xray','board'].entries()) {
    const path=join(final,'inside','danskbot_'+name+'.png');
    const info=verified(path);
    assert.equal(info.state,name);
    assert.equal(info.scene,scene);
    assert.equal(info.frame,i+1);
    assert.equal(info.samples,96);
    const {width,height,depth}=await sharp(path).metadata();
    assert.deepEqual([width,height,depth],[1500,1800,'ushort']);
    camera ??= [info.matrix,info.lens];
    assert.deepEqual([info.matrix,info.lens],camera);
    await sharp(path).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toFile(join(stage,'images/inside',name+'.jpg'));
  }
  const main=campaign('launch'),home=campaign('home');
  for (const [file,x,y] of [[main,2048,2048],[home,2560,1440]]) {
    verified(file);
    const meta=await sharp(file).metadata();
    if (!proof) assert.deepEqual([meta.width,meta.height,meta.depth],[x,y,'ushort']);
  }
  for(const [w,name] of [[2048,'launch'],[900,'small']]) {
    await sharp(main).resize({width:w,withoutEnlargement:true}).webp({quality:94,alphaQuality:98}).toFile(join(media,name+'.webp'));
  }
  for(const [w,name] of [[2560,'home'],[1280,'room']]) {
    await sharp(home).resize({width:w,withoutEnlargement:true}).jpeg({quality:93}).toFile(join(media,name+'.jpg'));
  }
  const frame=i=>'orbit-'+String(i).padStart(2,'0');
  fs.mkdirSync(join(media,'compact'),{recursive:true});
  const hashes=new Set();
  for(let i=0;i<45;i++) {
    let source=join(final,'campaign',frame(i)+'.webp');
    if(proof && !fs.existsSync(source.replace(/\.webp$/, '.json'))) source=join(preview,'campaign',frame(Math.round(i/22)*22)+'.webp');
    const info=verified(source);
    if (!proof) {
      assert.equal(info.frame,i+1);
      assert(!hashes.has(info.sha256),'Duplicated orbit frame '+i);
      hashes.add(info.sha256);
      const degrees=Math.atan2(info.matrix[0][3],-info.matrix[1][3])*180/Math.PI;
      assert(Math.abs(degrees-(-6+96*i/44))<.001,'Unexpected angle in '+source);
      const meta=await sharp(source).metadata();
      assert.deepEqual([meta.width,meta.height],[960,960]);
    }
    fs.copyFileSync(source,join(media,frame(i)+'.webp'));
    await sharp(source).resize({width:640,withoutEnlargement:true})
      .webp({quality:92}).toFile(join(media,'compact',frame(i)+'.webp'));
  }
  const launch=sha(join(root,'blender/scenes/danskbot_campaign_launch.blend'));
  for (const [dir,stem,first,count,checks,x,y] of [
    ['greeting','hello-',1,49,[1,16,27,38,49],1200,1200],
    ['cooling','slide-',0,29,[0,14,28],825,450]
  ]) {
    const greeting=dir==='greeting';
    const target=join(stage,'images',dir);
    fs.mkdirSync(greeting ? join(target,'compact') : target,{recursive:true});
    const names=i=>stem+String(i).padStart(2,'0');
    for(let i=first;i<first+count;i++) {
      const dest=join(target,names(i)+'.webp');
      let path=join(final,dir,names(i)+'.webp');
      if (proof && !fs.existsSync(join(final,dir,names(i)+'.json'))) {
        const closest=checks.reduce((a,b)=>Math.abs(a-i)<Math.abs(b-i)?a:b);
        path=join(preview,dir,names(closest)+'.png');
        await sharp(path).webp({quality:93}).toFile(dest);
      } else {
        const info=verified(path);
        assert.equal(info.source,greeting ? launch : scene);
        assert.equal(info.frame,i-first+1);
        assert(!hashes.has(info.sha256),path);
        hashes.add(info.sha256);
        const meta=await sharp(path).metadata();
        assert.deepEqual([meta.width,meta.height],[x,y]);
        if (greeting) {
          assert(meta.hasAlpha);
          if(i===49) assert(Math.abs(info.yaw-31.9)<.01);
          if(i===38) assert(Math.abs(info.pitch-7.2)<.01);
        } else {
          assert.deepEqual([info.matrix,info.lens],camera);
          if(i===28) assert(Math.abs(info.offset[0]+.186)<.00001);
        }
        fs.copyFileSync(path,dest);
      }
      if(greeting) await sharp(dest).resize({width:680,withoutEnlargement:true})
        .webp({quality:94,alphaQuality:98}).toFile(join(target,'compact',names(i)+'.webp'));
    }
  }
  for(const name of ['shell','light','hand']) {
    const source=name==='hand' ? join(proof ? preview : final,'dance_textile','hand.png') : join(proof ? preview : final,'surfaces',name+'.png');
    const info=verified(source);
    assert.equal(info.source,studio);
    const meta=await sharp(source).metadata();
    if(!proof)assert.deepEqual([meta.width,meta.height,meta.depth],name==='hand'?[1500,1200,'ushort']:[1700,1360,'ushort']);
    const dir=join(stage,'images/surfaces');
    fs.mkdirSync(dir,{recursive:true});
    await sharp(source).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toFile(join(dir,name+'.jpg'));
  }
  fs.rmSync(join(stage,'images/gesture'),{recursive:true,force:true});
  const wave=join(stage,'images/dance');
  fs.mkdirSync(join(wave,'compact'),{recursive:true});
  let waveCamera;
  for(let i=1;i<=49;i++) {
    const name='dance-'+String(i).padStart(2,'0');
    let source=join(final,'dance_textile',name+'.webp');
    const target=join(wave,name+'.webp');
    if(proof && !fs.existsSync(source.replace(/\.webp$/,'.json'))) {
      const available=[1,13,25,37,49];
      const close=available.reduce((a,b)=>Math.abs(i-a)<Math.abs(i-b)?a:b);
      source=join(preview,'dance_textile','dance-'+String(close).padStart(2,'0')+'.png');
      await sharp(source).webp({quality:95}).toFile(target);
    } else {
      const info=verified(source);
      assert.equal(info.source,studio);
      assert.equal(info.frame,i);
      waveCamera??=info.matrix;
      assert.deepEqual(info.matrix,waveCamera);

      const meta=await sharp(source).metadata();
      assert.deepEqual([meta.width,meta.height],[960,1200]);
      fs.copyFileSync(source,target);
    }
    await sharp(target).resize({width:600,withoutEnlargement:true}).webp({quality:94})
      .toFile(join(wave,'compact',name+'.webp'));
  }
  const front=join(stage,'guide-cover.jpg');
  await sharp(main).flatten({background:'#efefed'}).jpeg({quality:96,chromaSubsampling:'4:4:4'}).toFile(front);
  execFileSync(process.env.PYTHON || 'python3',[join(__dirname,'guide.py'),stage,front],{stdio:'inherit'});
  for(const m of html.matchAll(/(?:src|href)="([^"#]+)"/g)) assert(fs.existsSync(join(stage,m[1])),m[1]);
  for (const match of html.matchAll(/srcset="([^"]+)"/g)) {
    for (const part of match[1].split(',')) {
      const [asset]=part.trim().split(' ');
      assert(fs.existsSync(join(stage,asset)),asset);
    }
  }
  function inventory(dir,prefix='') {
    return fs.readdirSync(dir,{withFileTypes:true}).flatMap(entry=>{
      const path=join(dir,entry.name),relative=prefix+entry.name;
      if(entry.isDirectory())return inventory(path,relative+'/');
      if(entry.name==='guide-cover.jpg' || entry.name==='site-manifest.json')return [];
      assert(!entry.isSymbolicLink(),'Unexpected symlink '+relative);
      return [{path:relative,sha256:sha(path),bytes:fs.statSync(path).size}];
    });
  }
  fs.writeFileSync(join(stage,'site-manifest.json'),JSON.stringify({version:1,files:inventory(stage)},null,2)+'\n');
  for (const name of ['images','flag.svg','danskbot-da.pdf','danskbot-en.pdf','style.css','frames.js','gesture.js','greeting.js','app.js','index.html','site-manifest.json']) {
    const target=join(dst,name);
    fs.mkdirSync(dirname(target),{recursive:true});
    if (name==='images') fs.cpSync(join(stage,name),target,{recursive:true});
    else {
      fs.copyFileSync(join(stage,name),target+'.new');
      fs.renameSync(target+'.new',target);
    }
  }
  console.log('Validated launch build', dst, proof ? 'PREVIEW ONLY' : 'HQ');
}
build().catch(error=>{console.error(error.message.slice(-500));process.exitCode=1;});



