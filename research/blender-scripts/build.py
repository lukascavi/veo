"""Baut die komplette Szene. In Blender: alle drei Texte (choreo.py, gait.py, build.py) sind eingebettet;
nach Aenderungen an choreo.py diesen Text ausfuehren (Alt+P). Ersetzt nur die eigenen Collections."""
import bpy, sys, types, math, numpy as np
from mathutils import Vector, Matrix
def _load():
    for m in ('choreo','gait'):
        t=bpy.data.texts.get(m+'.py')
        if t:
            mod=types.ModuleType(m); sys.modules[m]=mod; exec(compile(t.as_string(),m+'.py','exec'),mod.__dict__)
_load()
import choreo as ch, gait as ga

COLS=['Platz','Team_A_433','Team_B_442_Raute','Ball']
def cleanup():
    """Entfernt nur Objekte der eigenen Collections samt deren Daten/Actions."""
    data=set()
    for c in COLS:
        col=bpy.data.collections.get(c)
        if col:
            for o in list(col.objects):
                if o.data: data.add(o.data)
                if o.animation_data and o.animation_data.action: data.add(o.animation_data.action)
                bpy.data.objects.remove(o,do_unlink=True)
            bpy.data.collections.remove(col)
    for d in data:
        if d.users-int(d.use_fake_user)<=0: bpy.data.batch_remove([d])
def mat(name,rgb,rough=.7,**k):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes=True
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=rough
    m.diffuse_color=(*rgb,1); m.roughness=rough
    return m
def hx(h): 
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
def mesh_ob(name,v,f,col,mats,mi=None,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f)
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index',mi)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(f))
    me.update(); o=bpy.data.objects.new(name,me); col.objects.link(o); return o

