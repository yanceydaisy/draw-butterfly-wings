"""Draw EXUVIA's engraved specimens at print resolution, then flatten individual moving layers."""
from pathlib import Path
from random import Random
from math import sin, cos, atan2, hypot, pi, sqrt
import subprocess
import tempfile
from PIL import Image, ImageChops, ImageDraw
import base64
import io
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path

OUT = None  # Set by the command line, so the installed assets stay reusable.
INK = '#242438'

def path(d, color='none', stroke='none', width=1, extra=''):
    return f'<path d="{d}" fill="{color}" stroke="{stroke}" stroke-width="{width}" {extra}/>'

def bundle(paths, color, opacity=1, width=None):
    data = ' '.join(paths)
    if width is None:
        return path(data, color, extra=f'opacity="{opacity}"')
    return path(data, stroke=color, width=width, extra=f'opacity="{opacity}" stroke-linecap="round"')

def grad(name, stops, x1='0%', y1='0%', x2='100%', y2='60%'):
    return f'<linearGradient id="{name}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">' + ''.join(f'<stop offset="{a}" stop-color="{c}"/>' for a,c in stops) + '</linearGradient>'

def raster(view, art, defs='', scale=3, matte=None):
    x,y,w,h = view
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{x} {y} {w} {h}"><defs>{defs}</defs>{art}</svg>'
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / 'proof.svg'
        source.write_text(svg)
        png = Path(tmp) / 'proof.png'
        subprocess.run(['inkscape',str(source),'--export-width',str(w*scale),'--export-filename',str(png)],check=True,capture_output=True)
        with Image.open(png) as exported:
            im = exported.convert('RGBA')
        if matte:
            mask_source = Path(tmp) / 'matte.svg'
            mask_png = Path(tmp) / 'matte.png'
            mask_source.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{x} {y} {w} {h}">{matte}</svg>')
            subprocess.run(['inkscape',str(mask_source),'--export-width',str(w*scale),'--export-filename',str(mask_png)],check=True,capture_output=True)
            with Image.open(mask_png) as mask:
                im.putalpha(ImageChops.multiply(im.getchannel('A'),mask.getchannel('A')))
        return im

def save(name, view, art, defs='', scale=3):
    raster(view, art, defs, scale).save(OUT / (name+'.webp'),quality=94,method=6)

def make_paper():
    """Raking light across cotton fibres and a few compressed ridges in the sheet."""
    rng = np.random.default_rng(907)
    h,w = 1624,1120
    y,x = np.mgrid[:h,:w].astype('f') / 1.4
    def pulp(rows, cols):
        knots = rng.normal(0,1,(rows,cols)).astype('f')
        return ndimage.zoom(knots,(h/rows,w/cols),order=3)[:h,:w]
    tooth = ndimage.gaussian_filter(rng.normal(size=(h,w)).astype('f'),(.87,1.26))
    relief = 3.7*pulp(230,118) + 2.2*pulp(46,54) + 5*tooth
    # A soft pressure crease loses definition along its length.
    for cy, tilt, length, amplitude in [(354,-.24,165,2.8),(880,.10,220,3.2),(1038,-.19,110,2.4)]:
        middle = 600 if cy==354 else 190
        axis = y-cy-(x-middle)*tilt-2.6*np.sin(x/38)
        relief += amplitude*np.exp(-(axis/2.8)**2-((x-middle)/length)**2)
    dy,dx = np.gradient(relief)
    value = 242.7-2.5*y/1160 + 1.9*pulp(15,12) + .40*relief + 3.9*dy + 2.1*dx
    value += rng.normal(0,1.15,(h,w))
    sheet = Image.fromarray(np.clip(value,0,255).astype('uint8'))
    fibers = ImageDraw.Draw(sheet)
    for _ in range(5500):
        px,py = rng.uniform(0,w),rng.uniform(0,h)
        length = rng.uniform(2,11)*1.4
        theta = rng.normal(-.4,.72)
        u,v = length*cos(theta),length*sin(theta)
        shade = round(rng.uniform(208,231) if rng.random()<.49 else rng.uniform(247,255))
        fibers.line([(px,py),(px+u*.44-v*.09,py+v*.44+u*.09),(px+u,py+v)], fill=shade)
    tone = np.asarray(sheet).astype('int16')
    Image.fromarray(np.clip(np.stack([tone+2,tone+1,tone-3],-1),0,255).astype('uint8')).save(OUT/'cotton.webp',quality=90,method=6)

