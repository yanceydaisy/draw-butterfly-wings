"""Ochre swallowtail study. The silhouettes and markings are specific to this plate."""
from math import atan2, sin
from random import Random
from PIL import ImageChops

FORE = ('M3 10C30-41 114-112 206-144C231-152 254-157 277-161'
        'Q284-163 281-154C273-134 255-116 248-97Q244-85 235-76'
        'Q232-63 222-55Q219-42 209-37Q205-22 193-17Q186-6 173-4'
        'C126 5 65-2 6 15Z')
HIND = ('M5 12C46 1 109 0 152 9Q192 17 207 42Q219 58 214 73'
        'Q219 87 208 95Q213 110 201 116Q202 129 188 133'
        'Q188 147 173 148Q166 167 146 196Q134 220 129 222'
        'Q125 220 135 192Q143 163 143 154Q129 162 119 154'
        'Q105 162 94 150Q77 154 65 140Q52 139 47 121Q27 110 18 84Q6 56 5 12Z')
FORE_RIBS = [(278,-156),(259,-119),(243,-88),(228,-64),(212,-41),(193,-19),(169,-4),(127,0)]
HIND_RIBS = [(207,45),(213,74),(206,96),(194,116),(176,139),(147,152),(122,152),(94,148),(62,132)]
FORE_EDGE = ([(151,-119,17),(240,-86,9),(206,-35,10)], [(249,-101,2.4,2.6),(220,-54,3.1,3.4),(184,-11,2.5,2.8)])
HIND_EDGE = ([(200,114,8),(169,151,11),(94,150,7)], [(205,99,2.2,2.9),(183,138,2.8,3.8),(116,155,1.8,2.6)])
IVORY = [(44,34,34),(78,61,48),(128,107,76),(177,151,98),(211,190,138),(240,226,177),(253,246,216)]
VERSO = [(48,39,40),(72,60,55),(104,88,72),(150,130,102),(188,166,130),(215,194,154),(238,226,194)]
STRIPES = [
    'M38-52Q66-50 86-24Q78-49 85-85Z',
    'M85-91C112-88 138-66 149-41Q139-75 140-113Z',
    'M138-122C166-117 182-104 193-82Q188-106 197-143Z',
    'M201-147Q223-142 231-128Q230-143 241-157Z']
FORE_BORDER = 'M291-174C273-135 243-109 225-89S196-45 167-22Q133-5 87 1C131-3 154 1 177-3L250-65 290-152Z'
HIND_BORDER = 'M155 10Q229 38 199 82Q186 117 162 128Q132 148 99 136Q70 130 51 111L57 162 118 192 145 236 234 151 244 48 207 15Z'

def crescent(engine, x, y, length, height, angle, ink):
    shape = f'M{-length/2} 0Q0 {-height} {length/2} 0Q0 {-height*.33} {-length/2} {height*.22}Z'
    return f'<g transform="translate({x} {y}) rotate({angle})">{engine.path(shape,ink)}</g>'

def membrane_art(engine, fore, back):
    rng = Random(823 + 11*fore + 37*back)
    ink = '#584643' if back else '#242127'
    art = [engine.satin_field(fore, False, VERSO if back else IVORY)]
    if fore:
        art += [engine.path(s,ink) for s in STRIPES]
        art.append(engine.path(FORE_BORDER,ink))
        for x,y,l,h,a in [(263,-137,17,5,-49),(247,-109,16,5,-52),(233,-85,14,5,-52),(217,-62,15,5,-51),(199,-39,15,5,-41),(178,-18,16,4,-30)]:
            art.append(crescent(engine,x,y,l,h,a,'#eee0aa'))
    else:
        art.append(engine.path(HIND_BORDER,ink))
        art.append(engine.path('M25 16Q72 41 81 64Q73 29 61 11Z',ink))
        art.append(engine.path('M65 6Q114 22 139 56Q123 24 114 8Z',ink,extra='opacity=".82"'))
        spots=[(202,62,15,6,76),(201,86,16,7,98),(192,105,14,6,116),
               (179,122,14,6,132),(161,136,16,6,143),(139,144,15,6,164),(111,145,12,6,188)]
        for x,y,l,h,a in spots:
            art.append(crescent(engine,x,y,l,h,a,'#c6af87' if back else '#738a94'))
            art.append(crescent(engine,x+3,y+5,l*.84,h*.78,a,'#edce97'))
        for x,y,rx,ry in [(80,135,8,5),(100,146,4,2.5)]:
            art.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" transform="rotate(27 {x} {y})" fill="#b46143"/>')
    ribs=FORE_RIBS if fore else HIND_RIBS
    for j,(x,y) in enumerate(ribs):
        sx,sy=(88,-45) if fore and j<4 else (7,12)
        mx,my=(sx+x)*.56,(sy+y)*.48-9
        art.append(engine.path(f'M{sx} {sy}Q{mx} {my} {x} {y}Q{mx+3} {my+5} {sx} {sy}Z','#635448',extra='opacity=".27"'))
        d=f'M{sx} {sy}Q{mx} {my} {x} {y}'
        art.append(engine.path(d,stroke='#f6e5b3',width=1.12,extra='opacity=".58"'))
        art.append(engine.path(d,stroke='#534541',width=.51))
    if fore:
        art.append(engine.path('M4 7Q44-33 87-45L111-46Q104-30 91-24Q63-11 6 12',stroke=ink,width=.94))
    art.append(engine.scales(rng,(0,-195,308,225),2,['#efe2b6','#88745e','#5c504a','#b49367'],lambda x,y: atan2(y-5,x)+.12*sin(x/24),.24 if back else .21))
    art.append(engine.scale_marks(fore,False,('#47392f','#bbaa84','#faf1ce')))
    return engine.raster((-6,-200,320,430),''.join(art))

def make_swallowtail(engine, output):
    for back in (False, True):
        fore_flat = membrane_art(engine,True,back)
        hind_flat = membrane_art(engine,False,back)
        for left in ((True,) if back else (False,True)):
            hind, zh = engine.shape_membrane(engine.wing_margin(hind_flat,HIND,False,left,back,HIND_EDGE),False,left,False)
            fore, zf = engine.shape_membrane(engine.wing_margin(fore_flat,FORE,True,left,back,FORE_EDGE),True,left,False)
            contact = engine.projected_shadow(fore,zf,left,receiver_height=9)
            contact.putalpha(ImageChops.multiply(contact.getchannel('A'),hind.getchannel('A')))
            if not back:
                shadow=engine.projected_shadow(hind,zh,left)
                shadow.alpha_composite(engine.projected_shadow(fore,zf,left))
                shadow.save(output/('shadow-left.webp' if left else 'shadow-right.webp'),lossless=True,method=6)
            hind.alpha_composite(contact)
            hind.alpha_composite(fore)
            name='ventral' if back else 'dorsal-left' if left else 'dorsal'
            hind.save(output/(name+'.webp'),quality=96,method=6)
