import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
from PIL import Image
def layer(rgb, alpha):
    rgb=np.broadcast_to(rgb,alpha.shape+(3,))
    return Image.fromarray(np.dstack([rgb.clip(0,255),alpha.clip(0,1)*255]).astype('uint8'))
def apply_optics(wing,height,fore,left):
    arr=np.asarray(wing)
    yy,xx=np.indices(height.shape,dtype='f')
    x=xx/3-6; y=yy/3-200
    extent=gaussian_filter((arr[:,:,3]>4).astype('f'),.62)
    dist=distance_transform_edt(extent>.48)/3
    radius=np.hypot(x-5,y-6)
    angle=np.arctan2(y-6,x-5)
    rng=np.random.default_rng(752+int(left)+9*fore)
    fine=rng.normal(0,1,height.shape).astype('f')
    grain=gaussian_filter(fine,1.3)*3.6
    cloud=gaussian_filter(fine,8)*24
    # The softbox is reflected by local slopes. Restrict each group of
    # reflections to a different part of the fan on each tilted surface.
    dy,dx=np.gradient(gaussian_filter(height,2),1/3)
    slope=dx*(.78 if left else -.86)+dy*.72
    def pool(px,py,wx,wy):
        return np.exp(-.5*(((x-px)/wx)**2+((y-py)/wy)**2))
    if fore:
        light=pool(120 if left else 179,-78 if left else -107,76,51)+.4*pool(202,-138,40,23)
    else:
        light=.78*pool(124 if left else 86,77 if left else 40,55,57)
    light=np.minimum(1,light)*np.clip((radius-17)/52,0,1)
    # Adjacent facets reflect cool sky, warm paper or the dim room.
    body=np.clip((.17-.20*slope+.045*np.sin(angle*7+radius/52))*(.84+.16*cloud),0,.36)
    wing.alpha_composite(layer(np.array([147,164,179]),extent*body*light))
    dark=np.exp(-((slope+.27)/.115)**2)*light*(.24 if fore else .095)
    wing.alpha_composite(layer(np.array([122,128,152]),extent*dark))
    hue=(.5+.5*np.sin(slope*9+angle*9+radius/36))
    sheenrgb=np.stack([201+40*hue,217+13*hue,230+18*(1-hue)],-1)
    soft=np.exp(-((slope-.15)/.22)**2)*.32*light
    wing.alpha_composite(layer(sheenrgb,extent*soft))
    # A reflected strip has both an edge and a softer shoulder. Faint
    # cross-wrinkles intermittently break it across the same height field.
    incidence=slope+.019*np.sin(radius*.40+angle*13)+.008*cloud
    strip=np.exp(-((incidence-.245)/.070)**2)*.84
    glint=np.exp(-((incidence-.285)/.025)**2)*.58
    # A light strip occupies a finite area in both normal directions.
    # Gating the second direction breaks closed contour rings on domed cells.
    tangent=dy*.78-dx*.72 if left else dy*.86+dx*.72
    gate=np.clip((tangent+.24)/.47,.08,1)
    breakup=.65+.35*np.sin(angle*7.5+radius/22+.14*cloud)**2
    irregular=np.clip(.86+.09*grain+.08*cloud,.35,1)*gate*breakup
    strength=extent*light*irregular*(strip+glint)*(1.08 if fore else .46)
    wing.alpha_composite(layer(np.array([255,253,247]),strength))
    # Thin scales break the perimeter into alternating bright, dark and
    # nearly invisible lengths. Only a few turned edges catch the lamp.
    rimlight=(.95*pool(216,-155,23,29)+.54*pool(173,-16,26,16)) if fore else (.7*pool(166,148,24,24)+.48*pool(72,143,21,26))
    roll=np.exp(-((dist-2.5-.6*np.sin(radius/7))/1.5)**2)*rimlight
    wing.alpha_composite(layer(np.array([251,246,230]),extent*roll*.82))
    # Micro undulations displace the actual cut edge and the veins together.
    zon=np.exp(-dist/7)*extent
    wav=(.65*cloud+.16*grain+.43*np.sin(y*.6+x*.28))
    dxp=zon*(wav+1.8*np.sin(y*.36+x*.11)*rimlight)
    dyp=zon*(wav*.8+1.6*np.sin(x*.34-y*.12)*rimlight)
    C=[yy+dyp,xx+dxp]
    aa=np.asarray(wing,dtype='f')/255
    a=map_coordinates(aa[:,:,3],C,order=1)
    color=[map_coordinates(aa[:,:,i]*aa[:,:,3],C,order=1)/np.maximum(.00001,a) for i in range(3)]
    return Image.fromarray((np.dstack([*color,a]).clip(0,1)*255).astype('uint8'))