def scales(rng, bounds, stride, colors, direction, alpha=.52):
    # A scale has a socket and a forked free edge. Stagger the rows like roof tiles.
    x0,y0,x1,y1 = bounds
    plates = [[] for _ in colors]
    for row,y in enumerate(range(y0,y1,stride)):
        for x in range(x0,x1,stride):
            px=x+(row%2)*stride*.5+rng.uniform(-1.2,1.2)
            py=y+rng.uniform(-1.2,1.2)
            angle=direction(px,py)+rng.uniform(-.22,.22)
            u,v=cos(angle),sin(angle)
            size=rng.uniform(1.8,4.8)
            width=rng.uniform(.38,.98)
            pts=[(0,0),(.70*size,-width),(size,-width*.65),(.83*size,0),(size,width*.72),(.7*size,width)]
            xy=[f'{px+a*u-b*v:.1f},{py+a*v+b*u:.1f}' for a,b in pts]
            plates[rng.randrange(len(colors))].append('M'+' '.join(xy)+'Z')
    return ''.join(bundle(group,color,alpha) for group,color in zip(plates,colors))

def eye(rng,x,y,rx,ry,rotation):
    # Unequal annuli and an off-centre, translucent-looking window.
    layers=[]
    for k,dx,dy,color in [(1,0,0,'#2d2635'),(.91,-.01,.01,'#c5b194'),(.79,-.02,.02,'#f7efd0'),(.67,.01,.04,'#66594d'),(.57,.02,.05,'#18182e'),(.37,-.09,.05,'#9dabc3'),(.24,-.12,.05,'#fcf8e9')]:
        pts=[]
        for n in range(104):
            a=n*2*pi/104; rag=1+.035*sin(3*a)+.018*sin(9*a)+rng.uniform(-.013,.013)
            pts.append(f'{rx*(dx+k*rag*cos(a)):.2f},{ry*(dy+k*rag*sin(a)):.2f}')
        layers.append(path('M'+' '.join(pts)+'Z',color))
    flecks=[]
    for i in range(160):
        a=rng.uniform(0,2*pi); r=rng.uniform(.66,1)
        flecks.append(f'M{rx*r*cos(a):.2f} {ry*r*sin(a):.2f}l{cos(a)*1.3:.2f} {sin(a)*1.8:.2f}')
    layers.append(bundle(flecks,'#34283e',.7,.42))
    return f'<g transform="translate({x} {y}) rotate({rotation})">'+''.join(layers)+'</g>'

def satin_field(forewing, flash, palette=None):
    """Vary the reflection across curved scale rows."""
    factor = 3
    yy, xx = np.mgrid[0:430*factor, 0:320*factor].astype(np.float32)
    x = xx/factor - 6
    y = yy/factor - 200
    radius = np.hypot(x-7, y-7)
    angle = np.arctan2(y-7, x-7)
    rng = np.random.default_rng(216)
    phase = .28 if flash else 0
    long_fold = np.sin(angle*19 + .7*np.sin(angle*11) + .7*np.sin(radius/35) + phase)
    short_fold = np.sin(angle*77 + 1.6*np.sin(radius/71) + phase*.6)
    crinkle = np.sin(angle*181 + np.sin(radius/8)*.5)
    centre = -.53 if forewing else .56
    pool = np.exp(-((angle-centre)/.41)**2)
    value = .44 + .085*long_fold + .037*short_fold + .017*crinkle + .15*pool
    value += .07*np.exp(-((x-165)/68)**2)
    value += .07*np.sin(radius/83 - angle*2.3)
    value *= .27 + .73*(1-np.exp(-radius/41))
    grain = rng.normal(0, .016, value.shape)
    row = np.sin(radius*6.2 + .6*np.sin(angle*92))
    value += grain + row*.013
    value = np.clip(value, 0, 1)
    colors = np.array([[16,16,31],[22,21,58],[28,32,107],[16,75,171],
                       [5,139,210],[25,198,227],[112,233,235]],dtype=np.float32)
    if flash:
        colors = np.array([[18,17,35],[29,28,76],[28,47,128],[12,101,190],
                           [19,168,219],[73,214,232],[157,239,232]],dtype=np.float32)
    if palette is not None:
        colors = np.asarray(palette, dtype=np.float32)
    stops = np.array([0,.13,.25,.40,.57,.75,1])
    rgb = np.stack([np.interp(value,stops,colors[:,channel]) for channel in range(3)],axis=-1)
    rgb += rng.normal(0,1.5,rgb.shape)
    out = io.BytesIO()
    Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).save(out,format='PNG',optimize=True)
    encoded = base64.b64encode(out.getvalue()).decode()
    return f'<image x="-6" y="-200" width="320" height="430" href="data:image/png;base64,{encoded}"/>'


