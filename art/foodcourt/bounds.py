"""Generate solid furniture and walker limits from the same layout as the model."""
from cafe import KIOSKS,POTS


def generate(folder, furniture, cast):
    shapes={}
    nodes=[]
    def box(name,x,z,w,d,h,y=None):
        shape=(round(w,4),round(h,4),round(d,4))
        key=shapes.setdefault(shape,'Box%d'%len(shapes))
        y=h/2 if y is None else y
        nodes.append(f'[node name="{name}" type="CollisionShape3D" parent="Solids"]\n'
                     f'position = Vector3({x:.4f}, {y:.4f}, {z:.4f})\nshape = SubResource("{key}")')
    box("Ground",0,0,16.4,14.4,.22,-.11)
    for i,side in enumerate((-1,1)):
        box("Wall%d"%i,side*8.15,0,.3,14.2,4.7)
        box("Limit%d"%i,0,side*7.15,16,.3,4.7)
    box("Door",6.25,-6.76,3.54,.48,3.47)
    box("Sill",7.80,0,.39,14,.49)
    box("Wainscot",-7.89,1.9,.215,10.2,1.48)
    box("Bar",-1.56,-5.1,12.88,3.8,1.035)
    box("Showcase",-1.35,-3.59,1.41,.774,1.65)
    for i,x in enumerate((-7.15,4.106)):
        box("Garland%d"%i,x,-3.032,.61,.697,4.36)
    for i,(x,z) in enumerate(POTS):
        box("Plant%d"%i,x,z,.515,.515,.57)
    for i,x in enumerate(KIOSKS):
        box("Kiosk%d"%i,x,-1.52,.76,.535,2.067)
    for i,item in enumerate(furniture):
        box(("Table%02d"%(i+1)) if i<7 else ("Chair%02d"%(i-6)),*item)
    for name in ('Guest','Visitor'):
        (x,y,z),yaw=cast[name]
        box(name,x,z,.60,.47,1.69)
    data=['[gd_scene format=3]']
    for dims,key in shapes.items():
        data.append(f'[sub_resource type="BoxShape3D" id="{key}"]\nsize = Vector3{dims}')
    data+=['[node name="Bounds" type="Node3D"]','[node name="Solids" type="StaticBody3D" parent="."]']
    (folder/'bounds.tscn').write_text('\n\n'.join(data+nodes)+'\n')