# ------------------------------------------------------------------ Platz
def pitch(col):
    g1,g2,g3=mat('Rasen_hell',hx('4E8F3A'),.95),mat('Rasen_dunkel',hx('417F31'),.95),mat('Rasen_Rand',hx('3A7030'),.95)
    v=[];f=[];mi=[]
    def rect(x0,y0,x1,y1,z,m):
        n=len(v); v.extend([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]); f.append((n,n+1,n+2,n+3)); mi.append(m)
    n=20; w=105/n
    for i in range(n): rect(-52.5+i*w,-34,-52.5+(i+1)*w,34,0,i%2)
    rect(-60,-41,60,-34,0,2); rect(-60,34,60,41,0,2); rect(-60,-34,-52.5,34,0,2); rect(52.5,-34,60,34,0,2)
    mesh_ob('Rasen',v,f,col,[g1,g2,g3],mi)
    v=[];f=[];mi=[]; z=.012; L=.12; h=L/2
    def ln(x0,y0,x1,y1): rect(x0,y0,x1,y1,z,0)
    ln(-52.5,-34,52.5,-34+L); ln(-52.5,34-L,52.5,34); ln(-52.5,-34,-52.5+L,34); ln(52.5-L,-34,52.5,34); ln(-h,-34,h,34)
    def arc(cx,cy,r,a0,a1,seg):
        n=len(v)
        for i in range(seg+1):
            a=a0+(a1-a0)*i/seg
            for rr in (r-L,r): v.append((cx+rr*math.cos(a),cy+rr*math.sin(a),z))
        for i in range(seg): f.append((n+2*i,n+2*i+1,n+2*i+3,n+2*i+2)); mi.append(0)
    arc(0,0,9.15,0,2*math.pi,96); arc(0,0,.12+L*0+.12,0,2*math.pi,24); arc(0,0,.13,0,2*math.pi,24)
    for s in (-1,1):
        X=lambda d: s*(52.5-d)
        for d,hw in ((16.5,20.16),(5.5,9.16)):
            a,b=sorted((X(0),X(d)))
            ln(a,-hw,b,-hw+L); ln(a,hw-L,b,hw); a,b=sorted((X(d),X(d-L))); ln(a,-hw,b,hw)
        arc(X(11),0,.13,0,2*math.pi,24); arc(X(11),0,.125,0,2*math.pi,24)
        ph=math.acos(5.5/9.15); c=0 if s<0 else math.pi; arc(X(11),0,9.15,c-ph,c+ph,32)
        for t in (-1,1):
            a0={(-1,-1):0,(1,-1):math.pi/2,(1,1):math.pi,(-1,1):-math.pi/2}[(s,t)]; arc(s*52.5,t*34,1.,a0,a0+math.pi/2,12)
    mesh_ob('Linien',v,f,col,[mat('Linie',(.9,.9,.9),.8)])
    white=mat('Torpfosten',(.92,.92,.92),.3); net=mat('Netz',(.8,.8,.8),.8)
    for s,nm in ((-1,'Tor_A'),(1,'Tor_B')):
        cu=bpy.data.curves.new(nm,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=.06; cu.bevel_resolution=3; cu.materials.append(white)
        x=s*(52.5+.0); hw=3.66+.06; top=2.44+.06
        def poly(c,pts):
            sp=c.splines.new('POLY'); sp.points.add(len(pts)-1)
            for p,q in zip(sp.points,pts): p.co=(*q,1)
        poly(cu,[(x,-hw,0),(x,-hw,top),(x,hw,top),(x,hw,0)])
        o=bpy.data.objects.new(nm,cu); col.objects.link(o)
        cn=bpy.data.curves.new(nm+'_Netz','CURVE'); cn.dimensions='3D'; cn.bevel_depth=.006; cn.bevel_resolution=0; cn.materials.append(net)
        dt,db=s*.9,s*2.0
        prof=lambda u: (x+dt*u/.9,top) if u<=.9 else (x+dt+(db-dt)*(u-.9)/2.6,top*(1-(u-.9)/2.6))
        us=np.linspace(0,3.5,17)
        for y in np.linspace(-hw,hw,31): poly(cn,[(prof(u)[0],y,prof(u)[1]) for u in (0,.9,3.5)])
        for u in us: poly(cn,[(prof(u)[0],-hw,prof(u)[1]),(prof(u)[0],hw,prof(u)[1])])
        for y in (-hw,hw):
            for z0 in np.arange(0,top,.22):
                xe=x+dt+(db-dt)*(1-z0/top); poly(cn,[(x,y,z0),(xe,y,z0)])
            for k in np.arange(.22,2.0,.22):
                zt=top if k<=.9 else top*(1-(k-.9)/1.1); poly(cn,[(x+s*k,y,0),(x+s*k,y,zt)])
        o=bpy.data.objects.new(nm+'_Netz',cn); col.objects.link(o)
    fm=mat('Eckfahne',hx('E8C21A'),.6)
    for sx in (-1,1):
        for sy in (-1,1):
            v=[];f=[]; x,y=sx*52.5,sy*34
            for zz in (0,1.5):
                for k in range(6): v.append((x+.02*math.cos(k*math.pi/3),y+.02*math.sin(k*math.pi/3),zz))
            for k in range(6): f.append((k,(k+1)%6,6+(k+1)%6,6+k))
            v+= [(x,y,1.5),(x,y,1.15),(x-sx*.42,y,1.32)]; f.append((12,13,14))
            mesh_ob('Eckfahne_%s%s'%('A' if sx<0 else 'B','R' if sy*sx>0 else 'L'),v,f,col,[white,fm],[0]*6+[1])
    su=bpy.data.lights.new('Sonne','SUN'); su.energy=3.6; su.angle=.02; su.color=(1,.95,.87)
    so=bpy.data.objects.new('Sonne',su); so.rotation_euler=(math.radians(42),math.radians(18),math.radians(35)); so.location=(0,0,30); col.objects.link(so)

# ------------------------------------------------------------------ Figur
NS=12
class MB:
    def __init__(s): s.v=[];s.f=[];s.m=[];s.w=[]
    def tube(s,rings,m,axis='z',cap=(True,True)):
        """rings: (cx,cy,cz,ra,rb,{bone:w}); axis z: ra=x, rb=y; axis x: ra=y, rb=z"""
        b=len(s.v)
        for (cx,cy,cz,ra,rb,w) in rings:
            for k in range(NS):
                a=2*math.pi*k/NS
                s.v.append((cx+ra*math.cos(a),cy+rb*math.sin(a),cz) if axis=='z' else (cx,cy+ra*math.cos(a),cz+rb*math.sin(a))); s.w.append(w)
        up=(rings[-1][2]>rings[0][2]) if axis=='z' else (rings[-1][0]>rings[0][0])
        for r in range(len(rings)-1):
            for k in range(NS):
                q=(b+r*NS+k,b+r*NS+(k+1)%NS,b+(r+1)*NS+(k+1)%NS,b+(r+1)*NS+k); s.f.append(q if up else q[::-1]); s.m.append(m)
        e=b+(len(rings)-1)*NS
        for on,o,fl in ((cap[0],b,up),(cap[1],e,not up)):
            if on: t=tuple(range(o,o+NS)); s.f.append(t[::-1] if fl else t); s.m.append(m)
    def ell(s,c,r,m,w,n=6):
        s.tube([(c[0],c[1],c[2]+r[2]*math.sin(t),r[0]*math.cos(t),r[1]*math.cos(t),w) for t in np.linspace(-1.45,1.45,n)],m)
SHIRT,SHORT,SOCK,SKIN,HAIR,SHOE,NUM,SLEEVE,HAND,EYE=range(10)
def body(hair):
    b=MB(); Bk,Ba,Br='Becken','Bauch','Brust'
    b.tube([(0,0,.880,.133,.186,{Bk:1}),(0,0,.98,.122,.168,{Bk:.6,Ba:.4}),(0,0,1.10,.112,.156,{Ba:1}),(.004,0,1.20,.117,.165,{Ba:.5,Br:.5}),(.008,0,1.31,.125,.184,{Br:1}),
            (.004,0,1.395,.115,.192,{Br:1}),(0,0,1.445,.088,.150,{Br:1}),(0,0,1.475,.062,.075,{Br:1})],SHIRT)
    b.tube([(0,0,1.45,.054,.056,{Br:1}),(.005,0,1.51,.050,.052,{'Hals':1}),(.01,0,1.58,.052,.052,{'Hals':.3,'Kopf':.7})],SKIN)
    K={'Kopf':1}
    b.tube([(.028,0,1.545,.045,.040,K),(.022,0,1.57,.073,.060,K),(.015,0,1.62,.092,.072,K),(.012,0,1.68,.099,.078,K),(.008,0,1.735,.095,.076,K),(.004,0,1.775,.072,.060,K),(0,0,1.795,.035,.030,K)],SKIN)
    b.ell((.113,0,1.645),(.018,.012,.022),SKIN,K,4)
    for y in (-.032,.032): b.ell((.100,y,1.683),(.010,.011,.013),EYE,K,4)
    for y in (-.076,.076): b.ell((.008,y,1.655),(.020,.012,.028),SKIN,K,4)
    if hair!=3:
        ex={0:0,1:.008,2:.02}[hair]
        b.tube([(-.040,0,1.60-.02*hair,.058+ex,.068+ex*.4,K),(-.026,0,1.66,.080+ex,.083+ex*.5,K),(-.014,0,1.715,.098+ex*.6,.084+ex*.5,K),(-.004,0,1.745,.102+ex*.4,.083+ex*.5,K),(-.002,0,1.79+ex*.5,.080+ex*.5,.068+ex*.5,K),(-.004,0,1.818+ex,.035+ex,.032+ex,K)],HAIR)
    b.tube([(0,0,.97,.100,.145,{Bk:.8,Ba:.2}),(0,0,.92,.114,.164,{Bk:1}),(0,0,.84,.126,.176,{Bk:1}),(0,0,.80,.085,.12,{Bk:1})],SHORT)
    for k,s in (('L',1),('R',-1)):
        Th,Sh,Fu='Oberschenkel.'+k,'Unterschenkel.'+k,'Fuss.'+k; y=.09*s
        b.tube([(0,y,.91,.095,.074,{Bk:.8,Th:.2}),(0,y,.85,.110,.087,{Bk:.4,Th:.6}),(0,y,.77,.109,.094,{Th:1}),(0,y*1.03,.62,.112,.103,{Th:1}),(0,y*1.03,.60,.090,.085,{Th:1})],SHORT)
        b.tube([(0,y,.78,.083,.076,{Th:1}),(0,y,.66,.076,.070,{Th:1}),(.002,y,.56,.062,.058,{Th:1}),(.004,y,.49,.058,.054,{Th:.5,Sh:.5}),(-.002,y,.43,.053,.050,{Sh:1}),(-.004,y,.38,.053,.050,{Sh:1})],SKIN)
        b.tube([(0,y,.440,.056,.053,{Sh:1}),(0,y,.425,.061,.058,{Sh:1}),(-.010,y,.33,.063,.058,{Sh:1}),(-.006,y,.22,.050,.047,{Sh:1}),(0,y,.12,.039,.037,{Sh:1}),(0,y,.07,.041,.037,{Fu:1})],SOCK)
        W={Fu:1}
        b.tube([(-.078,y,.045,.018,.030,W),(-.06,y,.048,.034,.044,W),(-.01,y,.052,.041,.050,W),(.05,y,.044,.044,.042,W),(.12,y-.004*s,.036,.048,.034,W),(.17,y-.006*s,.030,.041,.027,W),(.20,y-.008*s,.026,.022,.018,W)],SHOE,'x')
        Oa,Ua,Ha='Oberarm.'+k,'Unterarm.'+k,'Hand.'+k; y=.215*s
        b.tube([(0,.165*s,1.435,.050,.045,{Br:.7,Oa:.3}),(0,.195*s,1.415,.064,.056,{Br:.3,Oa:.7}),(0,y,1.36,.064,.054,{Oa:1}),(0,y,1.27,.060,.052,{Oa:1}),(0,y,1.185,.062,.055,{Oa:1}),(0,y,1.175,.048,.042,{Oa:1})],SHIRT)
        b.tube([(0,y,1.27,.045,.041,{Oa:1}),(0,y,1.16,.041,.038,{Oa:1}),(0,y,1.11,.040,.037,{Oa:.5,Ua:.5}),(0,y,1.03,.040,.036,{Ua:1}),(0,y,.92,.031,.028,{Ua:1}),(0,y,.855,.026,.023,{Ua:1})],SLEEVE)
        b.tube([(0,y,.875,.024,.019,{Ha:1}),(.004,y,.835,.038,.020,{Ha:1}),(.008,y,.79,.041,.019,{Ha:1}),(.010,y,.74,.034,.015,{Ha:1}),(.010,y,.705,.018,.010,{Ha:1})],HAND)
        b.ell((.044,y-.004*s,.81),(.013,.012,.032),HAND,{Ha:1},4)
    return b
def digits(txt):
    cu=bpy.data.curves.new('tmp','FONT'); cu.body=txt; cu.size=.27; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.offset=.006; cu.resolution_u=2
    o=bpy.data.objects.new('tmp',cu); me=bpy.data.meshes.new_from_object(o)
    v=[tuple(p.co) for p in me.vertices]; f=[tuple(p.vertices) for p in me.polygons]; up=sum(p.normal.z for p in me.polygons)>0
    bpy.data.objects.remove(o); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me); return v,f,up