class EdgePen(BasePen):
    """Sample a perimeter to give the free edge an uneven fringe."""
    def __init__(self):
        super().__init__(None)
        self.points = []

    def _moveTo(self, point):
        self.points.append(point)

    def _lineTo(self, point):
        start = self._getCurrentPoint()
        steps = max(2, int(hypot(point[0]-start[0], point[1]-start[1])))
        for i in range(1,steps+1):
            t = i/steps
            self.points.append((start[0]*(1-t)+point[0]*t,start[1]*(1-t)+point[1]*t))

    def _curveToOne(self, first, second, end):
        start = self._getCurrentPoint()
        length = hypot(first[0]-start[0],first[1]-start[1]) + hypot(second[0]-first[0],second[1]-first[1]) + hypot(end[0]-second[0],end[1]-second[1])
        steps = max(2,int(length))
        for i in range(1,steps+1):
            t = i/steps
            x = (1-t)**3*start[0]+3*(1-t)**2*t*first[0]+3*(1-t)*t*t*second[0]+t**3*end[0]
            y = (1-t)**3*start[1]+3*(1-t)**2*t*first[1]+3*(1-t)*t*t*second[1]+t**3*end[1]
            self.points.append((x,y))

    def _closePath(self):
        pass

    def _endPath(self):
        pass


