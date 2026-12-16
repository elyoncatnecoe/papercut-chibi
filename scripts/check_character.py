#!/usr/bin/env python3
"""Validate quantified chibi / papercut proportions and palette from a JSON config.

All lengths are in face-width units (F = face width = 1). Values can be copied from
assets/base_body_metrics.json or measured in your design coordinates then divided by F.
"""
import argparse, json, math, re, sys
from pathlib import Path
from xml.etree import ElementTree as ET

DEFAULT_THRESHOLDS = {
    'eye_gap_over_lash': [1.03, 1.28],       # inner lash gap / single lash width
    'outer_lash_margin_min': 0.035,           # face edge to outer lash
    'eye_center_y_ratio': [0.66, 0.76],       # eye center y / face height
    'mouth_center_y_ratio': [0.86, 0.93],     # mouth center y / face height
    'mouth_chin_gap_min': 0.065,              # face-width units
    'neck_visible_height_min': 0.10,          # face-width units
    'shoe_width_over_foot': [1.10, 1.35],
    'body_height_ratio': [2.00, 3.10],        # total height (feet y) / face height
    'palette_saturation': [0.12, 0.35],
    'palette_luminance': [140, 205],
    'pure_white_max': 0.02,
    'pure_black_max': 0.02,
}


def check_svg(path):
    svg = Path(path).read_text(encoding='utf-8')
    root = ET.fromstring(svg)
    ids = [n.get('id') for n in root.iter() if n.get('id')]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    refs = set(re.findall(r'url\(#([\w.-]+)\)', svg)) | set(re.findall(r'(?:xlink:)?href="#([\w.-]+)"', svg))
    missing = sorted(refs - set(ids))
    return {'ids': len(ids), 'duplicates': dup, 'missing_refs': missing, 'ok': not dup and not missing}


def palette_from_png(path):
    try:
        from PIL import Image
        import numpy as np
    except Exception as e:
        return {'error': f'Pillow/numpy required: {e}'}
    im = Image.open(path).convert('RGBA')
    arr = np.asarray(im).astype(float) / 255.0
    a = arr[..., 3] > 0.5
    if not a.any(): return {'error': 'image is fully transparent'}
    rgb = arr[..., :3][a]
    mx = rgb.max(axis=1); mn = rgb.min(axis=1)
    sat = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
    lum = rgb @ np.array([0.299, 0.587, 0.114]) * 255.0
    white = ((rgb.min(axis=1) > 0.97)).mean()
    black = ((rgb.max(axis=1) < 0.03)).mean()
    return {'sat_mean': round(float(sat.mean()), 3), 'lum_mean': round(float(lum.mean()), 1),
            'pure_white_share': round(float(white), 4), 'pure_black_share': round(float(black), 4)}


def in_range(v, lo, hi):
    return lo <= v <= hi


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--config', required=True, help='JSON measurements in face-width units')
    ap.add_argument('--svg', default=None, help='optional SVG to check ids/references')
    ap.add_argument('--png', default=None, help='optional PNG to compute palette metrics')
    ap.add_argument('--out', default=None, help='optional JSON report path')
    args = ap.parse_args()
    cfg = json.loads(Path(args.config).read_text(encoding='utf-8'))
    th = dict(DEFAULT_THRESHOLDS); th.update(cfg.get('thresholds', {}))
    face_h = float(cfg.get('face_height', 0.94))
    eye = cfg.get('eye', {}); mouth = cfg.get('mouth', {}); neck = cfg.get('neck', {})
    shoe = cfg.get('shoe', {}); body = cfg.get('body', {})
    palette = dict(cfg.get('palette', {}))
    if args.png:
        pm = palette_from_png(args.png)
        if 'error' not in pm: palette.update(pm)

    checks = []
    def add(name, value, ok, rule, level='error'):
        checks.append({'name': name, 'value': value, 'rule': rule, 'status': 'pass' if ok else level})

    # eye spacing
    lw = eye.get('lash_width'); gap = eye.get('inner_lash_gap')
    if lw and gap:
        r = gap / lw
        lo, hi = th['eye_gap_over_lash']
        add('eye_gap_over_lash', round(r, 3), in_range(r, lo, hi), f'{lo} - {hi} x lash width')
    if 'outer_lash_margin' in eye:
        add('outer_lash_margin', eye['outer_lash_margin'], eye['outer_lash_margin'] >= th['outer_lash_margin_min'], f'>= {th["outer_lash_margin_min"]} F')
    if 'center_y' in eye:
        r = eye['center_y'] / face_h
        lo, hi = th['eye_center_y_ratio']
        add('eye_center_y_ratio', round(r, 3), in_range(r, lo, hi), f'{lo} - {hi} x face height')
    # mouth
    if 'center_y' in mouth:
        r = mouth['center_y'] / face_h
        lo, hi = th['mouth_center_y_ratio']
        add('mouth_center_y_ratio', round(r, 3), in_range(r, lo, hi), f'{lo} - {hi} x face height')
        if 'chin_y' in mouth:
            add('mouth_chin_gap', round(mouth['chin_y'] - mouth['center_y'], 3), mouth['chin_y'] - mouth['center_y'] >= th['mouth_chin_gap_min'], f'>= {th["mouth_chin_gap_min"]} F')
    # neck
    if 'visible_height' in neck:
        add('neck_visible_height', neck['visible_height'], neck['visible_height'] >= th['neck_visible_height_min'], f'>= {th["neck_visible_height_min"]} F')
    # shoes
    if shoe.get('foot_width') and shoe.get('width'):
        r = shoe['width'] / shoe['foot_width']
        lo, hi = th['shoe_width_over_foot']
        add('shoe_width_over_foot', round(r, 3), in_range(r, lo, hi), f'{lo} - {hi} x foot width')
    # body
    if 'height_ratio' in body:
        lo, hi = th['body_height_ratio']
        add('body_height_ratio', body['height_ratio'], in_range(body['height_ratio'], lo, hi), f'{lo} - {hi} (total height / face height)')
    # palette
    if 'sat_mean' in palette:
        lo, hi = th['palette_saturation']
        add('palette_saturation', palette['sat_mean'], in_range(palette['sat_mean'], lo, hi), f'{lo} - {hi}')
    if 'lum_mean' in palette:
        lo, hi = th['palette_luminance']
        add('palette_luminance', palette['lum_mean'], in_range(palette['lum_mean'], lo, hi), f'{lo} - {hi}')
    if 'pure_white_share' in palette:
        add('pure_white_share', palette['pure_white_share'], palette['pure_white_share'] <= th['pure_white_max'], f'<= {th["pure_white_max"]}')
    if 'pure_black_share' in palette:
        add('pure_black_share', palette['pure_black_share'], palette['pure_black_share'] <= th['pure_black_max'], f'<= {th["pure_black_max"]}')

    svg_report = None
    if args.svg:
        svg_report = check_svg(args.svg)
        add('svg_ids_and_refs', svg_report, svg_report['ok'], 'unique ids, no missing references')

    passed = sum(1 for c in checks if c['status'] == 'pass')
    failed = [c for c in checks if c['status'] != 'pass']
    report = {'score': round(100.0 * passed / max(1, len(checks)), 1), 'passed': passed, 'total': len(checks),
              'failed': failed, 'checks': checks, 'palette_used': palette, 'svg': svg_report}
    text = json.dumps(report, ensure_ascii=False, indent=1)
    print(text)
    if args.out:
        Path(args.out).write_text(text, encoding='utf-8')
    if failed:
        sys.exit(1)


if __name__ == '__main__':
    main()
