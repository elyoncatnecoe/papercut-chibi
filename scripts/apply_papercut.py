#!/usr/bin/env python3
"""Apply paper-cut filters and paper texture to any SVG.

Design-unit note: filter lengths are calibrated for a face width of 419 units.
Pass --face-width with your SVG's face width (in viewBox units) to scale shadows,
edge thickness and paper grain automatically.
"""
import argparse, json, re, sys
from pathlib import Path
from xml.etree import ElementTree as ET

NS = 'http://www.w3.org/2000/svg'
XLINK = 'http://www.w3.org/1999/xlink'
ET.register_namespace('', NS)
ET.register_namespace('xlink', XLINK)

LEVELS = {
    'fine':  dict(blur=0.82, dx=0.05, dy=1.45, shadow=0.32, cut_dx=0.30, cut_dy=0.72, cut_op=0.46, lip=0.61),
    'lift':  dict(blur=1.80, dx=1.10, dy=3.60, shadow=0.34, cut_dx=0.30, cut_dy=1.10, cut_op=0.46, lip=0.61),
    'float': dict(blur=3.70, dx=2.60, dy=7.40, shadow=0.38, cut_dx=0.30, cut_dy=1.60, cut_op=0.46, lip=0.61),
}
SHADOW_COLOR = '#392031'
CUT_COLOR = '#633d43'
LIP_COLOR = '#fff8dc'
BASE_FACE_WIDTH = 419.0


def filter_defs(scale=1.0, include_paper=True):
    s = max(0.01, float(scale))
    out = []
    for name, p in LEVELS.items():
        out.append(f'''<filter id="{name}" x="-35%" y="-45%" width="170%" height="200%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation="{p['blur']*s:.3f}" result="soft"/>
  <feOffset in="soft" dx="{p['dx']*s:.3f}" dy="{p['dy']*s:.3f}" result="cast"/>
  <feFlood flood-color="{SHADOW_COLOR}" flood-opacity="{p['shadow']}"/>
  <feComposite in2="cast" operator="in" result="shadow"/>
  <feOffset in="SourceAlpha" dx="{p['cut_dx']*s:.3f}" dy="{p['cut_dy']*s:.3f}" result="thickness"/>
  <feFlood flood-color="{CUT_COLOR}" flood-opacity="{p['cut_op']}"/>
  <feComposite in2="thickness" operator="in" result="cut"/>
  <feComposite in="SourceAlpha" in2="thickness" operator="out" result="top"/>
  <feFlood flood-color="{LIP_COLOR}" flood-opacity="{p['lip']}"/>
  <feComposite in2="top" operator="in" result="lip"/>
  <feMerge><feMergeNode in="shadow"/><feMergeNode in="cut"/><feMergeNode in="SourceGraphic"/><feMergeNode in="lip"/></feMerge>
</filter>''')
    if include_paper:
        f1 = 0.52 / s; f2 = 0.65 / s; f3 = 0.085 / s; f4 = 0.38 / s
        out.append(f'''<filter id="paper" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB">
  <feTurbulence type="fractalNoise" baseFrequency="{f1:.4f} {f2:.4f}" numOctaves="3" seed="16" result="tooth"/>
  <feTurbulence type="fractalNoise" baseFrequency="{f3:.4f} {f4:.4f}" numOctaves="2" seed="71" result="fibers"/>
  <feComposite in="tooth" in2="fibers" operator="arithmetic" k2=".67" k3=".33"/>
  <feColorMatrix type="matrix" values="1.9 1.1 0 0 -1  1.9 1.1 0 0 -1  1.9 1.1 0 0 -1  0 0 0 0 1"/>
  <feComposite in2="SourceGraphic" operator="in" result="pulp"/>
  <feComposite in="SourceGraphic" in2="pulp" operator="arithmetic" k2=".918" k3=".082"/>
</filter>''')
    return out


def local(tag):
    return tag.split('}')[-1]


def find_by_id(root, eid):
    for el in root.iter():
        if el.get('id') == eid:
            return el
    return None


