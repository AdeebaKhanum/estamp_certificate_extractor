# -*- coding: utf-8 -*-
with open('app.py', 'r', encoding='utf-8') as f:
    cur = f.read()

with open('app.py.bak_hero', 'r', encoding='utf-8') as f:
    bak = f.read()

bak_hero_start = bak.find('PARTICLE_HERO_HTML = """')
bak_else = bak.find('    else:\n        # ── Dedicated Authentication Portal')

cur_hero_start = cur.find('PARTICLE_HERO_HTML = """')
cur_else = cur.find('    else:\n        # ── Dedicated Authentication Portal')

if -1 in (bak_hero_start, bak_else, cur_hero_start, cur_else):
    print("Error: Boundary markers not found!")
else:
    new_app = cur[:cur_hero_start] + bak[bak_hero_start:bak_else] + cur[cur_else:]
    with open('app.py', 'w', encoding='utf-8') as f:
        f.write(new_app)
    print("Successfully restored landing page from app.py.bak_hero!")