HEAD={'Becken':((0,0,.92),(0,0,1.05)),'Bauch':((0,0,1.05),(0,0,1.22)),'Brust':((0,0,1.22),(0,0,1.46)),'Hals':((0,0,1.46),(0,0,1.56)),'Kopf':((0,0,1.56),(0,0,1.80))}
for k,s in (('L',1),('R',-1)):
    HEAD.update({'Oberarm.'+k:((0,.205*s,1.40),(0,.215*s,1.11)),'Unterarm.'+k:((0,.215*s,1.11),(0,.215*s,.86)),'Hand.'+k:((0,.215*s,.86),(0,.215*s,.70)),
     'Oberschenkel.'+k:((0,.09*s,.92),(0,.09*s,.49)),'Unterschenkel.'+k:((0,.09*s,.49),(0,.09*s,.08)),'Fuss.'+k:((0,.09*s,.08),(.17,.09*s,.03))})
def rig(name,col):
    ar=bpy.data.armatures.new(name+'_Rig'); ar.display_type='STICK'; o=bpy.data.objects.new(name,ar); col.objects.link(o)
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for b in ga.BONES:
        e=ar.edit_bones.new(b); e.head,e.tail=HEAD[b]; e.align_roll(Vector((1,0,0)) if not b.startswith('Fuss') else Vector((0,0,1)))
        if b in ga.PARENT: e.parent=ar.edit_bones[ga.PARENT[b]]
    bpy.ops.object.mode_set(mode='OBJECT'); return o
