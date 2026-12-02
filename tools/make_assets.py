"""Render app icons and the social preview image (og.png) into static/.
Needs: playwright + fonts from npm (@fontsource/shippori-mincho, @fontsource/cormorant-garamond) in /tmp/cdn.
"""
import asyncio, json, pathlib
from playwright.async_api import async_playwright
ROOT=pathlib.Path(__file__).resolve().parent.parent
F="/tmp/cdn/node_modules/@fontsource"
FACES=f"""@font-face{{font-family:SM;src:url(file://{F}/shippori-mincho/files/shippori-mincho-japanese-400-normal.woff2)}}
@font-face{{font-family:CG;src:url(file://{F}/cormorant-garamond/files/cormorant-garamond-latin-500-normal.woff2)}}
@font-face{{font-family:CGI;src:url(file://{F}/cormorant-garamond/files/cormorant-garamond-latin-400-italic.woff2)}}"""
def icon(size,pad=0,radius=0):
    inner=size-2*pad
    return f"<html><head><style>{FACES}body{{margin:0;background:#b7282e}}</style></head><body><div style='width:{size}px;height:{size}px;background:#b7282e;display:grid;place-items:center;border-radius:{radius}px'><span style='font-family:SM;color:#fff7ea;font-size:{int(inner*0.62)}px;line-height:1'>色</span></div></body></html>"
def og():
    cols=[c["hex"] for c in json.loads((ROOT/"docs/colors.json").read_text())][::3]
    strip="".join(f"<span style='flex:1;background:{h}'></span>" for h in cols)
    return f"""<html><head><style>{FACES}body{{margin:0}}</style></head><body><div style='width:1200px;height:630px;background:#f3efe6;position:relative;font-family:CG;color:#1f1c1a'>
<div style='position:absolute;left:80px;top:110px;font-size:170px;letter-spacing:.12em;line-height:1'>IRO</div>
<div style='position:absolute;left:84px;top:300px;font-family:CGI;font-size:52px;color:#5d5750'>The Traditional Colors of Japan</div>
<div style='position:absolute;left:86px;top:390px;font-family:Arial;font-size:26px;color:#5d5750'>143 colors · names, dyes, pigments and stories · by mono Japan</div>
<div style='position:absolute;right:90px;top:80px;font-family:SM;writing-mode:vertical-rl;font-size:58px;letter-spacing:.3em;color:#5d5750'>日本の伝統色</div>
<div style='position:absolute;left:80px;right:80px;bottom:70px;height:26px;display:flex'>{strip}</div></div></body></html>"""
async def shot(b,html,w,h,out):
    p=await b.new_page(viewport={"width":w,"height":h}); await p.set_content(html); await p.wait_for_timeout(500)
    await p.evaluate("document.fonts.ready"); await p.screenshot(path=str(out),clip={"x":0,"y":0,"width":w,"height":h}); await p.close()
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); S=ROOT/"static"
        await shot(b,icon(192),192,192,S/"icons/icon-192.png")
        await shot(b,icon(512),512,512,S/"icons/icon-512.png")
        await shot(b,icon(512,pad=80),512,512,S/"icons/maskable-512.png")
        await shot(b,icon(180),180,180,S/"icons/apple-touch-icon.png")
        await shot(b,icon(64),64,64,S/"icons/favicon-64.png")
        await shot(b,og(),1200,630,S/"og.png")
        await b.close()
asyncio.run(main()); print("assets done")
