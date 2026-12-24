import asyncio, json
from playwright.async_api import async_playwright
D='/home/user/Doubao/chats/38460479976583170/道副本游戏/万象世界_v50.html'
JS=r"""() => {
  const T=THREE, out={};
  ['deer','rabbit','ox','sheep','chicken','dog','dragon'].forEach(function(k){
    const rig=__dao.Life._build[k](); rig.root.updateMatrixWorld(true);
    const b=new T.Box3().setFromObject(rig.root), sz=b.getSize(new T.Vector3());
    let meshes=0, tris=0; const mats=new Set(), maps=new Set(); let env=0, eyes=0;
    rig.root.traverse(function(o){ if(o.isMesh){ meshes++; const g=o.geometry; tris += (g.index? g.index.count : g.attributes.position.count)/3;
      const m=o.material; if(m){ mats.add(m.uuid); if(m.map) maps.add(m.map.uuid); if(m.envMap) env++; if(m.color && m.color.getHex()===0xf7f5ee) eyes++; } } });
    out[k]={h:+sz.y.toFixed(2), len:+sz.z.toFixed(2), wid:+sz.x.toFixed(2), minY:+b.min.y.toFixed(3), meshes, tris:Math.round(tris), mats:mats.size, maps:maps.size, envMats:env, eyeWhites:eyes,
      keys:Object.keys(rig).filter(x=>x!=='root'&&x!=='kind').join(',')};
  });
  return out;
}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/local/bin/chromium',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1280,'height':800})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('file://'+D, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length>=5', timeout=120000)
        await pg.wait_for_timeout(1200)
        r=await pg.evaluate(JS)
        for k,v in r.items(): print(k, json.dumps(v, ensure_ascii=False))
        RZ = r"""async (z) => {
          const out=[];
          function snap(){ const a=[]; const scene=__dao.hero.parent; scene.traverse(function(o){ if(o.userData && o.userData.anKind){ let m=0,t=0,s=0; o.traverse(function(c){ if(c.isMesh){ m++; const g=c.geometry; t+=(g.index?g.index.count:g.attributes.position.count)/3; } if(c.isGroup||c.isObject3D){ s += c.rotation.x*1.1 + c.rotation.z*1.3 + c.position.y*7.7 + c.rotation.y*0.7; } }); a.push({k:o.userData.anKind, m:m, t:Math.round(t), s:s}); } }); return a; }
          return snap;
        }"""
        print('errs', len(errs), errs[:2])
        await b.close()
asyncio.run(main())
