"""Metric longitudinal sections and exchange schedule."""
import csv
import numpy as np

def draw(branches,T,target):
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="780" font-family="Arial" fill="#ecf6fa">',
         '<rect width="100%" height="100%" fill="#112639"/>',
         '<text x="54" y="52" font-size="28">P-01   /   Pipe survey</text>',
         '<text x="54" y="84" font-size="16">Axial distance from pump face in mm   ·   White dots show observed median radii   ·   Amber marks a gap</text>']
    with (target/"schedule.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow("branch kind length_mm OD_start_mm OD_end_mm A B C median_mm p95_mm leading_gap_mm hall_end_X_m hall_end_Y_m hall_end_Z_m".split())
        for j,(name,row) in enumerate(branches.items()):
            y=258+j*321
            svg.append(f'<text x="54" y="{y-135}" font-size="21">{name} branch</text>')
            for part in row["parts"]:
                a,b=part["start_m"],part["end_m"]
                r,s=part["radii_m"]
                gap=part["leading_gap_m"]
                end=T[:3,:3]@(row["face"]+np.array(row["axis"])*b)+T[:3,3]
                w.writerow([name,part["kind"],round((b-a)*1000,2),round(r*2000,2),round(s*2000,2),*part["views_ABC"],
                           round(part["median_mm"],3),round(part["p95_mm"],3),round(gap*1000,2),*end.round(5)])
                x=64+a*1100
                x2=64+b*1100
                h,l=r*600,s*600
                svg.append(f'<polygon points="{x},{y-h} {x2},{y-l} {x2},{y+l} {x},{y+h}" fill="#126c75" stroke="#74dbcc"/>')
                if gap>.01:
                    svg.append(f'<rect x="{x}" y="{y-h}" width="{gap*1100}" height="{2*h}" fill="#c17d32"/>')
                svg.append(f'<text x="{x+6}" y="{y+5}" font-size="13">{part["kind"]}</text>')
                svg.append(f'<text x="{x2}" y="{y+139}" text-anchor="middle">{b*1000:.0f}</text>')
            for a,r in row["profile"]:
                if a<b:
                    svg.append(f'<circle cx="{64+a*1100}" cy="{y-r*600}" r="2.7" fill="white"/>')
    svg.append('<text x="54" y="757">Outer envelopes only   /   Flow unverified   /   Axial and radial scales differ</text></svg>')
    (target/"sections.svg").write_text("".join(svg),encoding="utf8")
