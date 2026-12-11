#!/usr/bin/env python3
"""Recopie prix.json dans web/index.html (prix par défaut quand l'appli est hors ligne)."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, 'prix.json'), encoding='utf-8'))
p = os.path.join(ROOT, 'web', 'index.html')
h = open(p, encoding='utf-8').read()
new, n = re.subn(r'/\*PRIX\*/.*?/\*FIN_PRIX\*/', lambda m: '/*PRIX*/' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + '/*FIN_PRIX*/', h, flags=re.S)
if n != 1: raise SystemExit('marqueur /*PRIX*/ introuvable')
open(p, 'w', encoding='utf-8').write(new)
print('prix du', d['maj'], 'embarqués dans web/index.html')