def wrap_element(root, el, filt):
    for parent in root.iter():
        for idx, child in enumerate(list(parent)):
            if child is el:
                g = ET.Element(f'{{{NS}}}g')
                g.set('filter', f'url(#{filt})')
                parent.remove(child)
                g.append(child)
                parent.insert(idx, g)
                return True
    return False


def validate(svg):
    root = ET.fromstring(svg)
    ids = [n.get('id') for n in root.iter() if n.get('id')]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    refs = set(re.findall(r'url\(#([\w.-]+)\)', svg)) | set(re.findall(r'(?:xlink:)?href="#([\w.-]+)"', svg))
    missing = sorted(refs - set(ids))
    return root, dup, missing


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--in', dest='inp', required=True, help='input SVG')
    ap.add_argument('--out', required=True, help='output SVG; PNG is written beside it')
    ap.add_argument('--face-width', type=float, default=None, help='face width in viewBox units (default: 419 -> scale 1)')
    ap.add_argument('--scale', type=float, default=None, help='explicit filter scale (overrides --face-width)')
    ap.add_argument('--map', default=None, help='JSON mapping {element_id: "fine"|"lift"|"float"} or {"filters": {...}}')
    ap.add_argument('--wrap-id', default=None, help='optional element id to receive the paper filter (default: wrap all root artwork)')
    ap.add_argument('--no-paper', action='store_true', help='skip the global paper texture filter')
    ap.add_argument('--no-render', action='store_true', help='do not render PNG with resvg')
    args = ap.parse_args()

    scale = args.scale if args.scale is not None else (args.face_width / BASE_FACE_WIDTH if args.face_width else 1.0)
    root = ET.parse(args.inp).getroot()
    # inject defs
    defs = root.find(f'{{{NS}}}defs')
    if defs is None:
        defs = ET.Element(f'{{{NS}}}defs')
        root.insert(0, defs)
    existing_ids = {n.get('id') for n in defs.iter() if n.get('id')}
    for frag in filter_defs(scale, include_paper=not args.no_paper):
        el = ET.fromstring(frag)
        if el.get('id') in existing_ids:
            continue
        defs.append(el)
    # wrap mapped elements
    mapping = {}
    if args.map:
        raw = json.loads(Path(args.map).read_text(encoding='utf-8'))
        mapping = raw.get('filters', raw) if isinstance(raw, dict) else {}
    for eid, level in mapping.items():
        if level not in LEVELS:
            print(f'[skip] {eid}: unknown level {level}', file=sys.stderr); continue
        el = find_by_id(root, eid)
        if el is None:
            print(f'[skip] id not found: {eid}', file=sys.stderr); continue
        wrap_element(root, el, level)
    # global paper texture
    if not args.no_paper:
        if args.wrap_id:
            target = find_by_id(root, args.wrap_id)
            if target is not None:
                wrap_element(root, target, 'paper')
        else:
            g = ET.Element(f'{{{NS}}}g')
            g.set('id', 'papercut-paper')
            g.set('filter', 'url(#paper)')
            for child in list(root):
                if local(child.tag) in ('defs', 'title', 'desc', 'metadata', 'style'):
                    continue
                root.remove(child); g.append(child)
            root.append(g)
    svg_text = ET.tostring(root, encoding='unicode')
    root2, dup, missing = validate(svg_text)
    if dup: raise SystemExit(f'duplicate SVG ids: {dup}')
    if missing: raise SystemExit(f'missing SVG references: {missing}')
    out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg_text, encoding='utf-8')
    print(f'SVG written: {out}  (filter scale={scale:.3f}, ids unique, refs OK)')
    if not args.no_render:
        try:
            import resvg_py
        except Exception as e:
            raise SystemExit(f'resvg_py is required for PNG output (or pass --no-render): {e}')
        png = resvg_py.svg_to_bytes(svg_string=svg_text)
        png_path = out.with_suffix('.png'); png_path.write_bytes(png)
        print(f'PNG written: {png_path}')


if __name__ == '__main__':
    main()
