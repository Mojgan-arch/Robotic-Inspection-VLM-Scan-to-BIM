"""World-space shot layout in metres for the recorded P-01 walk."""
def shot(label,t,x,y):
    if label=="Follow":
        return (x+2.12,y+.92-.24*t,.69),(x-1.42,y-.94,.35)
    if label=="Turn":
        return (x+1.12,19.23,1.18),(x+1.44,y-2.85,.72)
    if label=="Approach":
        return (.85+.60*t,1.54,2.23),(3.38+.35*t,7.30,.84)
    if label=="A":
        return (8.28,6.37,1.09),(4.2,7.79,.837)
    if label=="C":
        return (8.46,6.66,1.55),(4.28,7.55,.80)
    raise ValueError(label)




