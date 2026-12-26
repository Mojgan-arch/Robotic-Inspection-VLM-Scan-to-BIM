"""Check the relational order of unlabeled point clusters."""
import numpy as np


def roles(clusters):
    boxes={k:np.percentile(q[:,[0,2]],[1,99],axis=0) for k,q in clusters.items()}
    if len(boxes)!=6 or not np.isfinite(list(boxes.values())).all():
        return {}
    base=min(boxes,key=lambda k:boxes[k][0,1])
    top=max(boxes,key=lambda k:boxes[k][1,1])
    middle=sorted(set(boxes)-{base,top},key=lambda k:boxes[k][:,0].mean())
    if len(middle)!=4:
        return {}
    side,pump,shaft,motor=middle
    def width(k):
        return np.ptp(boxes[k][:,0])
    def height(k):
        return np.ptp(boxes[k][:,1])
    def overlaps(k,j):
        return min(boxes[k][1,0],boxes[j][1,0])>max(boxes[k][0,0],boxes[j][0,0])
    if not (width(base)>width(motor)>width(pump)>width(shaft)
            and height(side)<height(pump) and height(shaft)<height(motor)
            and boxes[base][1,1]<boxes[shaft][0,1]
            and boxes[top][0,1]>boxes[pump][1,1] and overlaps(top,pump)
            and boxes[side][1,0]<boxes[pump][0,0]
            and boxes[pump][1,0]<boxes[shaft][0,0]<boxes[motor][0,0]):
        return {}
    return dict(zip([base,pump,motor,shaft,side,top],
                    ["base","pump_casing","drive_housing","shaft_or_coupling","side_connector","upper_connector"]))


def qualify(geometry,topology,wide,close):
    return bool(geometry is True and topology and (wide or close))
