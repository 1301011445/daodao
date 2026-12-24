import asyncio, io
from playwright.async_api import async_playwright
src=io.open('/home/user/道/游戏/灵兽重构_v50_20261222/_studio_v50.py',encoding='utf-8').read()
JS=src.split('JS = r"""')[1].split('"""\nasync def main')[0]
D='/home/user/Doubao/chats/38460479976583170/道副本游戏/万象世界_v50.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/local/bin/chromium',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1280,'height':800})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:200]+' || '+(getattr(e,'stack','') or '')[:800]))
        await pg.goto('file://'+D, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length>=5', timeout=120000)
        await pg.wait_for_timeout(1000)
        await pg.evaluate(JS+';0')
        print(await pg.evaluate("() => { try { __studioInit(); return 'init ok'; } catch(e){ return 'init err '+e; } }"))
        r=await pg.evaluate("() => { try { return __studioPose('deer','side'); } catch(e){ return String(e)+' '+e.stack; } }")
        print('pose', r)
        await pg.wait_for_timeout(500)
        d=await pg.evaluate("""() => { var S=window.__studio, g=S.grp; var m=0,t=0; g.traverse(function(o){ if(o.isMesh){ m++; t+=o.geometry.attributes.position.count; } });
          return {n:g.children.length, meshes:m, verts:t, cam:S.cam.position.toArray().map(v=>+v.toFixed(2)), bg:S.sc.background.getHex(), errs:0}; }""")
        print('dbg', d)
        await pg.screenshot(path='/home/user/道/游戏/灵兽重构_v50_20261222/view/dbg.png')
        bb=await pg.evaluate("() => { var T=THREE, b=new T.Box3().setFromObject(window.__studio.grp); return [b.min.toArray().map(v=>+v.toFixed(2)), b.max.toArray().map(v=>+v.toFixed(2))]; }")
        print('bbox', bb)
        cyc=await pg.evaluate("""() => { var seen=new Set(), dup=[]; var root=window.__studio.grp;
          function walk(o, path, d){ if (d>60){ dup.push(path+' DEPTH'); return; } if (seen.has(o)){ dup.push(path+' REPEAT'); return; } seen.add(o); var ch=o.children||[]; for (var i=0;i<ch.length;i++){ walk(ch[i], path+'/'+(ch[i].name||ch[i].type)+i, d+1); } }
          var r=window.__studio.grp.children[0]; walk(r,'root0',0);
          var p=r; var chain=[]; while(p && chain.length<8){ chain.push(p.type+':'+Object.keys(p).filter(k=>k==='parent').length); p=p.parent; }
          return {seen:seen.size, dup:dup.slice(0,5), chain:chain.length}; }""")
        print('cyc', cyc)
        t=await pg.evaluate("""() => { var S=window.__studio, out={};
          try { S.grp.updateMatrixWorld(true); out.grp='ok'; } catch(e){ out.grp=String(e)+' @ '+String(e.stack).split('\\n').slice(0,3).join('|'); }
          try { var me=S.grp.children[0]; me.updateMatrixWorld(true); out.root='ok'; } catch(e){ out.root=String(e.stack).split('\\n').slice(0,3).join('|'); }
          var r=S.r; out.info = r.info && r.info.render ? JSON.parse(JSON.stringify(r.info.render)) : null; out.mem = r.info && r.info.memory ? r.info.memory : null;
          out.camParent = S.cam.parent ? S.cam.parent.type : null; out.camOk = S.cam.isCamera;
          return out; }""")
        print('test', t)
        m=await pg.evaluate("""() => { var S=window.__studio; S.r.render = function(){}; return 'stopped'; }""")
        await pg.wait_for_timeout(300)
        m2=await pg.evaluate("""() => { var S=window.__studio, out={}; try { S.orig(S.sc, S.cam); out.r='ok'; } catch(e){ out.r=String(e)+' :: '+String(e.stack).split('\\n').slice(0,8).join('|'); }
          out.info=JSON.parse(JSON.stringify(S.r.info.render)); return out; }""")
        print('manual', m2)
        print('errs', errs[:4])
        await b.close()
asyncio.run(main())
