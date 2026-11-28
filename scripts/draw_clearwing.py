"""Draw Rouge Letter, a rose clearwing study, as a standalone transparent SVG."""
from pathlib import Path
import argparse
import base64
import io
import random
import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt
from PIL import Image, ImageChops
import draw_specimen as eng
from clearwing_optics import apply_optics
fore='M3 4 C14 -25 46 -68 83 -105 C121 -141 165 -172 195 -179 C212 -183 226 -180 234 -166 C244 -148 242 -120 236 -92 C230 -65 214 -39 193 -19 C176 -3 157 8 140 12 C107 14 57 8 4 8 Z'
hind='M3 8 C35 5 82 6 119 13 C154 19 182 37 197 63 C213 91 210 119 194 141 C178 161 144 172 115 166 C87 161 63 143 45 119 C21 88 7 45 3 8 Z'
# Outline, discal cell and its distal branches are individually drawn from spread specimens.
fv=[('M4 3 C34 -50 83 -102 134 -142 Q185 -182 209 -177',1.35),('M6 4 C43 -66 89 -112 148 -153 Q189 -179 214 -172',.73),('M6 6 Q65 -74 136 -117 Q169 -152 207 -176',.80),('M6 7 Q57 -34 99 -65 Q115 -78 124 -73',1.0),('M136 -117 Q139 -113 134 -102 Q180 -107 237 -115',.78),('M134 -102 Q135 -95 127 -86 Q181 -88 236 -95',.87),('M127 -86 Q121 -79 124 -73 Q171 -68 228 -72',.75),('M124 -73 Q147 -47 214 -45',.83),('M100 -65 Q121 -41 148 -29 Q165 -19 193 -18',.9),('M7 7 Q51 -13 68 -36 Q106 -2 150 11',.59)]
hv=[('M3 8 Q53 0 107 12 Q151 17 178 40',1.1),('M5 10 Q66 10 116 28 Q136 33 146 43',.85),('M5 11 Q55 38 97 58 Q115 65 123 63 Q137 57 146 43 Q155 37 170 34',1.1),('M146 43 Q168 50 190 53',.83),('M142 48 Q162 62 183 65 Q193 66 201 73',1.0),('M135 57 Q152 78 177 82 Q195 84 207 94',1.03),('M123 63 Q129 82 152 103 Q175 121 196 137',1.05),('M97 58 Q109 98 136 132 Q152 150 159 162',.89),('M6 12 Q43 45 71 77 Q94 111 107 137 Q115 154 127 166',.93),('M5 14 Q30 45 46 81 Q61 117 87 151',.66)]
view=(-6,-200,320,430)
def raster(s): return eng.raster(view,s)
def path(d,fill='none',stroke='none',w=1,opacity=1):
 return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" opacity="{opacity}" stroke-linecap="round" stroke-linejoin="round"/>'
def img(a): return Image.fromarray(np.uint8(np.clip(a,0,255)))
def blend(image, layer): image.alpha_composite(layer); return image
def ellipse(x,y,rx,ry,fill,rotation=0,op=1):
 return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" transform="rotate({rotation} {x} {y})" fill="{fill}" opacity="{op}"/>'
