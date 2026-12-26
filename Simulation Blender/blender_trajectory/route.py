from animate import read,pose
from prepare import OUT

rows,meta = read(OUT)
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="630" viewBox="0 0 1000 630">',
       '<rect width="100%" height="100%" fill="#102337"/><g font-family="Arial" fill="#ecf6ff">',
       '<text x="45" y="46" font-size="24">Go2   /   Pump 01 inspection</text>',
       '<text x="45" y="75">Simulated odometry   ·   Hall coordinates in metres   ·   +Y up</text>']
def panel(transform,detail):
    for run,color in enumerate(("#56d7ca","#ffbd60")):
        points = [transform(*pose(r)[:2]) for r in rows if int(r["run"])==run]
        xy = " ".join(f"{x:.2f},{y:.2f}" for x,y in points)
        svg.append(f'<polyline points="{xy}" stroke="{color}" stroke-width="3" fill="none"/>')
    for key,i in dict(Start=1,**meta["events"]).items():
        if key=="RESUME_CUT" or (detail and key=="Start") or (not detail and key in ("scan_B","scan_C")):
            continue
        x,y = transform(*pose(rows[i-1])[:2])
        label = key[-1] if detail else ("Start" if key=="Start" else "A / B / C")
        svg.append(f'<circle cx="{x}" cy="{y}" r="5" fill="#fff"/><text x="{x-9}" y="{y-15}">{label}</text>')
for i in range(5):
    val = i*5
    x,y = 50+val*23,560-val*23
    svg.append(f'<path d="M{x} 100V560 M50 {y}H510" stroke="#30495c"/><text x="{x}" y="584">{val}</text><text x="22" y="{y}">{val}</text>')
panel(lambda x,y:(50+23*x,560-23*y),False)
svg.append('<text x="590" y="145" font-size="20">Inspection detail</text><clipPath id="crop"><rect x="580" y="170" width="380" height="250"/></clipPath><g clip-path="url(#crop)">')
panel(lambda x,y:(630+(x-2.9)*325,365-(y-5.6)*325),True)
svg.append('</g><text x="590" y="475" fill="#56d7ca">Original run</text><text x="590" y="505" fill="#ffbd60">Resumed run</text><text x="590" y="545">Gap between runs omitted</text></g></svg>')
(OUT/"route.svg").write_text("".join(svg),encoding="utf-8")