def wing_margin(sheet, outline, forewing, left, back, margin_features=None):
    """Shape the free margin and turn short stretches of it into the light."""
    pen = EdgePen()
    parse_path(outline,pen)
    points = np.array(pen.points + [pen.points[0]])
    length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
    arc = np.arange(0,length[-1],.42)
    edge = np.column_stack([np.interp(arc,length,axis) for axis in points.T])
    tangent = np.roll(edge,-2,axis=0)-np.roll(edge,2,axis=0)
    tangent /= np.maximum(np.linalg.norm(tangent,axis=1,keepdims=True),.001)
    normal = np.column_stack([tangent[:,1],-tangent[:,0]])
    rng = np.random.default_rng(540 + 37*forewing + 81*left)

    def along(x,y):
        i = np.argmin((edge[:,0]-x)**2+(edge[:,1]-y)**2)
        return (arc-arc[i]+length[-1]/2)%length[-1]-length[-1]/2

    # A few inflections affect the silhouette at reading size. The little
    # splits sit on the trailing edge, where the membrane between ribs is free.
    if forewing:
        turns = [(114,-111,19),(239,-48,10),(176,15,14)]
        bites = [(247,-81,3,3.5),(236,-40,2.5,5),(226,-7,3,3)]
    else:
        turns = [(211,109,12),(153,198,15),(58,164,10)]
        bites = [(210,128,3.8,5),(184,170,3,4.5),(111,208,4,3)]
    if margin_features is not None:
        turns, bites = margin_features
    shift = -10 if left else 5
    curl = np.zeros_like(arc)
    offset = np.zeros_like(arc)
    for n,(x,y,width) in enumerate(turns):
        u = along(x,y)-shift*(1 if n%2==0 else -1)
        curl += np.exp(-.5*(u/width)**2) * (.95 if n==0 else .85)
        offset += (2.7+n*.8)*np.sin(u/width*1.8)*np.exp(-.5*(u/width)**2)
    for n,(x,y,width,depth) in enumerate(bites):
        u = along(x,y) - (shift+n*1.3)
        # A worn, asymmetrical nick has one steep bank and a long return.
        offset -= depth*np.exp(-np.abs(u)/np.where(u<0,width*.49,width*1.22))
    warp = ndimage.gaussian_filter1d(rng.normal(size=len(arc)),6,mode='wrap')
    offset += 4.8*warp + .24*rng.normal(size=len(arc))
    rim = edge + normal*offset[:,None]
    scale = sheet.width/320
    origin = np.array([6,200])
    px = (rim+origin)*scale
    shape = Image.new('L',sheet.size,0)
    ImageDraw.Draw(shape).polygon([tuple(q) for q in px],fill=255)
    mask = np.array(shape)
    depth = ndimage.distance_transform_edt(mask)/scale
    row,col = np.nonzero((depth>0)&(depth<33))
    _, idx = cKDTree(rim).query(np.stack([col,row],axis=1)/scale-origin)
    d = depth[row,col]
    t = arc[idx]
    c = np.minimum(1,curl[idx])
    tooth = rng.normal(0,.38,len(d))
    ink_width = (5.8+3.0*np.sin(t/30)+2.3*np.sin(t/13+.6) + 3*warp[idx])*(1-.86*c)
    if forewing:
        ink_width += 23*np.exp(-(along(246,-144)[idx]/84)**2)
        ink_width += 9*np.exp(-(along(238,-44)[idx]/61)**2)
    else:
        ink_width += 8*np.exp(-(along(177,178)[idx]/88)**2)
    ink = np.clip((ink_width-d+tooth)/2.7+.50,0,1)*(.93-.55*c)
    pixels = np.array(sheet.convert('RGB'))
    color = pixels[row,col].astype('f')
    if not back:
        # Keep the pale natural apical spots visible through the dark pigment.
        ink *= 1-.91*np.clip((color[:,0]-105)/70,0,1)
    graphite = np.array([48,36,34] if back else [26,25,41])
    color += (graphite-color)*ink[:,None]

    # Where the lip rolls over, a slender occlusion lies directly under the
    # pearl face. Both disappear as the lip turns back to face the viewer.
    lip_width = c**1.7 * (6.8+1.7*np.sin(t/8))
    recess = c*.50*np.exp(-((d-lip_width-1.5)/2.1)**2)
    color *= (1-recess[:,None])
    pearl = c**1.25 * np.clip((lip_width-d+tooth)/1.7+.48,0,1)
    pearl *= .72+.15*np.cos(t/8)+.06*np.sin(t/1.7)
    reflected = np.array([201,182,153] if back else [172,193,205])
    color += (reflected-color)*pearl[:,None]
    mask[row,col] = (255*(1-.70*c**2*np.exp(-d/2.1))).astype('uint8')
    pixels[row,col] = np.uint8(np.clip(color,0,255))
    surface = Image.fromarray(pixels).convert('RGBA')
    surface.putalpha(Image.fromarray(mask))
    # A sparse tuft casts a tiny notch of its own; the bald stretches matter.
    hairs = Image.new('RGBA',sheet.size)
    draw = ImageDraw.Draw(hairs)
    for i in range(0,len(arc),2):
        density = .1+.53*(.5+.5*np.sin(arc[i]/16+.8*np.sin(arc[i]/6)))**3
        if rng.random()>density or edge[i,0]<27:
            continue
        start = rim[i]-.65*normal[i]
        end = rim[i]+normal[i]*rng.uniform(.45,2.8)+tangent[i]*rng.uniform(-.6,1.8)
        ink_color = (173,177,175,185) if curl[i]>.48 else (46,40,46,198)
        draw.line([tuple((start+origin)*scale),tuple((end+origin)*scale)],fill=ink_color,width=2)
    surface.alpha_composite(hairs)
    return surface

