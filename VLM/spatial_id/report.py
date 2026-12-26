def report(data):
    html = """<!doctype html><meta charset=utf-8><title>Spatial identification</title>
    <style>body{background:#102335;color:white;font:18px system-ui;margin:6%}
    svg{width:100%;background:#19344a}td,th{padding:10px;text-align:left}a{color:cyan}</style>
    <h1>Spatial identification | Hall v07</h1>"""
    html += f"<h2>Simulation match: {data['match']} &middot; geometry check: {data['simulation_check']}</h2>"
    html += f"<p>Reviewer completion: {data['inspection']['complete']} &middot; Post-run reference only</p>"
    html += '<svg viewBox="0 0 960 150" fill="white">'
    for tag,(x,y) in data["anchors_m"].items():
        html += f'<circle cx="{30*x}" cy="{75-30*(y-7.5)}" r="7"/><text x="{30*x-20}" y="45">{tag}</text>'
    for x,y in data["observed_xy_m"]:
        html += f'<circle cx="{30*x}" cy="{75-30*(y-7.5)}" fill="orange" r="4"/>'
    html += '</svg><p>White = IFC front-edge midpoints. Orange = three overlapping estimates. Scale 30 SVG units/m.</p>'
    html += '<table><tr><th>Distance (m)<th>A<th>B<th>C'
    for tag, values in data["distances_m"].items():
        html += f"<tr><td>{tag}" + "".join(f"<td>{x:.3f}" for x in values)
    html += '</table><p>Local surface agreement within 30 mm after pedestal alignment. This does not measure condition or completeness of unseen surfaces.</p>'
    for name,row in data["components"].items():
        html += f"<p>{name} &middot; {row['passed']}</p>"
    return html + '<a href="result.json">Metrics</a> | <a href="../../vlm/verification/index.html">Review images</a>'


