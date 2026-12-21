# -*- coding: utf-8 -*-
import asyncio, json
from playwright.async_api import async_playwright
F = '/home/user/Doubao/chats/38460479976583170/道副本游戏/万象世界_v43.html'
JS = r"""() => {
  const scene = __dao.hero.parent;
  const out = {rain:{}, school:{}};
  out.rain.stats = window.__bakeRainStats ? JSON.stringify(window.__bakeRainStats).slice(0,300) : null;
  out.rain.done = window.__bakeRainDone;
  // 顶层各组：网格数、被排除的原因计数
  function diag(root){
    const r = {n:0, kids:0, transp:0, matType:0, attrs:0, groups:0, morph:0, order:0, ud:0, notMesh:0, ok:0};
    root.traverse(o=>{ if(o===root) return;
      if (o.isLight||o.isPoints||o.isSprite||o.isLine){ r.notMesh++; return; }
      if (!o.isMesh){ return; }
      r.n++;
      if (o.children && o.children.length){ r.kids++; return; }
      const m=o.material; if(!m||Array.isArray(m)||!(m.isMeshStandardMaterial||m.isMeshBasicMaterial)){ r.matType++; return; }
      if (m.transparent || m.opacity<1){ r.transp++; return; }
      if (o.renderOrder){ r.order++; return; }
      const ud=o.userData||{}; if (ud.shimmer||ud.wave||ud.noBake||ud.dynamic){ r.ud++; return; }
      const g=o.geometry; if(!g||!g.attributes.position||!g.attributes.normal){ r.notMesh++; return; }
      if (g.morphAttributes&&g.morphAttributes.position&&g.morphAttributes.position.length){ r.morph++; return; }
      if (g.groups&&g.groups.length){ r.groups++; return; }
      for (const k in g.attributes){ if(k!=='position'&&k!=='normal'&&k!=='uv'){ r.attrs++; return; } }
      if (m.map && !g.attributes.uv){ r.attrs++; return; }
      r.ok++;
    });
    return r;
  }
  const busy={}; function mb(o){ if(o&&o.isObject3D) o.traverse(c=>busy[c.id]=1); } function ma(x){ if(!x) return; if(x.isObject3D){mb(x);return;} if(typeof x==='object'){ for(const k in x){ if(x[k]&&x[k].isObject3D) mb(x[k]); } } } mb(__dao.hero); mb(__dao.sprite); mb(__dao.mountSprite); mb(__dao.shadow); __dao.monsters.forEach(m=>ma(m)); (__dao.shards||[]).forEach(mb); try{ ma(__dao.Life.zombies(0)); }catch(e){} try{ for(const k in __dao.Props._groups) mb(__dao.Props._groups[k]); }catch(e){} try{ mb(__dao.Story.npcs); mb(__dao.Story.relics); }catch(e){} try{ mb(__dao.Skills.projs); }catch(e){} out.rain.top = scene.children.filter(c=>c.isGroup&&c.visible).map(c=>{ const d=diag(c); let bz=0; c.traverse(x=>{ if(busy[x.id]) bz++; }); return {id:c.id, busy:bz, ...d}; }).filter(x=>x.n>=8||x.busy>8);
  __dao.World.setZone('school');
  const inf = __dao.World.info(8);
  out.school.rootId = inf.root ? inf.root.id : null; out.school.n = inf.root ? diag(inf.root) : null;
  return out;
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        await pg.goto('file://' + F, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(2500)
        r = await pg.evaluate(JS)
        print(json.dumps(r, ensure_ascii=False, indent=1)[:3000])
        await b.close()
asyncio.run(main())
