# -*- coding: utf-8 -*-
"""统计 src/Lang 下各语言包相对 zh-CN 缺失的键"""
import json, os, sys

lang_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src', 'Lang')
if not os.path.isdir(lang_dir):
    # fallback: run from repo root
    lang_dir = r'C:\Users\lcm_m\PycharmProjects\yunmonote\src\Lang'
files = sorted(os.listdir(lang_dir))
ref = json.load(open(os.path.join(lang_dir, 'zh-CN.json'), encoding='utf-8'))


def keys(d, prefix=''):
    out = set()
    for k, v in d.items():
        kk = prefix + k
        if isinstance(v, dict):
            out |= keys(v, kk + '.')
        else:
            out.add(kk)
    return out


ref_keys = keys(ref)
print('zh-CN top-level keys:', len(ref), '| total leaf keys:', len(ref_keys))
out_lines = []
for f in files:
    if f == 'zh-CN.json':
        continue
    d = json.load(open(os.path.join(lang_dir, f), encoding='utf-8'))
    k = keys(d)
    missing = ref_keys - k
    extra = k - ref_keys
    line = f'{f}: top={len(d)} leaf={len(k)} missing={len(missing)} extra={len(extra)}'
    print(line)
    out_lines.append(line)
    if missing:
        print('   missing sample:', sorted(missing)[:20])
    if extra:
        print('   extra:', sorted(extra))
with open(os.path.join(os.environ.get('TEMP', '.'), 'lang_stats.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(out_lines))
