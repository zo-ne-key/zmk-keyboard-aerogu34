#!/usr/bin/env python3
"""Generate a simple Aerogu34 HTML keymap sheet."""

import json, re, pathlib

ROOT=pathlib.Path(__file__).resolve().parents[1]
KEYMAP=ROOT/'config/aerogu34.keymap'; LAYOUT=ROOT/'config/aerogu34.json'; OUT=ROOT/'cheatsheet'/'index.html'
ARGS={'kp':1,'mt':2,'lt':2,'bt':2,'mkp':1,'mo':1,'tog':1,'to':1,'trans':0,'studio_unlock':0,'bootloader':0,'reset':0,'sys_reset':0}
NL=chr(10)

def display(raw):
    s=raw.replace('&','').replace('_',' ').strip()
    if s in ('trans','transparent'): return '▽'+NL+'透過'
    if s=='bootloader': return 'Boot'
    if s=='studio unlock': return 'Studio'+NL+'unlock'
    for long,short in (('LEFT SHIFT','LShift'),('RIGHT SHIFT','RShift'),('LEFT CONTROL','LCtrl'),('RIGHT CONTROL','RCtrl'),('LEFT WIN','LWin'),('LEFT GUI','LGui'),('RIGHT GUI','RGui'),('LEFT ALT','LAlt'),('RIGHT ALT','RAlt')):
        s=s.replace(long,short)
    if s.startswith('kp '):
        arg=s[3:]
        return {'BACKSPACE':'BKSP','ESCAPE':'Esc','DELETE':'Del'}.get(arg,arg)
    s=s.replace('BACKSPACE','BKSP')
    if s.startswith('mt '): return 'MT'+NL+s[3:]
    if s.startswith('lt '): return 'LT'+NL+s[3:]
    if s.startswith('bt '): return 'BT'+NL+s[3:]
    if s.startswith('mkp '): return 'Mouse'+NL+s[4:]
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

def tap_label(raw):
    toks=raw.split()
    if not toks: return '?'
    last=toks[-1]
    friendly={'COMMA':',','DOT':'.','SLASH':'/','SEMI':';','BACKSPACE':'Backspace','SPACE':'Space','TAB':'Tab','ENTER':'Enter','ESCAPE':'Esc'}
    return friendly.get(last,last.replace('_',' '))

def combo_label(raw):
    s=raw.strip()
    if s=='&bootloader': return 'ブートローダーモード'
    body=s[1:] if s.startswith('&') else s
    parts=body.split(None,1)
    beh=parts[0]; arg=parts[1].strip() if len(parts)>1 else ''
    if arg.startswith('NUMBER_'): return arg[len('NUMBER_'):]
    friendly={'MB1':'マウス左クリック','MB2':'マウス右クリック','BT_CLR':'Bluetoothクリア','LANG1':'かな (LANG1)','LANG2':'英数 (LANG2)','LEFT_BRACKET':'[','RIGHT_BRACKET':']','LS(N8)':'{','RS(N9)':'}','RS(NUMBER_1)':'!','LG(LS(S))':'スクリーンショット (Win+Shift+S)'}
    if arg in friendly: return friendly[arg]
    if beh=='kp': return arg.replace('_',' ')
    if beh=='mkp': return 'マウス '+arg
    if beh=='bt': return arg.replace('_',' ')
    return body.replace('_',' ')

def extract_combos(src,layers):
    pat=r'([A-Za-z0-9_]+)\s*\{\s*bindings\s*=\s*<([^>]*)>\s*;\s*key-positions\s*=\s*<([^>]*)>\s*;(?:\s*layers\s*=\s*<([^>]*)>\s*;)?'
    combos=[]; base=layers[0]['cells'] if layers else []
    for m in re.finditer(pat,src):
        name,binding,positions,layer_spec=m.groups()
        binding=binding.strip()
        pos=[int(x) for x in positions.split()]
        keys=[tap_label(base[p]['raw']) if 0<=p<len(base) else '?' for p in pos]
        combos.append({'name':name,'raw':binding,'label':combo_label(binding),'positions':pos,'keys':keys,'layers':[int(x) for x in layer_spec.split()] if layer_spec else []})
    return combos