def quat(M):
    """(n,3,3)->(n,4), stetiges Vorzeichen"""
    n=len(M); t=np.stack([1+M[:,0,0]+M[:,1,1]+M[:,2,2],1+M[:,0,0]-M[:,1,1]-M[:,2,2],1-M[:,0,0]+M[:,1,1]-M[:,2,2],1-M[:,0,0]-M[:,1,1]+M[:,2,2]],1)
    k=t.argmax(1); q=np.empty((n,4)); a=M[:,2,1]-M[:,1,2]; b=M[:,0,2]-M[:,2,0]; c=M[:,1,0]-M[:,0,1]
    d=M[:,1,0]+M[:,0,1]; e=M[:,0,2]+M[:,2,0]; f=M[:,2,1]+M[:,1,2]
    C=np.stack([np.stack([t[:,0],a,b,c],1),np.stack([a,t[:,1],d,e],1),np.stack([b,d,t[:,2],f],1),np.stack([c,e,f,t[:,3]],1)],1)
    q=C[np.arange(n),k]; q/=np.linalg.norm(q,axis=1,keepdims=True)
    s=np.sign((q[1:]*q[:-1]).sum(1)); s[s==0]=1; q[1:]*=np.cumprod(s)[:,None]; return q
def bake(ob,chans,frames):
    act=bpy.data.actions.new(ob.name); sl=act.slots.new(id_type='OBJECT',name=ob.name)
    st=act.layers.new('Layer').strips.new(type='KEYFRAME'); cb=st.channelbag(sl,ensure=True)
    ad=ob.animation_data_create(); ad.action=act; ad.action_slot=sl; gr={}
    lin=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    for path,idx,val,g in chans:
        fc=cb.fcurves.new(path,index=idx)
        if g not in gr: gr[g]=cb.groups.new(g)
        fc.group=gr[g]; fc.keyframe_points.add(len(frames))
        co=np.empty(2*len(frames),np.float32); co[0::2]=frames; co[1::2]=val
        fc.keyframe_points.foreach_set('co',co); fc.keyframe_points.foreach_set('interpolation',[lin]*len(frames)); fc.update()