def surface(f,left):
 outline=fore if f else hind; veins=fv if f else hv
 rng=np.random.default_rng(118+857*f+25*left)
 mask=np.asarray(raster(path(outline,'white')).getchannel('A'),dtype=float)/255
 h,w=mask.shape
 yy,xx=np.indices((h,w));x=xx/3-6;y=yy/3-200
 noise=rng.normal(0,1,(h,w))
 wide=gaussian_filter(noise,19)*60; cell=gaussian_filter(noise,2.1)*7
 radius=np.hypot(x-5,y-7)
 # Dust-thin membrane. Warm amber ribs and rose pigment are independently opaque.
 depth=distance_transform_edt(mask>.5)/3
 tint=5*np.sin(x*.032+y*.02)+2*cell
 alpha=(.075+.028*wide+.023*np.sin(radius/13+y/18)+.075*np.exp(-depth/4)).clip(.03,.33)*mask
 rgba=np.stack((212+tint,199+tint,175+tint,alpha*255),axis=-1)
 wing=img(rgba)
 if not f:
  # The distal field grows soft unevenly toward the base, and scale tips scatter at its inner edge.
  z=(.62*x+.97*y-122 + 7*np.sin(x/17)+4.3*wide+2.1*cell+(2.3 if left else 0))
  density=np.clip(z/61+.47,0,1)
  density=density*density*(3-2*density)
  density*=.85+.09*np.sin(x*.034-y*.06)+.018*wide
  tick=(rng.random((h,w))<(.045+.15*density))
  rose=np.stack((239+5*wide+5*cell+6*tick,110+4*wide+6*cell+22*tick+12*(1-density),151+4*wide+4*cell+13*tick,(.78*density+(.32*tick)*np.exp(-np.square(z/21)))*255*mask),axis=-1)
  blend(wing,img(rose))
  # Occasional scales flash silver inside the pink patch.
  bits=[]; rnd=random.Random(421+left)
  for _ in range(950):
   px=rnd.uniform(40,210);py=rnd.uniform(48,167)
   if .62*px+.97*py < rnd.gauss(136,12):continue
   bits.append(ellipse(round(px,2),round(py,2),round(rnd.uniform(.15,.57),2),.14,rnd.choice(['#facad9','#ed7aa5','#fff1e8','#cd648f']),rnd.randint(9,53),rnd.uniform(.21,.66)))
  blend(wing,raster(''.join(bits)))
 lines=[]
 if f:
  # Narrow band of ochre scales lies on the leading edge.
  lines.append(path('M3 4 C25 -44 82 -111 151 -158 Q191 -180 211 -179 Q182 -175 149 -151 C76 -102 39 -45 7 7Z','#b79253',opacity=.55))
  lines.append(path('M9 -2 Q61 -86 138 -143 Q175 -170 206 -177',stroke='#77582f',w=.94,opacity=.9))
  lines.append(path('M153 9 Q156 -5 155 -23 Q160 -8 157 9Z',fill='#bf9b70',opacity=.16))
 else:
  # Broken transverse line, visible on the distal lower wing.
  lines.append(path('M81 144 Q87 131 96 130 Q108 132 114 122 Q122 113 131 115 Q142 115 150 100 Q155 92 167 93 Q177 92 188 79',stroke='#bb7182',w=2.6,opacity=.30))
 for j,(p,k) in enumerate(veins):
  col=('#806341' if f else '#a46e68') if j>=2 else '#896a43'
  lines.append(path(p,stroke='#cdad80',w=k*2.7,opacity=.13))
  lines.append(path(p,stroke=col,w=k*.88,opacity=.66))
 lines.append(path(outline,stroke='#8e704d' if f else '#aa7f75',w=1.25,opacity=.55))
 if not f:
  ex,ey=(188,72) if left else (188.7,72.7)
  lines.extend([ellipse(ex,ey,9.3,10.2,'#bb8760',-21),ellipse(ex,ey,8.1,9.0,'#d7a95e',-19),ellipse(ex-.1,ey-.1,6.6,7.4,'#353035',-18),ellipse(ex+.65,ey+.9,5.1,5.9,'#201e27',-21),ellipse(ex-2.1,ey-3.1,1.1,1.0,'#e4dfdd'),ellipse(ex+2.3,ey+2.8,.8,.5,'#746782',-10)])
 ink=raster(''.join(lines))
 ink.putalpha(img(np.asarray(ink.getchannel('A'))*np.clip(.76+.17*np.sin(radius/16+np.arctan2(y,x)*7)+.12*wide+.12*cell+.09*noise,.09,1)))
 blend(wing,ink)
 wing.putalpha(ImageChops.multiply(wing.getchannel('A'),img(mask*255)))
 projected,z=eng.shape_membrane(wing, f, left, False, gleam_rgb=(9, 8, 7), height_scale=.83 if f else .62)
 return apply_optics(projected,z,f,left),z
def data(im):
 b=io.BytesIO();im.save(b,format='PNG',optimize=True);return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
def image_part(im,x=-6,y=-200,w=320,h=430):
 return f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="{data(im)}"/>'
def dim(im,k):
 im.putalpha(im.getchannel('A').point(lambda t:t*k));return im