def main():
    src=KEYMAP.read_text(encoding='utf8'); layout=json.loads(LAYOUT.read_text(encoding='utf8'))['layouts']['Aerogu34']['layout']; layers=extract(src)
    if not layers: raise SystemExit('解析対象レイヤーが見つかりません')
    for layer in layers:
        if len(layer['cells'])!=len(layout): raise SystemExit(f"{layer['display']}: {len(layer['cells'])}キーを抽出、レイアウト期待値{len(layout)}。誤生成防止のため停止")
    combos=extract_combos(src,layers)
    if not combos: raise SystemExit('コンボが見つかりません。誤生成防止のため停止')
    data=json.dumps({'layout':layout,'layers':layers,'combos':combos},ensure_ascii=False)
    html='''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aerogu34 Keymap</title><link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#101418"><link rel="apple-touch-icon" href="icon-180.png"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Aerogu34"><style>body{font-family:system-ui,sans-serif;margin:16px;color:#222;background:#f6f6f6}h1{font-size:22px;text-align:center}p{text-align:center}.toolbar{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0;justify-content:center}.board{position:relative;width:850px;height:270px;margin:0 auto}.key{position:absolute;width:58px;height:54px;transform:translate(-50%,-50%);border:1px solid #999;border-radius:8px;box-sizing:border-box;display:flex;align-items:center;justify-content:center;text-align:center;white-space:pre-line;font-size:12px;padding:2px;background:#e4e4e9;color:#222;overflow:hidden}.key.special{background:#b7d4ef}.key.tap{background:#f4d3a4}.key.transparent{opacity:.5}.key.combo-hl{outline:3px solid #e53935;background:#ffcdd2 !important;z-index:2}.wrap{overflow:auto;border:1px solid #bbb;border-radius:12px;padding:12px;background:white}.layer{margin:18px 0}.layer h2,#combos h2{text-align:center}button{padding:8px 12px;border-radius:8px;cursor:pointer}.combo-list{display:flex;flex-wrap:wrap;gap:8px;justify-content:center}.combo{text-align:left;background:#fff}.combo.active{background:#ffcdd2;border-color:#e53935}</style></head><body><h1>Aerogu34 キーマップ</h1><p>キーをクリックすると全レイヤーでの同じ位置の割り当てを比較できます。</p><div class="toolbar" id="toolbar"></div><div id="sheets"></div><div id="combos"></div><script>const DATA=__DATA__;const NL=String.fromCharCode(10);const toolbar=document.getElementById('toolbar'),sheets=document.getElementById('sheets'),combosEl=document.getElementById('combos');function render(){toolbar.innerHTML='';sheets.innerHTML='';combosEl.innerHTML='';DATA.layers.forEach((l,idx)=>{let b=document.createElement('button');b.textContent=l.display;b.onclick=()=>{document.querySelectorAll('.layer').forEach(x=>x.hidden=true);document.getElementById('layer'+idx).hidden=false};toolbar.appendChild(b)});let all=document.createElement('button');all.textContent='全レイヤー';all.onclick=()=>document.querySelectorAll('.layer').forEach(x=>x.hidden=false);toolbar.appendChild(all);DATA.layers.forEach((l,idx)=>{let sec=document.createElement('section');sec.className='layer';sec.id='layer'+idx;let h=document.createElement('h2');h.textContent=l.display;sec.appendChild(h);let wrap=document.createElement('div');wrap.className='wrap';let board=document.createElement('div');board.className='board';DATA.layout.forEach((p,i)=>{let c=l.cells[i]||{label:'?'};let k=document.createElement('div');k.className='key';k.dataset.pos=i;if(c.raw.includes('&mt')||c.raw.includes('&lt'))k.classList.add('tap');if(c.raw.includes('trans'))k.classList.add('transparent');if(c.raw.includes('&bt')||c.raw.includes('&mkp')||c.raw.includes('bootloader')||c.raw.includes('studio_unlock'))k.classList.add('special');k.style.left=((p.x+0.5)*64)+'px';k.style.top=((p.y+0.5)*64)+'px';k.textContent=c.label;let words=c.label.split(NL).flatMap(x=>x.split(' '));let mx=Math.max(...words.map(x=>x.length));if(words.length>=5||mx>10)k.style.fontSize='9px';else if(mx>7)k.style.fontSize='10.5px';k.title=c.raw;k.onclick=()=>alert('キー位置 '+i+NL+DATA.layers.map(x=>x.display+': '+(x.cells[i]?.raw||'')).join(NL));board.appendChild(k)});wrap.appendChild(board);sec.appendChild(wrap);sheets.appendChild(sec)});let ch=document.createElement('h2');ch.textContent='コンボ ('+DATA.combos.length+'件)';combosEl.appendChild(ch);let note=document.createElement('p');note.textContent='コンボをクリックすると、該当するキーが全レイヤー表示で赤くハイライトされます。キー名はDefaultレイヤーのタップ側です。';combosEl.appendChild(note);let list=document.createElement('div');list.className='combo-list';DATA.combos.forEach(c=>{let b=document.createElement('button');b.className='combo';let t=c.keys.join(' + ')+' → '+c.label;if(c.layers&&c.layers.length){t+=' ［'+c.layers.map(i=>DATA.layers[i]?DATA.layers[i].display:String(i)).join(', ')+'のみ］'}b.textContent=t;b.title=c.name+': '+c.raw;b.onclick=()=>{document.querySelectorAll('.key').forEach(x=>x.classList.remove('combo-hl'));document.querySelectorAll('.combo').forEach(x=>x.classList.remove('active'));b.classList.add('active');(c.positions||[]).forEach(p=>{document.querySelectorAll('.key[data-pos="'+p+'"]').forEach(x=>x.classList.add('combo-hl'))})};list.appendChild(b)});combosEl.appendChild(list);}render();if('serviceWorker' in navigator){navigator.serviceWorker.register('sw.js').catch(()=>{})}</script></body></html>'''.replace('__DATA__',data)
    OUT.write_text(html,encoding='utf8'); print('Generated',OUT,'combos:',len(combos))

if __name__=='__main__': main()