def scale_marks(forewing,flash, inks=('#100e20','#acdbdf','#fffde3')):
    rng = Random(963 if forewing else 425)
    grooves, silver, bright = [], [], []
    # Unconnected, tapered fissures follow the fan of each membrane cell.
    for _ in range(1240):
        a = rng.uniform(-.94,.18) if forewing else rng.uniform(-.11,1.42)
        r = rng.uniform(28,309)
        x,y = 6+r*cos(a),6+r*sin(a)
        a += .13*sin(r/41+a*8) + rng.uniform(-.24,.24)
        length = rng.uniform(1.0,7.4)
        u,v = length*cos(a),length*sin(a)
        grooves.append(f'M{x:.2f} {y:.2f}q{u*.45-v*.11:.2f} {v*.45+u*.11:.2f} {u:.2f} {v:.2f}q{-u*.52:.2f} {-v*.45+.5:.2f} {-u:.2f} {-v:.2f}Z')
    # Only a few rows catch the light at any given angle. Cluster the highlights.
    for _ in range(49):
        a = rng.uniform(-.83,.10) if forewing else rng.uniform(.03,1.26)
        r = rng.uniform(75,281 if forewing else 183)
        for n in range(rng.randrange(3,17)):
            px,py = 6+r*cos(a)+rng.gauss(0,4.7),6+r*sin(a)+rng.gauss(0,2.6)
            size = rng.uniform(.45,1.85)*(1.26 if flash else 1)
            dx,dy = size*cos(a+.38),size*sin(a+.38)
            target = bright if n%9==0 else silver
            target.append(f'M{px:.2f} {py:.2f}l{dx:.2f} {dy:.2f}l{-.38*dy:.2f} {.55*dx:.2f}l{-dx:.2f} {-dy*.84:.2f}Z')
    return bundle(grooves,inks[0],.73)+bundle(silver,inks[1],.79)+bundle(bright,inks[2],.93)


def membrane_height(x,y,forewing):
    r = np.hypot(x-5,y-6)
    a = np.arctan2(y-6,x-5)
    q = np.clip(r/(305 if forewing else 205),0,1.16)
    fan = a*(22 if forewing else 17) + .46*np.sin(r/41+a*5) + r*.003
    camber = (25 if forewing else 12)*q**.83 + (8 if forewing else 5)*np.sin(np.pi*q)
    folds = 3.3*np.sin(fan) + 1.3*np.sin(fan*2.15+r/67)
    cross = (1.2*np.sin(r*.17+3.2*np.sin(a*9)+np.sin(r*.034)) *
             (.22+.78*np.sin(2.7*a+r/65)**4))
    return 1 + camber + (folds+cross)*np.minimum(1,r/48)


def shape_membrane(flat,forewing,left,flash, *, gleam_mask=None, gleam_rgb=(16,31,30), height_scale=1.0):
    """Project a thin raised surface. Reuse its height for lighting and cast shadows."""
    scale = 3
    yy,xx = np.indices((flat.height,flat.width),dtype='f')
    px,py = xx/scale-6,yy/scale-200
    # Inverse projection of the surface, with more foreshortening on the tucked side.
    squeeze = (.958 if left else .985) if forewing else (.97 if left else .985)
    x = px/squeeze
    y = py
    for _ in range(4):
        z = membrane_height(x,y,forewing) * height_scale
        y = py+.75*z
    z = membrane_height(x,y,forewing) * height_scale
    coordinates = [(y+200)*scale,(x+6)*scale]
    pixels = np.asarray(flat)
    alpha = ndimage.map_coordinates(pixels[:,:,3],coordinates,order=1)
    # Sample premultiplied colour to preserve the one-pixel velvet fringe.
    channels = []
    for c in range(3):
        color = pixels[:,:,c].astype('f')*(pixels[:,:,3]/255)
        sampled = ndimage.map_coordinates(color,coordinates,order=1)
        channels.append(sampled*255/np.maximum(alpha,1))
    rgb = np.stack(channels,-1)
    zy,zx = np.gradient(z,1/scale)
    nx = -zx*(-1 if left else 1)
    ny = -zy
    diffuse = (-.55*nx-.65*ny+.66)/np.sqrt(nx*nx+ny*ny+1)
    shade = np.clip(.72+.50*diffuse,.53,1.25)
    if left:
        shade *= .90
    rgb *= shade[:,:,None]
    # Needle-thin iridescent reflection on the uphill side of a crease.
    gleam = np.clip((diffuse-(.84 if flash else .89))*5.9,0,1)**2
    if gleam_mask is not None:
        if gleam_mask.mode != 'L' or gleam_mask.size != flat.size:
            raise ValueError("gleam_mask must be an L image aligned to the unprojected wing")
        # Put the reflection region through the same projection as its markings.
        strength = np.asarray(gleam_mask, dtype=np.float32) / 255
        gleam *= ndimage.map_coordinates(strength, coordinates, order=1, mode='nearest')
    rgb += gleam[:,:,None]*np.asarray(gleam_rgb)
    rgba = np.dstack([np.clip(rgb,0,255).astype('uint8'),alpha])
    return Image.fromarray(rgba), z


