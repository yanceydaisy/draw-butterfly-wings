"""Assemble the original presentation layers as an offline SVG, or isolate the specimen."""
import argparse
import base64
from copy import deepcopy
from io import BytesIO
from PIL import Image
from pathlib import Path
from xml.etree import ElementTree as ET

NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)
ASSETS = Path(__file__).resolve().parents[1]/'assets'
SWALLOW_FOLD = 'M55 118Q79 141 101 145Q121 154 140 147Q151 144 168 136Q188 125 201 112'


def tag(name):
    return '{'+NS+'}'+name


def cutout(plate, species, design=None):
    morpho = species == 'helenor'
    bounds = '99 315 586 452' if morpho else '83 298 626 490'
    root = ET.Element(tag('svg'), {'viewBox':bounds, 'role':'img','aria-labelledby':'title desc'})
    ET.SubElement(root,tag('title'),id='title').text = 'EXUVIA · Morpho helenor' if morpho else 'Ochre swallowtail · form study'
    ET.SubElement(root,tag('desc'),id='desc').text = ('定稿蓝闪蝶。左后翅露出反面，前后翅之间及离开纸面处分别有投影。' if morpho else '暖赭凤蝶型习作。细长尾突、墨纹与浅弯月斑随起伏的薄翅一起转面。')
    if design is not None:
        root.set('viewBox', design.get('viewBox', '58 274 678 534'))
        _, _, width, height = map(float, root.get('viewBox').split())
        root.set('width', str(round(width*3)))
        root.set('height', str(round(height*3)))
        root.find(tag('title')).text = design['name']
        root.find(tag('desc')).text = design['description']
    defs = ET.SubElement(root,tag('defs'))
    for name in ('metal','frost','turn-matte','back-turn'):
        defs.append(deepcopy(plate.find(f".//*[@id='{name}']")))
    left = deepcopy(plate.find(".//*[@id='folded-wing']"))
    if not morpho:
        defs.find(".//*[@id='back-turn']/"+tag('path')).set('d',SWALLOW_FOLD+'L240 118V232H-6Z')
        masked = left.find(".//*[@mask='url(#turn-matte)']")
        masked[0].set('d',SWALLOW_FOLD)
        masked[1].set('d','M88 143l6 2m29 5 6-1m48-18 6-4')
    if design is not None:
        fold = design.get('fold')
        if fold:
            defs.find(".//*[@id='back-turn']/"+tag('path')).set('d', fold['clip'])
            masked = left.find(".//*[@mask='url(#turn-matte)']")
            masked[0].set('d', fold['crease'])
            masked[1].set('d', fold.get('glints',''))
        else:
            left.remove(left.find(tag('g')))
    root.append(left)
    for target, name in (('specimen/shadow-right.webp','right-wing'),('specimen/butterfly-body.webp','body')):
        group = next(g for g in plate.iter(tag('g')) if any(i.get('href')==target for i in g.findall(tag('image'))))
        layer = deepcopy(group)
        if design is not None and name == 'body':
            pin = layer.find(tag('circle'))
            if pin is not None:
                layer.remove(pin)
        layer.set('id',name)
        root.append(layer)
    ET.indent(root)
    return root


def assemble(output, layers=None, plate_mode=False, species='helenor', design=None):
    plate = ET.parse(ASSETS/'exuvia.svg').getroot()
    root = plate if plate_mode else cutout(plate,species,design)
    cache = {}
    for image in root.iter(tag('image')):
        name = Path(image.attrib['href']).name
        if name not in cache:
            path = ASSETS/'specimen'/name
            if layers and (name not in ('cotton.webp','corolla.webp') or (layers/name).is_file()):
                path = layers/name
            # Lossless packaging of the already-decoded material, also supported by SVG editors.
            payload = BytesIO()
            with Image.open(path) as material:
                material.save(payload, format='PNG')
            cache[name] = 'data:image/png;base64,'+base64.b64encode(payload.getvalue()).decode('ascii')
        image.set('href',cache[name])
    output.parent.mkdir(parents=True,exist_ok=True)
    ET.ElementTree(root).write(output,encoding='utf-8',xml_declaration=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--layers',type=Path,help='Directory produced by draw_specimen.py')
    parser.add_argument('--species',choices=('helenor','swallowtail'),default='helenor')
    parser.add_argument('--plate',action='store_true',help='Export the original EXUVIA glass composition.')
    args = parser.parse_args()
    if args.species=='swallowtail' and (args.plate or not args.layers):
        parser.error('For a swallowtail, supply its rendered --layers and export the standalone specimen.')
    assemble(args.output,args.layers,args.plate,args.species)