KIT={'A':dict(sh='C4161C',so='F2F2F2',st='C4161C',nu='FFFFFF'),'B':dict(sh='1746B8',so='0F2A6B',st='F2F2F2',nu='FFFFFF'),
     'A_TW':dict(sh='E3D21B',so='1A1A1A',st='E3D21B',nu='111111'),'B_TW':dict(sh='7A2FA8',so='7A2FA8',st='7A2FA8',nu='FFFFFF')}
SK=['F0C3A0','D9A077','A86E47','6B4228']; HR=['1C1410','3B2414','8A5A2B','C9A35A']; BO=['111111','F4F4F4','F25C05','17C3B2']
def player(i,name,col,P,Y,ball,frames):
    team=name[0]; gk=name.endswith('TW'); r=np.random.default_rng(i*7+3)
    sk=int(r.choice(4,p=[.4,.25,.2,.15])); hc=int(r.integers(0,4)) if sk==0 else int(r.integers(0,2)); style=int(r.choice(4,p=[.4,.3,.2,.1]))
    sc=float(r.uniform(.975,1.04)) if not gk else 1.05
    key=team+('_TW' if gk else ''); K=KIT[key]; pre=key+'_'
    mats=[mat(pre+'Trikot',hx(K['sh'])),mat(pre+'Hose',hx(K['so'])),mat(pre+'Stutzen',hx(K['st'])),mat('Haut_%d'%sk,hx(SK[sk]),.55),mat('Haar_%d'%hc,hx(HR[hc]),.8),
          mat('Schuh_%d'%(i%4),hx(BO[i%4]),.4),mat(pre+'Nummer',hx(K['nu']),.6)]
    mats+= [mats[0] if gk else mats[3], mat('Handschuh',hx('F4F4F4')) if gk else mats[3], mat('Auge',(.01,.01,.01),.3)]
    o=rig(name,col); b=body(style)
    # Rueckennummer hinten auf das Trikot projizieren
    dv,df,up=digits(str(int(name[2:4]))); n=len(b.v)
    prof=np.array([(1.10,.112,.156,0),(1.20,.117,.165,.004),(1.31,.125,.184,.008),(1.395,.115,.192,.004)])
    for (x,y,_) in dv:
        z=1.255+y; yy=-x; ra,rb,cx=(np.interp(z,prof[:,0],prof[:,q]) for q in (1,2,3))
        b.v.append((cx-ra*math.sqrt(max(0,1-(yy/rb)**2))-.006,yy,z)); t=float(np.clip((z-1.10)/.2,0,1)); b.w.append({'Brust':t,'Bauch':1-t})
    for q in df:
        q=tuple(n+k for k in q); p0,p1,p2=(np.array(b.v[q[k]]) for k in (0,1,2)); b.f.append(q); b.m.append(NUM)
    m=mesh_ob(name+'_Koerper',b.v,b.f,col,mats,b.m,True); me=m.data
    # Normalen der Nummer nach hinten drehen
    import bmesh; bm=bmesh.new(); bm.from_mesh(me)
    for fa in bm.faces:
        if fa.material_index==NUM and fa.normal.x>0: fa.normal_flip()
    bm.to_mesh(me); bm.free()
    g={bn:m.vertex_groups.new(name=bn) for bn in ga.BONES}
    for vi,w in enumerate(b.w):
        for bn,x in w.items():
            if x>0: g[bn].add([vi],x,'REPLACE')
    m.parent=o; md=m.modifiers.new('Rig','ARMATURE'); md.object=o
    D,pel,info=ga.animate(name,P,Y,ball,sc); ix=np.arange(len(frames))*ch.SUB
    ch_=[('location',0,P[name][ix,0],'Laufweg'),('location',1,P[name][ix,1],'Laufweg'),('rotation_euler',2,Y[name][ix],'Laufweg')]
    for bn in ga.BONES:
        Rr=np.array(o.data.bones[bn].matrix_local.to_3x3()); Db=D[bn][ix]; pb=o.pose.bones[bn]; pb.rotation_mode='QUATERNION'
        M=Db if bn not in ga.PARENT else np.swapaxes(D[ga.PARENT[bn]][ix],1,2)@Db
        q=quat(Rr.T@M@Rr); pth='pose.bones["%s"].'%bn
        ch_+=[(pth+'rotation_quaternion',k,q[:,k],bn) for k in range(4)]
        if bn=='Becken':
            l=pel[ix]@Rr; ch_+=[(pth+'location',k,l[:,k],bn) for k in range(3)]
    o.scale=(sc,)*3; bake(o,ch_,frames); o.show_in_front=False; o.hide_set(False); o.data.display_type='STICK'
    return info