def projected_shadow(surface,z,left,receiver_height=0):
    """Bin opacity by height. Distant edges cast a wider, displaced shadow."""
    coverage = np.asarray(surface.getchannel('A')).astype('f')/255
    shadow = np.zeros_like(coverage)
    for level in range(0,61,6):
        weight = np.maximum(0,1-np.abs(z-level)/6)
        h = max(1,level-receiver_height)
        mask = ndimage.gaussian_filter(coverage*weight,(1.0+.10*h)*3)
        shadow += ndimage.shift(mask,(3*(2+.63*h),3*(-1 if left else 1)*(.34*h+1)),order=1,prefilter=False)
    alpha = np.uint8(np.clip(shadow,0,1)*(.57 if receiver_height else .43)*255)
    result = Image.new('RGBA',surface.size,(22,21,32))
    result.putalpha(Image.fromarray(alpha))
    return result


def make_wing(back=False, flash=False):
    """Draw the broad forewing over a scalloped hindwing; each cell has its own light."""
    rng = Random(1404)
    # The reference specimen's forewing has a blunt apex, upright outer
    # margin and nearly level trailing edge. Its hindwing hangs below the waist.
    fore = 'M2 4C24-42 69-94 126-122C174-147 217-155 240-148Q259-144 258-125Q258-110 253-98Q254-86 248-78Q250-63 244-54Q246-41 239-31Q240-17 234-9Q234 4 224 13Q218 23 200 22C153 21 105 5 65 9Q26 11 3 15Z'
    hind = 'M4 14C54 3 109 2 154 13C183 16 214 39 224 62Q234 79 224 96Q228 106 220 119Q220 134 211 144Q212 155 200 168Q198 181 185 189Q180 202 168 202Q157 216 144 213Q130 223 119 215Q107 219 96 206Q78 202 69 184Q53 179 48 159C43 141 33 119 23 98Q7 84 8 59Q5 36 4 14Z'
    palette = (['#292527','#573e33','#a68a68','#7b6152','#48372f','#342a2b'] if back else
               ['#151b47','#1532a3','#266cf4','#17adff','#45e4fc','#163383'] if not flash else
               ['#19174c','#2942be','#348dff','#76e9ff','#b8fff7','#1e57a8'])
    stops = ['0%','14%','37%','56%','74%','100%']
    defs = grad('silk',list(zip(stops,palette)),'2%','72%','94%','21%')
    defs += grad('lower',list(zip(stops,palette)),'0%','20%','98%','95%')
    faces = []
    hind_ribs = [(223,60),(225,94),(218,126),(202,157),(184,185),(157,208),(128,215),(96,204),(63,176)]
    fore_ribs = [(248,-142),(255,-117),(249,-82),(243,-52),(236,-24),(226,6),(202,20),(151,15)]
    for forewing, outline, ribs in [(False,hind,hind_ribs),(True,fore,fore_ribs)]:
        art = []
        base = 'silk' if forewing else 'lower'
        art.append(f'<rect x="-6" y="-200" width="320" height="430" fill="url(#{base})"/>')
        if not back:
            art.append(satin_field(forewing, flash))
        # Narrow wedges lie to the shaded side of the structural veins.
        for j,(x,y) in enumerate(ribs):
            sx,sy = (95,-43) if forewing and j<4 else (9,11)
            mx,my = (sx+x)*.52, (sy+y)*.47-13
            art.append(path(f'M{sx} {sy}Q{mx} {my} {x} {y}Q{mx+3} {my+7} {sx} {sy}Z',
                            '#241e2b' if back else '#131b53',extra='opacity=".23"'))
            d=f'M{sx} {sy}Q{mx} {my} {x} {y}'
            art.append(path(d,stroke='#bba084' if back else '#77abb8',width=1.15,extra='opacity=".57"'))
            art.append(path(d,stroke='#463834' if back else '#1c334d',width=.55))
        if forewing:
            art.append(path('M4 7Q47-35 95-43L120-36Q117-29 108-22Q69-9 5 11',stroke='#423d40' if back else '#253b4e',width=1.1))
        if back:
            bands = ('M176-186C135-134 183-123 161-93S164-42 128 24' if forewing else
                     'M201-9Q151 51 152 72T93 150')
            for width,color in [(12,'#695044'),(6,'#c8ad87'),(1.4,'#574139')]:
                art.append(path(bands,stroke=color,width=width))
            spots = [(237,-116,12,14),(221,-74,15,17),(200,-38,9,11)] if forewing else [(172,47,14,16),(148,85,17,18),(110,111,11,12),(74,117,6,8)]
            art.extend(eye(rng,x,y,rx,ry,12) for x,y,rx,ry in spots)
        elif forewing:
            for x,y,rx,ry,ang in [(233,-141,2.8,1.8,10),(246,-129,4.1,3.2,23),(244,-108,3.3,3.8,18),(240,-84,3.1,3.9,18),(235,-55,2.8,3.4,15),(230,-29,2.5,3.1,12),(224,-6,2.0,2.3,22),(140,-113,7,2.2,-34)]:
                art.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" transform="rotate({ang} {x} {y})" fill="#f4f0d8"/>')
        texture = ['#e7c9a0','#30231e','#bd9d74'] if back else ['#bddbdd','#1888a1','#182753','#6fafbc']
        art.append(scales(rng,(0,-195,308,225),2,texture,lambda x,y:atan2(y-4,x)+.08*sin(x/18),.12 if not back else .44))
        if not back:
            art.append(scale_marks(forewing,flash))
        faces.append(raster((-6,-200,320,430),''.join(art),defs))
    for left in ([True] if back else [False] if flash else [False,True]):
        lower,z_lower = shape_membrane(wing_margin(faces[0],hind,False,left,back),False,left,flash)
        upper,z_upper = shape_membrane(wing_margin(faces[1],fore,True,left,back),True,left,flash)
        contact = projected_shadow(upper,z_upper,left,receiver_height=9)
        contact.putalpha(ImageChops.multiply(contact.getchannel('A'),lower.getchannel('A')))
        if not back and not flash:
            lower_shadow = projected_shadow(lower,z_lower,left)
            lower_shadow.alpha_composite(projected_shadow(upper,z_upper,left))
            lower_shadow.save(OUT/('shadow-left.webp' if left else 'shadow-right.webp'),lossless=True,method=6)
        lower.alpha_composite(contact)
        lower.alpha_composite(upper)
        name = 'ventral' if back else 'dorsal-light' if flash else 'dorsal-left' if left else 'dorsal'
        lower.save(OUT/(name+'.webp'),quality=96,method=6)

