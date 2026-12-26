"""Independent stroke verification for the simulated yellow dot-matrix plates."""
import zlib
import numpy as np

# Five-column glyphs, expressed as row masks. Include other digits and confusable letters.
GLYPHS = {
    "P":[30,17,17,30,16,16,16], "F":[31,16,16,30,16,16,16],
    "R":[30,17,17,30,20,18,17], "B":[30,17,17,30,17,17,30],
    "0":[14,17,17,17,17,17,14], "1":[4,12,4,4,4,4,14],
    "2":[30,1,1,14,16,16,31], "3":[30,1,1,14,1,1,30],
    "4":[2,6,10,18,31,2,2], "5":[31,16,16,30,1,1,30],
    "6":[14,16,16,30,17,17,14], "7":[31,1,2,4,8,8,8],
    "8":[14,17,17,14,17,17,14], "9":[14,17,17,15,1,1,14]}


def mask(patch):
    w,h=map(int,np.frombuffer(patch[16:24],dtype=">u4"))
    rows=np.frombuffer(zlib.decompress(patch[41:]),np.uint8).reshape(h,1+3*w)
    if rows[:,0].any():
        raise ValueError("Expected project PNG")
    rgb=rows[:,1:].reshape(h,w,3)
    r,g,b=rgb.transpose(2,0,1)
    yellow=(r>140)&(g>120)&(b<100)
    ink=rgb.max(2)<100
    for axis in (0,1):
        ink &= np.maximum.accumulate(yellow,axis)
        ink &= np.flip(np.maximum.accumulate(np.flip(yellow,axis),axis),axis)
    return ink


def scores(glyph,alphabet):
    glyph=glyph[glyph.any(1).nonzero()[0][0]:glyph.any(1).nonzero()[0][-1]+1]
    h,w=glyph.shape
    errors={}
    for c in alphabet:
        grid=(np.array(GLYPHS[c])[:,None] & (1<<np.arange(4,-1,-1)))>0
        grid=grid[:,grid.any(0)]
        template=grid[np.arange(h)*7//h][:,np.arange(w)*grid.shape[1]//w]
        errors[c]=round(float(np.mean(glyph!=template)),5)
    return sorted(errors.items(),key=lambda x:x[1])


def verify(patch):
    if not patch:
        return dict(text=None,reason="Missing crop")
    ink=mask(patch)
    edges=np.flatnonzero(np.diff(np.r_[False,ink.any(0),False]))
    if len(edges)!=8:
        return dict(text=None,reason="Expected four separated glyphs")
    pieces=[ink[:,a:b] for a,b in edges.reshape(4,2)]
    heights=[np.ptp(np.flatnonzero(g.any(1)))+1 for g in pieces]
    if min(heights[0],*heights[2:])<14 or heights[1]>.33*heights[0]:
        return dict(text=None,reason="Unresolved glyph or separator")
    best=[scores(pieces[i],"PFRB" if i==0 else "0123456789")[:2] for i in (0,2,3)]
    text=best[0][0][0]+"-"+best[1][0][0]+best[2][0][0]
    valid=all(a[1]<=.19 and b[1]-a[1]>=.035 for a,b in best)
    return dict(text=text if valid else None,nearest=text,scores=best)