def render(output):
    sides=[];shadows=[]
    for left in [True,False]:
     hindwing,zh=surface(False,left);forewing,zf=surface(True,left)
     shadow=eng.projected_shadow(hindwing,zh,left)
     shadow.alpha_composite(eng.projected_shadow(forewing,zf,left))
     contact=eng.projected_shadow(forewing,zf,left,receiver_height=4);contact.putalpha(ImageChops.multiply(contact.getchannel('A'),hindwing.getchannel('A')))
     hindwing.alpha_composite(dim(contact,.45))
     # A tiny difference in resting angle gives the two sides different reflections.
     tr='rotate(-2.8) scale(-.966 .994)' if left else 'rotate(1.2)'
     def place(im): return '<g transform="'+tr+'">'+image_part(im)+'</g>'
     shadows.append(place(dim(shadow,.58)));sides.append(place(hindwing)+place(forewing))
    # Narrow segmented abdomen and tawny scales at roots; antenna tips are small flattened clubs.
    parts=['<defs><linearGradient id="abd"><stop stop-color="#6a4d37"/><stop offset=".32" stop-color="#b69566"/><stop offset=".5" stop-color="#8b6d4d"/><stop offset="1" stop-color="#41352b"/></linearGradient><radialGradient id="thor"><stop stop-color="#b39978"/><stop offset=".55" stop-color="#7d6954"/><stop offset="1" stop-color="#453b35"/></radialGradient></defs>']
    for sg in [-1,1]:
     parts.append(f'<g transform="scale({sg} 1)">')
     parts.extend([path('M4 -14 C10 -30 24 -56 34 -82 Q38 -92 40 -98',stroke='#665948',w=1.13),path('M36 -86 Q39 -98 41 -100 Q42 -99 39 -90Z','#5e523f'),path('M4 8 Q12 21 16 27 L21 38 L26 42',stroke='#8a7155',w=.85),path('M7 5 Q13 14 22 18 L37 29',stroke='#7e654c',w=.7),'</g>'])
    parts.append(path('M-4 14 C-6 34 -3 53 -2 69 Q-4 85 0 92 Q5 86 4 79 Q2 65 4 48 Q6 30 4 14Z','url(#abd)'))
    for y in [32,40,48,56,65,75,82]:
     parts.append(path(f'M-2.5 {y} q2.5 2.1 5.3 .3',stroke='#6d5843',w=.75,opacity=.7))
    parts.extend([ellipse(0,3,9.2,15.9,'url(#thor)'),ellipse(-.4,-12.6,6.8,6.4,'#665944'),ellipse(-5.1,-13,2.4,3.6,'#443d33',-15),ellipse(4.9,-13.2,2.3,3.6,'#443d33',18)])
    r=random.Random(663)
    for _ in range(1000):
     x=r.uniform(-10,10);y=r.uniform(-14,19)
     if (x/10)**2+((y-2)/17)**2>1:continue
     dx=x*.18+r.uniform(-.8,.8); dy=r.uniform(1,3.5)
     parts.append(path(f'M{x:.2f} {y:.2f} q{dx*.6:.2f} .9 {dx:.2f} {dy:.2f}',stroke=r.choice(['#bdab85','#6d5b4e','#dfca9e','#857157','#544a3c']),w=r.uniform(.2,.52),opacity=r.uniform(.45,.90)))
    # Short scales along the abdomen pick up light beside each segment.
    for _ in range(420):
     y=r.uniform(21,88); hw=(3.4 if y<78 else 2.1)
     x=r.uniform(-hw,hw)
     parts.append(path(f'M{x:.2f} {y:.2f} l{r.uniform(-.3,.3):.2f} {r.uniform(.3,1.25):.2f}',stroke=r.choice(['#d7bb93','#4a3e35','#d1bfa3']),w=r.uniform(.18,.37),opacity=r.uniform(.25,.65)))
    body=''.join(parts)
    svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="-262 -202 532 391" width="2128" height="1564" role="img" aria-labelledby="t d"><title id="t">胭脂笺 · 透翅习作</title><desc id="d">参照 Cithaerias aurorina 标本与野外照片重绘。透明前翅有蜂蜜色翅脉，圆弧状后翅外半片落着玫瑰鳞粉与一枚黑色眼斑。</desc>'+''.join(shadows+sides)+body+'</svg>'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(svg, encoding='utf-8')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Render the rose clearwing study as a standalone SVG.')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    render(args.output)