def make_body():
    rng=Random(994)
    art=[]
    defs = grad('abdomen', [('0%','#1a1922'),('18%','#3b3640'),('35%','#61534f'),
                            ('49%','#49434b'),('70%','#272530'),('100%','#16151d')], '0%','0%','100%','12%')
    defs += '<radialGradient id="nap" cx="31%" cy="35%" r="75%"><stop stop-color="#8a8880"/><stop offset=".24" stop-color="#636574"/><stop offset=".65" stop-color="#393841"/><stop offset="1" stop-color="#191720"/></radialGradient>'
    for side in [-1,1]:
        art.append(path(f'M{5*side} -41Q{22*side} -74 {47*side} -97',stroke='#232430',width=1.1))
        art.append(path(f'M{42*side} -91Q{49*side} -103 {53*side} -102Q{55*side} -99 {44*side} -91Z','#24212c'))
        for n in range(3):
            art.append(path(f'M{side*8} {n*11-13}q{side*10} 11 {side*(16+n*2)} {17+n}l{side*(6+n*5)} {n*5-15}',stroke='#544b50',width=.9))
    abdomen='M-9 7Q-15 31-9 59Q-6 78-1 86Q11 67 13 39Q15 22 9 7Z'
    art.append(path(abdomen,'url(#abdomen)','#242435',.65))
    for n in range(7):
        y=21+n*7.9; w=11.4-max(y-44,0)*.18
        art.append(path(f'M{-w} {y}q{w} 8 {w*2} -.5',stroke='#1d1a23',width=1.15))
        art.append(path(f'M{-w*.87} {y+.45}q{w*.54} 3.8 {w*1.09} 3.5',stroke='#948575',width=.58))
    art.append(path('M0-50Q12-52 14-38Q9-28 1-28Q-12-30-14-40Q-11-49 0-50Z','url(#nap)'))
    art.append(path('M-1-36Q-19-33-19-8Q-21 10-7 21Q1 30 12 15Q23 4 18-18Q16-34-1-36Z','url(#nap)'))
    hair=[[] for _ in range(7)]
    colors=['#181721','#292632','#393944','#4a4b58','#636572','#8c8b89','#b4aaa0']
    for i in range(1980):
        t=rng.uniform(0,2*pi); r=sqrt(rng.random())
        x=17*r*cos(t); y=-8+25*r*sin(t)
        height=sqrt(max(0,1-r*r))
        lit=max(0,-.44*x/17-.48*(y+8)/25+.66*height)
        idx=max(0,min(6,round(5.5*lit**2+rng.uniform(-1.5,.8))))
        angle=atan2(y+26,x*1.6)+rng.uniform(-.30,.30)
        l=rng.uniform(1.3,3.2); dx=l*cos(angle);dy=l*sin(angle)
        hair[idx].append(f'M{x:.1f} {y:.1f}q{dx*.5:.1f} {dy*.22:.1f} {dx:.1f} {dy:.1f}')
    art.extend(bundle(group,c,.89,.52) for group,c in zip(hair,colors))
    for s in [-1,1]:
        art.append(f'<ellipse cx="{s*10}" cy="-42" rx="4.4" ry="5.8" fill="#171925"/><circle cx="{s*10-1}" cy="-44" r="1.2" fill="#ebe6d0"/>')
    save('butterfly-body',(-80,-111,160,203),''.join(art),defs,scale=4)

