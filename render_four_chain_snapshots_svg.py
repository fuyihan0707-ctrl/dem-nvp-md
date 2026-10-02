#!/usr/bin/env python3
"""Render projected chain-coloured GRO snapshots as SVG."""
from pathlib import Path
def read(path):
 r=path.read_text().splitlines();n=int(r[1]);a=[]
 for s in r[2:2+n]: a.append((s[10:15].strip(),float(s[20:28]),float(s[28:36])))
 return a,[float(x) for x in r[2+n].split()[:2]]
paths=[Path('/private/tmp/dem_nvp_10C_final.gro'),Path('/private/tmp/dem_nvp_50C_final.gro')]; titles=['10 C final frame','50 C final frame']; cs=['#d73027','#4575b4','#1a9850','#984ea3'];ps=[]
for p,title in zip(paths,titles):
 a,b=read(p);q=[f'<text x="250" y="28" text-anchor="middle" font-size="17">{title}</text><rect x="35" y="45" width="420" height="420" fill="white" stroke="black"/>']
 for _,x,y in [z for z in a[1648:] if z[0]=='O']:q.append(f'<circle cx="{35+420*x/b[0]:.2f}" cy="{465-420*y/b[1]:.2f}" r="1" fill="#8ab6d6" opacity=".18"/>')
 for i,c in enumerate(cs):
  for _,x,y in a[i*412:(i+1)*412]:q.append(f'<circle cx="{35+420*x/b[0]:.2f}" cy="{465-420*y/b[1]:.2f}" r="2" fill="{c}" opacity=".82"/>')
 ps.append(''.join(q))
svg='<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="520"><rect width="100%" height="100%" fill="#fafafa"/><g>'+ps[0]+'</g><g transform="translate(520,0)">'+ps[1]+'</g><text x="520" y="505" text-anchor="middle" font-size="13">colours: polymer chains 1–4; pale blue: water oxygen; xy projection</text></svg>'
out=Path(__file__).resolve().parent/'four_chain_10C_50C_final_snapshots.svg';out.write_text(svg);print(out)
