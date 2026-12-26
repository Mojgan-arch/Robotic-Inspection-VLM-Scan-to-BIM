"""Plan preview for the rectangular v07 shell."""
from register import DEST, bounds, ifc

def draw():
    f=ifc.open(str(DEST/"Hall_P01.ifc"))
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 760" width="1040" height="760" font-family="Arial">',
         '<rect width="1040" height="760" fill="#102535"/>',
         '<text x="70" y="52" fill="white" font-size="26">P-01   /   Hall v07     ·     30 × 20 m</text>',
         '<rect x="70" y="80" width="900" height="600" fill="#eaf1f3"/>']
    for i in range(1,6):
        svg.append(f'<path d="M{70+150*i} 80v600" stroke="#bccfd6"/>')
    for i in range(1,4):
        svg.append(f'<path d="M70 {80+150*i}h900" stroke="#bccfd6"/>')
    for obj in f.by_type("IfcWall")+f.by_type("IfcBuildingElementProxy"):
        lo,hi=bounds(obj)
        w,h,_=(hi-lo)*30
        color="#526f80" if obj.is_a("IfcWall") else "#e86c32" if obj.Name=="base" else "#126659"
        svg.append(f'<rect x="{70+30*lo[0]}" y="{680-30*hi[1]}" width="{w}" height="{h}" fill="{color}"/>')
    svg.extend(['<text x="270" y="450" fill="#102535" font-size="21">P-01 · Registered assembly</text>',
                '<text x="70" y="725" fill="white" font-size="17">Origin (0, 0) lower left   /   +X right   /   +Y up   /   5 m grid   /   Component bounding boxes</text></svg>'])
    (DEST/"plan.svg").write_text("".join(svg),encoding="utf8")

if __name__=="__main__":
    draw()