def make_flower():
    rng=Random(402)
    layers=[]
    for i,(angle,wide,length) in enumerate([(-37,38,83),(29,36,78),(85,30,69),(145,29,56),(212,36,64),(266,36,72),(-9,24,55),(62,19,47),(180,25,42),(282,23,47)]):
        layers.append(f'<g transform="rotate({angle}) scale({wide/36:.3f} {length/80:.3f})">')
        outline='M0 3C-5-12-36-32-34-55Q-35-68-28-72Q-24-81-14-77Q-9-86 1-79Q11-86 17-78Q31-79 34-61C42-39 13-15 0 3Z'
        layers.append(path(outline,'url(#silk)','#655f69',.75))
        strokes=[]
        for j in range(85):
            u=(j+.5)/85*2-1
            tipx=u*33; tipy=-78+20*abs(u)**2+rng.uniform(-2.4,2.4)
            f=rng.uniform(.15,.65)
            strokes.append(f'M{u*1.2:.2f} -2C{u*14:.1f} -24 {u*48:.1f} {-41+4*sin(u*4):.1f} {tipx:.2f} {tipy:.2f}')
        layers.append(bundle(strokes,'#5e596a',.54,.32))
        layers.append(path('M-29-71Q-22-82-14-76Q-6-82 1-78Q11-85 16-77',stroke='#fffef7',width=1.5))
        layers.append('</g>')
    for i in range(106):
        a=rng.uniform(0,2*pi);r=rng.uniform(4,15)
        x,y=r*cos(a),r*.72*sin(a)
        layers.append(path(f'M0 3Q{x*.55:.1f} {y*.5-3:.1f} {x:.1f} {y:.1f}',stroke='#4b4052',width=.6))
        layers.append(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="1.2" ry="1.7" fill="{rng.choice(["#352d41","#b6a48d","#735c5d"])}"/>')
    defs=grad('silk',[('0%','#aaa4b0'),('26%','#f1eeeb'),('47%','#fffdf8'),('73%','#e1dce0'),('100%','#958b9c')])
    save('corolla',(-95,-95,190,190),''.join(layers),defs)

def build(output, species='helenor', scene_layers=False):
    global OUT
    OUT = Path(output)
    OUT.mkdir(parents=True, exist_ok=True)
    if species == 'helenor':
        make_wing(False)
        make_wing(True)
        make_body()
    else:
        from swallowtail import make_swallowtail
        import sys
        make_swallowtail(sys.modules[__name__], OUT)
        make_body()
    if scene_layers:
        make_paper()
        make_flower()


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description="Render the wing membranes, their shadows and body on transparent layers.")
    parser.add_argument('output', type=Path)
    parser.add_argument('--species', choices=('helenor','swallowtail'), default='helenor')
    parser.add_argument('--scene-layers', action='store_true', help='Also render the paper and flower for the plate.')
    options = parser.parse_args()
    build(options.output, options.species, options.scene_layers)
