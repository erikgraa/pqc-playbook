"""List page text that has no Norwegian translation yet.

Serve the repo root first (python3 -m http.server 8765), then:
  pip install playwright && playwright install chromium
  python3 scripts/i18n/find_missing.py missing.json [--chrome /usr/bin/google-chrome]

It opens the page in Norwegian, clicks through modes, tabs, filters, the risk
presets, the timeline and the checklist, and writes every untranslated text block
as the exact key to add to i18n/nb.json. Brand and product names show up too:
leave those out, they are meant to stay as they are.
"""
import asyncio,json,sys
from playwright.async_api import async_playwright
U='http://localhost:8765/index.html?lang=nb'
CHROME=sys.argv[sys.argv.index('--chrome')+1] if '--chrome' in sys.argv else None
async def tryc(pg,sel,**k):
  try: await pg.click(sel,timeout=1500,**k); await pg.wait_for_timeout(40)
  except Exception as e: pass
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(**({'executable_path':CHROME} if CHROME else {}))
    errs=[]
    pg=await b.new_page(viewport={'width':1400,'height':900}); pg.set_default_timeout(2000)
    pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(U); await pg.wait_for_timeout(1500)
    for m in ['strict','transition']: await tryc(pg,f'#modeSeg button[data-m={m}]')
    for i in range(13): await tryc(pg,'#clist input[data-i="%d"]'%i,force=True)
    for i in range(13): await tryc(pg,'#clist input[data-i="%d"]'%i,force=True)
    await pg.fill('#vsearch','zzzz'); await pg.wait_for_timeout(100); await pg.fill('#vsearch','')
    for s in ['ok','partial','planned','']: await tryc(pg,f'#vstatus button[data-s="{s}"]')
    for k in ['sig','kem','cert']: await tryc(pg,f'#sizeSeg button[data-k={k}]')
    n=await pg.eval_on_selector_all('#presets .chip','e=>e.length')
    for i in range(n): await tryc(pg,f'#presets .chip >> nth={i}')
    n=await pg.eval_on_selector_all('.tl-dot,#tl button','e=>e.length')
    for i in range(min(n,30)): await tryc(pg,f'.tl-dot >> nth={i}',force=True)
    await pg.wait_for_timeout(500)
    miss=await pg.evaluate('[...window.__I18N_MISS]')
    json.dump(miss,open(sys.argv[1],'w'),ensure_ascii=False,indent=0)
    print(len(miss),'missing; errors:',errs or 'none')
    await b.close()
asyncio.run(main())
