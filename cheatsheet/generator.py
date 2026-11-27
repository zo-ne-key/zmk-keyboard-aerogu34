#!/usr/bin/env python3
"""Generate a simple Aerogu34 HTML keymap sheet."""
import json, re, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
KEYMAP=ROOT/'config/aerogu34.keymap'; LAYOUT=ROOT/'config/aerogu34.json'; OUT=ROOT/'cheatsheet'/'index.html'
ARGS={'kp':1,'mt':2,'lt':2,'bt':2,'mkp':1,'mo':1,'tog':1,'to':1,'trans':0,'studio_unlock':0,'bootloader':0,'reset':0,'sys_reset':0}
def display(raw):
    s=raw.replace('&','').replace('_',' ').strip()
    if s in ('trans','transparent'): return '▽\n透過'
    if s.startswith('kp '): return s[3:]
    if s.startswith('mt '): return 'MT\n'+s[3:]
    if s.startswith('lt '): return 'LT\n'+s[3:]
    if s.startswith('bt '): return 'BT\n'+s[3:]
    if s.startswith('mkp '): return 'Mouse\n'+s[4:]
    return s

def parse_row(row):
    toks=row.split(); cells=[]; i=0
    while i<len(toks):
        t=toks[i]
        if not t.startswith('&'):
            cells.append({'raw':t,'label':t}); i+=1; continue
        beh=t[1:]; n=ARGS.get(beh,0); args=toks[i+1:i+1+n]; i+=1+n
        raw=('&'+beh+' '+' '.join(args)).strip()
        cells.append({'raw':raw,'label':display(raw)})
    return cells

def extract(src):
    km=src[src.find('keymap {'):]; layers=[]
    pat=r'([A-Za-z0-9_]+)\s*\{\s*display-name\s*=\s*"([^"]+)"\s*;\s*bindings\s*=\s*<([\s\S]*?)>\s*;'
    for m in re.finditer(pat,km):
        name,disp,body=m.groups(); cells=[]
        for line in body.splitlines():
            line=line.strip()
            if line: cells.extend(parse_row(line))
        layers.append({'name':name,'display':disp,'cells':cells})
    return layers

def main():
    src=KEYMAP.read_text(encoding='utf8'); layout=json.loads(LAYOUT.read_text(encoding='utf8'))['layouts']['Aerogu34']['layout']; layers=extract(src)
    if not layers: raise SystemExit('解析対象レイヤーが見つかりません')
    for layer in layers:
        if len(layer['cells'])!=len(layout): raise SystemExit(f"{layer['display']}: {len(layer['cells'])}キーを抽出、レイアウト期待値{len(layout)}。誤生成防止のため停止")
    data=json.dumps({'layout':layout,'layers':layers},ensure_ascii=False)
    html='''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aerogu34 Keymap</title><style>body{font-family:system-ui,sans-serif;margin:16px;color:#222;background:#f6f6f6}h1{font-size:22px}.toolbar{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}.board{position:relative;width:850px;height:270px}.key{position:absolute;width:58px;height:54px;transform:translate(-50%,-50%);border:1px solid #999;border-radius:8px;box-sizing:border-box;display:flex;align-items:center;justify-content:center;text-align:center;white-space:pre-line;font-size:12px;padding:2px;background:#e4e4e9;color:#222}.key.special{background:#b7d4ef}.key.tap{background:#f4d3a4}.key.transparent{opacity:.5}.wrap{overflow:auto;border:1px solid #bbb;border-radius:12px;padding:12px;background:white}.layer{margin:18px 0}button{padding:8px 12px;border-radius:8px;cursor:pointer}</style></head><body><h1>Aerogu34 キーマップ</h1><p>キーをクリックすると全レイヤーでの同じ位置の割り当てを比較できます。</p><div class="toolbar" id="toolbar"></div><div id="sheets"></div><script>const DATA=__DATA__;const toolbar=document.getElementById('toolbar'),sheets=document.getElementById('sheets');function render(){toolbar.innerHTML='';sheets.innerHTML='';DATA.layers.forEach((l,idx)=>{let b=document.createElement('button');b.textContent=l.display;b.onclick=()=>{document.querySelectorAll('.layer').forEach(x=>x.hidden=true);document.getElementById('layer'+idx).hidden=false};toolbar.appendChild(b)});let all=document.createElement('button');all.textContent='全レイヤー';all.onclick=()=>document.querySelectorAll('.layer').forEach(x=>x.hidden=false);toolbar.appendChild(all);DATA.layers.forEach((l,idx)=>{let sec=document.createElement('section');sec.className='layer';sec.id='layer'+idx;let h=document.createElement('h2');h.textContent=l.display;sec.appendChild(h);let wrap=document.createElement('div');wrap.className='wrap';let board=document.createElement('div');board.className='board';DATA.layout.forEach((p,i)=>{let c=l.cells[i]||{label:'?'};let k=document.createElement('div');k.className='key';if(c.raw.includes('&mt')||c.raw.includes('&lt'))k.classList.add('tap');if(c.raw.includes('trans'))k.classList.add('transparent');if(c.raw.includes('&bt')||c.raw.includes('&mkp')||c.raw.includes('bootloader')||c.raw.includes('studio_unlock'))k.classList.add('special');k.style.left=((p.x+0.5)*64)+'px';k.style.top=((p.y+0.5)*64)+'px';k.textContent=c.label;k.title=c.raw;k.onclick=()=>alert('キー位置 '+i+'\n'+DATA.layers.map(x=>x.display+': '+(x.cells[i]?.raw||'')).join('\n'));board.appendChild(k)});wrap.appendChild(board);sec.appendChild(wrap);sheets.appendChild(sec)});}render();</script></body></html>'''.replace('__DATA__',data)
    OUT.write_text(html,encoding='utf8'); print('Generated',OUT)
if __name__=='__main__': main()
