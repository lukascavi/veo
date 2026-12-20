"""Kameramast am Spielfeldrand (Hoehe Mittellinie) mit zwei Ebenen:
  je Ebene eine AKASO EK7000 (170 Grad, 60 x 42 x 31 mm) in der Mitte und zwei Jadfezy K-06 (140 Grad) links/rechts auf einer Querschiene.
  Stativ walimex Jumbo 730 cm AIR, hier nur so weit ausgezogen, dass die obere Schiene darauf sitzt.
Bildwinkel = Herstellerangaben, als Diagonale des 16:9-Bildes angenommen; Abbildung gleichmaessig (r = f*theta).
Eigene Collection 'Kamera'. Einstellungen hier oben, danach Alt+P."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
POS=(0.,-39.)            # 5 m hinter der Seitenlinie, Mittellinie
MONO_WINKEL=170.0        # AKASO EK7000
PAAR_WINKEL=140.0        # Jadfezy K-06
#        Hoehe  Mono-Neigung  Paar-Schwenk  Paar-Neigung   (m / Grad)
EBENEN=[(6.80,  30.0,         37.5,         32.5),
        (4.80,  30.0,         40.0,         27.5)]
ABSTAND=.24              # m zwischen den beiden K-06
RES=(1920,1080)
W,H=36.0,20.25           # 16:9, normiert auf 36 mm Breite

def project(cam,pts):
    """Weltpunkte -> Bildkoordinaten 0..1"""
    q=(np.linalg.inv(np.array(cam.matrix_world))@np.c_[pts,np.ones(len(pts))].T).T[:,:3]; q/=np.linalg.norm(q,axis=1,keepdims=True)
    r=-np.arccos(np.clip(-q[:,2],-1,1))/cam.data.fisheye_polynomial_k1; a=np.arctan2(q[:,1],q[:,0]); w=cam.data.sensor_width
    return np.c_[.5+r*np.cos(a)/w,.5+r*np.sin(a)/(w*9/16)]

def _cyl(v,f,a,b,ra,rb,n=24):
    a,b=Vector(a),Vector(b); q=(b-a).to_track_quat('Z','Y'); k0=len(v)
    for p,r in ((a,ra),(b,rb)):
        for k in range(n): v.append(tuple(p+q@Vector((r*math.cos(2*math.pi*k/n),r*math.sin(2*math.pi*k/n),0))))
    f+=[(k0+k,k0+(k+1)%n,k0+n+(k+1)%n,k0+n+k) for k in range(n)]+[tuple(range(k0+n-1,k0-1,-1)),tuple(range(k0+n,k0+2*n))]

def _box(v,f,x0,x1,y0,y1,z0,z1):
    k=len(v); v+=[(x,y,q) for q in (z0,z1) for (x,y) in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
    f+=[tuple(k+i for i in t) for t in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]

def _mat(n,rgb,rough,metal=0.):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n)
    if m.node_tree is None: m.use_nodes=True
    b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; m.diffuse_color=(*rgb,1); return m

def main():
    sc=bpy.context.scene; col=bpy.data.collections.get('Kamera')
    if col is None: col=bpy.data.collections.new('Kamera'); sc.collection.children.link(col)
    for o in list(col.objects):
        if o.name.startswith(('Kamera_','Stativ','Umland')):
            d=o.data; bpy.data.objects.remove(o,do_unlink=True)
            if d.users==0: bpy.data.batch_remove([d])
    def ob(n,v,f,m,parent=None):
        me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.materials.append(m); me.update(); o=bpy.data.objects.new(n,me); col.objects.link(o); o.parent=parent; return o
    # Wiese bis zum Horizont (Loch unter dem Platz)
    v=[(60*k[0],41*k[1],-.02) for k in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(i,j,-.02) for i,j in ((-900,-900),(900,-900),(900,900),(-900,900))]
    ob('Umland',v,[(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],_mat('Umland',(.045,.115,.035),.95))
    blk=_mat('Kamera_Schwarz',(.015,.015,.018),.4); grau=_mat('Kamera_Grau',(.22,.22,.24),.35,.5); glas=_mat('Kamera_Glas',(.01,.012,.03),.05); salu=_mat('Stativ_Schwarz',(.025,.025,.028),.35,.6)
    SU=.075; top=EBENEN[0][0]-SU-.02; v=[];f=[]          # Schiene liegt SU unter den Objektiven
    hub=1.19; rf=.79                                   # Schenkellaenge 1,38 m, Standflaeche 1,58 m
    for a in (90,210,330):
        c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); P=lambda r,z:(r*c,r*s,z)
        _cyl(v,f,P(.05,hub),P(rf,.02),.0125,.0125); _cyl(v,f,P(.04,.42),P(.42,hub-.5*(hub-.02)),.009,.009); _cyl(v,f,P(rf-.03,.045),P(rf,.0),.018,.018)
    _cyl(v,f,(0,0,hub-.04),(0,0,hub+.04),.06,.06); _cyl(v,f,(0,0,.39),(0,0,.45),.045,.045)
    D=(.045,.040,.036,.032,.028,.025); z=[.33]+list(np.linspace(1.45,top-.04,6))
    for i in range(6):
        _cyl(v,f,(0,0,z[i]),(0,0,z[i+1]),D[i]/2,D[i]/2,16)
        if i<5: _cyl(v,f,(0,0,z[i+1]-.07),(0,0,z[i+1]),D[i]/2+.008,D[i]/2+.008,16); _cyl(v,f,(.02,0,z[i+1]-.035),(.065,0,z[i+1]-.035),.008,.011)
    _cyl(v,f,(0,0,top-.04),(0,0,top),.008,.008)      # 5/8-Zoll-Zapfen
    ob('Stativ',v,f,salu).location=(*POS,0)
    mast=Vector((*POS,0)); cams=[]
    for e,(hoehe,mn,ps,pn) in enumerate(EBENEN):
        tag='%dm%02d'%(int(hoehe),round(hoehe*100)%100); sz=hoehe-SU; sy=.075; rv=[];rf=[]
        for typ,x,schwenk,neig,win in (('AKASO',0.,0.,mn,MONO_WINKEL),('K06_Links',-ABSTAND/2,ps,pn,PAAR_WINKEL),('K06_Rechts',ABSTAND/2,-ps,pn,PAAR_WINKEL)):
            n='Kamera_%s_%s'%(typ,tag); cd=bpy.data.cameras.new(n); cam=bpy.data.objects.new(n,cd); col.objects.link(cam); cams.append(cam)
            cam.location=mast+Vector((x,.115,hoehe)); cam.rotation_euler=(math.radians(90-neig),0,math.radians(schwenk))
            cd.type='PANO'; cd.panorama_type='FISHEYE_LENS_POLYNOMIAL'; cd.fisheye_fov=math.radians(win+2)
            cd.fisheye_polynomial_k0=0; cd.fisheye_polynomial_k1=-math.radians(win/2)/(math.hypot(W,H)/2); cd.fisheye_polynomial_k2=cd.fisheye_polynomial_k3=cd.fisheye_polynomial_k4=0
            cd.sensor_fit='HORIZONTAL'; cd.sensor_width=W; cd.clip_start=.05; cd.clip_end=2000; cd.display_size=.3
            # Gehaeuse in Kameraachse, 60 x 42 x 30 mm
            v=[];f=[]; _box(v,f,-.043,.017,-.029,.013,.012,.036); _box(v,f,-.018,-.008,-.042,-.029,.019,.029); _cyl(v,f,(0,0,.012),(0,0,.006),.011,.011)
            ob(n+'_Gehaeuse',v,f,blk,cam)
            if typ=='AKASO': v=[];f=[]; _box(v,f,-.041,-.014,-.027,.011,.0113,.0121); ob(n+'_Front',v,f,grau,cam)
            v=[];f=[]; _cyl(v,f,(0,0,.0065),(0,0,.0055),.008,.006); ob(n+'_Linse',v,f,glas,cam)
            bpy.context.view_layer.update(); p=cam.matrix_world@Vector((-.013,-.042,.024))
            _cyl(rv,rf,Vector((p.x,mast.y+sy,sz)),p,.007,.007); _cyl(rv,rf,p-Vector((0,0,.006)),p+Vector((0,0,.004)),.009,.009)
        _box(rv,rf,-ABSTAND/2-.06,ABSTAND/2+.06,mast.y+sy-.0125,mast.y+sy+.0125,sz-.006,sz+.006)      # Querschiene
        c=mast+Vector((0,0,sz)); r=.022 if e else .018
        _cyl(rv,rf,c-Vector((0,0,.05 if e==0 else .015)),c+Vector((0,0,.015)),r,r); _cyl(rv,rf,c,c+Vector((0,sy,0)),.008,.008)   # oben Zapfenadapter, unten Rohrklemme
        ob('Kamera_Halterung_'+tag,rv,rf,blk)
    sc.camera=cams[0]; sc.render.resolution_x,sc.render.resolution_y=RES; sc.render.resolution_percentage=100
    im=sc.render.image_settings
    if hasattr(im,'media_type'): im.media_type='VIDEO'
    im.file_format='FFMPEG'; ff=sc.render.ffmpeg; ff.format='MPEG4'; ff.codec='H264'; ff.constant_rate_factor='HIGH'; ff.gopsize=15
    sc.render.filepath='//aufnahme.mp4'; sc.eevee.taa_render_samples=32
    bpy.context.view_layer.update(); return cams
if __name__=='__main__': main()
