import math
W,H=1600,480
CX,CY=800,240
BLUE="#096ff5"

def glyph(kind,s):
    """24x24 glyph scaled into a tile of size s, centred at 0,0; returns svg group string."""
    k=s*0.46/24
    base=f'transform="scale({k:.4f}) translate(-12 -12)" fill="none" stroke="{BLUE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    body={
     "prompt":'<path d="M6 7l6 5-6 5"/><path d="M13.5 17.5H19"/>',
     "bars":'<path d="M6 18V12M12 18V6M18 18V10"/>',
     "grid":'<rect x="4.5" y="4.5" width="6" height="6" rx="1.6"/><rect x="13.5" y="4.5" width="6" height="6" rx="1.6"/><rect x="4.5" y="13.5" width="6" height="6" rx="1.6"/><rect x="13.5" y="13.5" width="6" height="6" rx="1.6" fill="%s" fill-opacity=".18"/>'%BLUE,
     "dots":'<circle cx="6.5" cy="16" r="2"/><circle cx="12" cy="12" r="2.6"/><circle cx="17.5" cy="7.5" r="3.2"/>',
     "chip":'<rect x="7" y="7" width="10" height="10" rx="2"/><path d="M10 3.5V7M14 3.5V7M10 17v3.5M14 17v3.5M3.5 10H7M3.5 14H7M17 10h3.5M17 14h3.5"/>',
     "node":'<circle cx="12" cy="12" r="2.6"/><circle cx="5.5" cy="6" r="1.6"/><circle cx="18.5" cy="6" r="1.6"/><circle cx="12" cy="19.5" r="1.6"/><path d="M10 10.2L6.6 7.1M14 10.2l3.4-3.1M12 14.6v3.3"/>',
     "angle":'<path d="M9 7l-5 5 5 5M15 7l5 5-5 5"/>',
     "layers":'<path d="M12 4.5l8 4-8 4-8-4z"/><path d="M4 12.5l8 4 8-4M4 16.5l8 4 8-4" stroke-opacity=".55"/>',
     "chat":'<path d="M5 6h14a1 1 0 0 1 1 1v8a1 1 0 0 1-1 1h-7l-4 3.5V16H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1z"/>',
     "shield":'<path d="M12 4l7 2.6v5c0 4-2.8 7-7 8.4-4.2-1.4-7-4.4-7-8.4v-5z"/><path d="M9 12l2 2 4-4"/>',
    }[kind]
    return f'<g {base}>{body}</g>'

# (x, y, size, glyph) ; right side is a hand-mirrored variation
tiles=[
 (585,118,66,"prompt"),(478,286,86,"layers"),(366,138,98,"grid"),(262,318,64,"dots"),
 (188,196,84,"chip"),(78,96,58,"node"),(96,372,60,"angle"),(452,420,52,"bars"),(300,52,48,"shield"),
 (1010,352,70,"chat"),(1128,150,92,"layers"),(1226,330,66,"node"),
 (1330,200,86,"grid"),(1470,110,60,"prompt"),(1506,356,62,"bars"),(1130,432,50,"dots"),(1270,48,50,"angle"),
]
defs=f'''
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#eef1f5"/></linearGradient>
  <radialGradient id="glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{BLUE}" stop-opacity=".16"/><stop offset=".55" stop-color="{BLUE}" stop-opacity=".05"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
  <linearGradient id="tile" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".6" stop-color="#eaeef3"/><stop offset="1" stop-color="#d3dae3"/></linearGradient>
  <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#c3ccd8"/></linearGradient>
  <filter id="sh" x="-40%" y="-40%" width="180%" height="190%"><feDropShadow dx="0" dy="9" stdDeviation="9" flood-color="#2b3a52" flood-opacity=".16"/></filter>
  <pattern id="dots" width="32" height="32" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="#b9c3d0" fill-opacity=".5"/></pattern>
  <radialGradient id="fade" cx="50%" cy="50%" r="60%"><stop offset=".35" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="1"/></radialGradient>
</defs>'''
out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Komuta Stack">',defs,
     f'<rect width="{W}" height="{H}" fill="url(#bg)"/>',
     f'<rect width="{W}" height="{H}" fill="url(#dots)"/>',
     f'<rect width="{W}" height="{H}" fill="url(#fade)" opacity=".0"/>']
# orbits
for r in (175,300,430,570):
    out.append(f'<circle cx="{CX}" cy="{CY}" r="{r}" fill="none" stroke="#c9d2de" stroke-opacity=".55" stroke-width="1.2" stroke-dasharray="2 7"/>')
out.append(f'<circle cx="{CX}" cy="{CY}" r="330" fill="url(#glow)"/>')
# connectors: each line meets the hub ring at the point that faces its tile
for (x,y,s_,g) in tiles:
    dx=CX-x; dy=CY-y; d=math.hypot(dx,dy); ux,uy=dx/d,dy/d
    ex=CX-118*ux; ey=CY-118*uy
    c1=(x+dx*0.45,y+dy*0.02); c2=(ex-ux*120,ey-uy*120)
    out.append(f'<path d="M{x} {y} C{c1[0]:.0f} {c1[1]:.0f} {c2[0]:.0f} {c2[1]:.0f} {ex:.0f} {ey:.0f}" fill="none" stroke="{BLUE}" stroke-opacity=".30" stroke-width="1.4"/>')
    out.append(f'<circle cx="{ex:.0f}" cy="{ey:.0f}" r="2.6" fill="{BLUE}" fill-opacity=".6"/>')
# tiles
for (x,y,s,g) in tiles:
    rx=s*0.27
    out.append(f'<g transform="translate({x} {y})"><g filter="url(#sh)"><rect x="{-s/2}" y="{-s/2}" width="{s}" height="{s}" rx="{rx:.1f}" fill="url(#tile)" stroke="url(#edge)" stroke-width="1.4"/></g>'
               f'<path d="M{-s/2+rx:.1f} {-s/2+1.2} H{s/2-rx:.1f}" stroke="#fff" stroke-width="1.6" stroke-linecap="round" opacity=".9"/>'
               f'{glyph(g,s)}</g>')
    out.append(f'<circle cx="{x}" cy="{y}" r="0" />')
# hub: halo + logo
out.append(f'<circle cx="{CX}" cy="{CY}" r="118" fill="#fff" fill-opacity=".72" stroke="#d9e0ea" stroke-width="1.2"/>')
out.append(f'<circle cx="{CX}" cy="{CY}" r="118" fill="none" stroke="{BLUE}" stroke-opacity=".22" stroke-width="1.4"/>')
s=0.62
out.append(f'<g transform="translate({CX-86.35*s:.1f} {CY-77.9*s:.1f}) scale({s})" fill="{BLUE}" fill-rule="evenodd">'
 '<path d="M100.2.5 26.8 78.4l72.1 77.4h54.3L80.6 77.6 153.7.5Z"/>'
 '<path d="M41.3 0H0v155.6h41.7v-43.4l-31-33.7 30.6-34.1Z"/>'
 '<path d="M120.9 50.9 143.8 77.3 120.9 103.7H148.3L172.7 77.3 148.3 50.9Z"/></g>')
out.append('</svg>')
open('komuta-stack-banner.svg','w')  # run: python3 make_banner.py, then copy the svg to every repo's assets/.write('\n'.join(out))
