"""Render an original butterfly from its two silhouettes and hand-drawn SVG markings."""
import argparse
import json
from math import atan2, sin
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from shutil import copyfile
from xml.etree import ElementTree as ET

from PIL import ImageChops, ImageOps

import assemble
import draw_specimen as engine

VIEW = (-6,-200,320,430)


def fragments(path):
    root = ET.parse(path).getroot()
    return ''.join(ET.tostring(node, encoding='unicode') for node in root)


def paint(folder, wing, settings, back, side=None):
    fore = wing == 'fore'
    face = 'back' if back else 'front'
    spec = settings[wing]
    palette = settings[face]['palette']
    rng = Random(settings.get('seed',731) + 21*fore + 491*back)
    markings = fragments(folder/f'{wing}-{face}.svg')
    art = [engine.satin_field(fore,False,palette), markings]
    if side:
        extra = folder/f'{wing}-{face}-{side}.svg'
        if extra.is_file():
            art.append(fragments(extra))
    for vein in spec['veins']:
        art.append(engine.path(vein,stroke=settings[face]['vein_light'],width=1.03,extra='opacity=".56"'))
        art.append(engine.path(vein,stroke=settings[face]['vein_dark'],width=.52))
    texture = settings[face]
    art.append(engine.scales(rng,(0,-195,308,225),2,texture['scales'],lambda x,y: atan2(y-4,x)+.09*sin(x/22),texture.get('scale_opacity',.2)))
    art.append(engine.scale_marks(fore,False,texture['micro_inks']))
    mask_path = folder/f'{wing}-{face}-sheen.svg'
    mask = None
    if side:
        side_mask = folder/f'{wing}-{face}-{side}-sheen.svg'
        if side_mask.is_file():
            mask_path = side_mask
    if mask_path.is_file():
        mask = engine.raster(VIEW,fragments(mask_path)).getchannel('A')
    return engine.raster(VIEW,''.join(art)),mask


def build(folder, output):
    design = json.loads((folder/'design.json').read_text())
    with TemporaryDirectory() as tmp:
        layers = Path(tmp)
        transmission = {}
        for wing in ('fore','hind'):
            mask_path = folder/f'{wing}-transmission.svg'
            if mask_path.is_file():
                opacity = engine.raster(VIEW,fragments(mask_path)).getchannel('A')
                transmission[wing] = ImageOps.invert(opacity)
        for back in (False, True):
            painted = {wing:paint(folder,wing,design,back) for wing in ('hind','fore')}
            for left in ((True,) if back else (True,False)):
                surfaces = []
                for wing in ('hind','fore'):
                    side = 'left' if left else 'right'
                    face = 'back' if back else 'front'
                    prefix = f'{wing}-{face}-{side}'
                    if (folder/(prefix+'.svg')).is_file() or (folder/(prefix+'-sheen.svg')).is_file():
                        flat, mask = paint(folder,wing,design,back,side)
                    else:
                        flat, mask = painted[wing]
                    spec = design[wing]
                    fore = wing == 'fore'
                    edged = engine.wing_margin(flat,spec['outline'],fore,left,back,(spec['turns'],spec['bites']))
                    if not back and wing in transmission:
                        edged.putalpha(ImageChops.multiply(edged.getchannel('A'),transmission[wing]))
                    surfaces.append(engine.shape_membrane(edged,fore,left,False,gleam_mask=mask,gleam_rgb=design['back' if back else 'front'].get('gleam_rgb',(16,31,30))))
                (hind,zh),(fore,zf) = surfaces
                contact = engine.projected_shadow(fore,zf,left,receiver_height=9)
                contact.putalpha(ImageChops.multiply(contact.getchannel('A'),hind.getchannel('A')))
                if not back:
                    shadow = engine.projected_shadow(hind,zh,left)
                    shadow.alpha_composite(engine.projected_shadow(fore,zf,left))
                    shadow.save(layers/('shadow-left.webp' if left else 'shadow-right.webp'),lossless=True,method=6)
                hind.alpha_composite(contact)
                hind.alpha_composite(fore)
                layer_name = 'ventral' if back else ('dorsal-left' if left else 'dorsal')
                hind.save(layers/(layer_name+'.webp'),quality=96,method=6)
        body = folder/'body.svg'
        if body.is_file():
            painted_body = engine.raster((-80,-111,160,203),fragments(body),scale=4)
            painted_body.save(layers/'butterfly-body.webp',quality=94,method=6)
        else:
            copyfile(assemble.ASSETS/'specimen/butterfly-body.webp', layers/'butterfly-body.webp')
        assemble.assemble(output,layers=layers,species='personal',design=design)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('design_folder',type=Path)
    parser.add_argument('output_svg',type=Path)
    args = parser.parse_args()
    build(args.design_folder,args.output_svg)
