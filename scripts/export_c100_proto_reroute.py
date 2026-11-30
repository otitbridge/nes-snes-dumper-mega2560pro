"""Show only FC PPU A13, including the three segments adjusted for PROTO1."""
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as p

ROOT = Path(__file__).resolve().parents[1]
NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)

def el(parent, tag, **attrs):
    return ET.SubElement(parent, '{%s}%s' % (NS, tag), {k.replace('_', '-'): str(v) for k, v in attrs.items()})

def text(parent, x, y, caption, size=2):
    el(parent, 'text', x=x, y=y, font_size=size).text = caption

def mm(v):
    return p.ToMM(v.x), p.ToMM(v.y)

def main():
    b = p.LoadBoard(str(ROOT / 'hardware/fc_sfc/fc_sfc_dumper.kicad_pcb'))
    svg = ET.Element('{%s}svg' % NS, {'viewBox': '0 0 166 130', 'width': '1328', 'height': '1040', 'font-family': 'Hiragino Sans, sans-serif', 'fill': '#203541'})
    el(svg, 'title').text = 'PROTO1追加に伴うFC PPU A13配線の調整'
    el(svg, 'rect', width=166, height=130, fill='white')
    text(svg, 5, 6, '調整した配線：/FC_PPU_A13（U1.D11 → J3.56）', 3.3)
    text(svg, 5, 11, '実PCBから抽出 ／ 部品面から見た向き ／ 他ネットの配線は非表示')
    g = el(svg, 'g', transform='translate(5 16)')
    el(g, 'rect', width=100, height=100, fill='#f6faf7', stroke='#456', stroke_width=.2)
    for f in b.GetFootprints():
        for a in f.Pads():
            x,y=mm(a.GetPosition())
            el(g, 'circle', cx=x, cy=y, r=p.ToMM(a.GetSize().x)/2, fill='#c9d4d0' if f.GetReference() != 'PROTO1' else '#c7ab77')
    for x,y,w,h,name in [(8.35,10.35,83.3,9.3,'J3 FC'),(2,25.5,96,9,'J1 SFC')]:
        el(g,'rect',x=x,y=y,width=w,height=h,fill='none',stroke='#a3b3ac',stroke_width=.15)
        text(g,x+2,y+h/2,name,2)
    text(g,8,65,'U1 MEGA',2)
    tracks=[t for t in b.GetTracks() if t.GetNetname()=='/FC_PPU_A13']
    changed=[]
    for t in tracks:
        if isinstance(t,p.PCB_VIA):
            x,y=mm(t.GetPosition())
            el(g,'circle',cx=x,cy=y,r=p.ToMM(t.GetWidth(p.F_Cu))/2,fill='#253c47')
            continue
        x,y=mm(t.GetStart()); xx,yy=mm(t.GetEnd())
        moved=abs(y-88.79)<1e-5 or abs(yy-88.79)<1e-5
        if moved: changed.append(t)
        el(g,'line',x1=x,y1=y,x2=xx,y2=yy,stroke='#e66c17' if moved else ('#b7354b' if t.GetLayer()==p.F_Cu else '#256ab0'),stroke_width=p.ToMM(t.GetWidth()),stroke_linecap='round')
    assert len(changed)==3
    for f in b.GetFootprints():
        for a in f.Pads():
            if a.GetNetname()!='/FC_PPU_A13': continue
            x,y=mm(a.GetPosition())
            el(g,'circle',cx=x,cy=y,r=.95,fill='none',stroke='#162b3a',stroke_width=.22)
            text(g,x-2,y-2,f.GetReference()+'.'+a.GetNumber(),1.8)
    text(g,42,95,'PROTO1：独立120穴',2.2)
    text(svg,111,20,'橙：変更した3区間（B.Cu）',2.3)
    text(svg,111,25,'青：同ネットの裏面配線')
    text(svg,111,30,'赤：同ネットの表面配線')
    text(svg,111,39,'下辺の水平区間を上へ0.085mm移動')
    text(svg,111,44,'中心 y=88.875 → 88.790mm')
    text(svg,111,49,'両端の斜め配線も追従させています。')
    text(svg,111,58,'拡大：水平配線と最上段ランド',2.2)
    detail=el(svg,'g',transform='translate(111 61) scale(12.5) translate(-49 -88.3)')
    el(detail,'rect',x=49,y=88.3,width=4,height=2.8,fill='#f6faf7')
    for x in (50.1,52.64):
        el(detail,'circle',cx=x,cy=90,r=.9,fill='#c7ab77')
        el(detail,'circle',cx=x,cy=90,r=.4,fill='white')
    el(detail,'line',x1=49,y1=88.79,x2=53,y2=88.79,stroke='#e66c17',stroke_width=.2)
    el(detail,'line',x1=49,y1=88.875,x2=53,y2=88.875,stroke='#673a91',stroke_width=.025,stroke_dasharray='.10 .07')
    text(svg,111,101,'紫破線：変更前の配線中心')
    text(svg,111,106,'配線幅0.20mm ／ ランド径1.80mm')
    text(svg,111,111,'変更後の配線端～ランド端：0.21mm')
    text(svg,5,123,'基板100×100mm。対象はFC PPU A13の1ネットのみ。PCB自体の変更は行わず、現行配線を可視化。',2)
    ET.indent(svg)
    (ROOT/'hardware/layout/c100_proto_reroute.svg').write_text(ET.tostring(svg,encoding='unicode')+'\n')

if __name__=='__main__':
    main()