def ball_ob(col,ball,frames):
    import bmesh
    me=bpy.data.meshes.new('Ball'); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5,radius=ch.R_BALL)
    p=(1+5**.5)/2; ic=[Vector(v).normalized() for a in (-1,1) for c in (-p,p) for v in ((0,a,c),(a,c,0),(c,0,a))]
    for fa in bm.faces:
        fa.smooth=True; d=fa.calc_center_median().normalized(); fa.material_index=int(max(d.dot(k) for k in ic)>math.cos(math.radians(20)))
    bm.to_mesh(me); bm.free(); me.materials.append(mat('Ball_weiss',(.92,.92,.92),.35)); me.materials.append(mat('Ball_schwarz',(.02,.02,.02),.35))
    o=bpy.data.objects.new('Ball_Spielball',me); col.objects.link(o); o.rotation_mode='QUATERNION'
    d=np.diff(ball,axis=0); M=np.empty((len(ball),3,3)); M[0]=np.eye(3)
    for i in range(len(d)):
        s=float(np.linalg.norm(d[i])); M[i+1]=(np.array(Matrix.Rotation(s/ch.R_BALL,3,Vector((-d[i][1],d[i][0],0))/s))@M[i]) if s>1e-7 else M[i]
    ix=np.arange(len(frames))*ch.SUB; q=quat(M[ix])
    bake(o,[('location',0,ball[ix,0],'Ball'),('location',1,ball[ix,1],'Ball'),('location',2,np.full(len(ix),ch.R_BALL+.012),'Ball')]+[('rotation_quaternion',k,q[:,k],'Ball') for k in range(4)],frames)

def main():
    sc=bpy.context.scene
    if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    cleanup(); cols={}
    for c in COLS: cols[c]=bpy.data.collections.new(c); sc.collection.children.link(cols[c])
    sc.render.fps=ch.FPS; sc.render.fps_base=1; nf=int(ch.DUR*ch.FPS)+1; sc.frame_start=1; sc.frame_end=nf; frames=np.arange(1,nf+1)
    P,Y,ball=ch.build(); ok,rep=ch.check(P,Y,ball)
    pitch(cols['Platz']); ball_ob(cols['Ball'],ball,frames); info={}
    for i,n in enumerate(ch.NAMES): info[n]=player(i,n,cols['Team_A_433' if n[0]=='A' else 'Team_B_442_Raute'],P,Y,ball,frames)
    sc.timeline_markers.clear(); k=0
    for (t,n,kind,f,l) in ch.EVENTS:
        sc.timeline_markers.new(l,frame=int(round(t*ch.FPS))+1)
    w=sc.world or bpy.data.worlds.new('Himmel'); sc.world=w
    if w.node_tree is None: w.use_nodes=True
    for nd in w.node_tree.nodes:
        if nd.type=='BACKGROUND': nd.inputs[0].default_value=(.42,.62,.90,1); nd.inputs[1].default_value=.75
    bpy.ops.object.select_all(action='DESELECT'); sc.frame_set(1)
    return ok,rep,info
if __name__=='__main__': RESULT=main()
