"""Prozedurale Koerperanimation: Schritte (weltfest aufgesetzte Fuesse), Bein-IK, Oberkoerper, Ballaktionen."""
import numpy as np
from choreo import *

HIPZ,KNEEZ,ANKZ,HIPY=.92,.49,.08,.09
THIGH,SHIN=HIPZ-KNEEZ,KNEEZ-ANKZ
BONES=['Becken','Bauch','Brust','Hals','Kopf','Oberarm.L','Unterarm.L','Hand.L','Oberarm.R','Unterarm.R','Hand.R',
       'Oberschenkel.L','Unterschenkel.L','Fuss.L','Oberschenkel.R','Unterschenkel.R','Fuss.R']
PARENT={'Bauch':'Becken','Brust':'Bauch','Hals':'Brust','Kopf':'Hals','Oberarm.L':'Brust','Unterarm.L':'Oberarm.L','Hand.L':'Unterarm.L',
 'Oberarm.R':'Brust','Unterarm.R':'Oberarm.R','Hand.R':'Unterarm.R','Oberschenkel.L':'Becken','Unterschenkel.L':'Oberschenkel.L','Fuss.L':'Unterschenkel.L',
 'Oberschenkel.R':'Becken','Unterschenkel.R':'Oberschenkel.R','Fuss.R':'Unterschenkel.R'}

def R(axis,a):
    a=np.asarray(a,float); c,s=np.cos(a),np.sin(a); o=np.zeros_like(a); e=np.ones_like(a)
    m={'x':[[e,o,o],[o,c,-s],[o,s,c]],'y':[[c,o,s],[o,e,o],[-s,o,c]],'z':[[c,-s,o],[s,c,o],[o,o,e]]}[axis]
    return np.moveaxis(np.array(m),2,0)
def mv(M,v): return np.einsum('nij,nj->ni',M,np.broadcast_to(v,(len(M),3)))
def norm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)

def phases(name,p,yaw,sp,vf):
    """Schrittphase (rechter Fuss) inkl. Anpassung an Ballkontakte."""
    yr=np.abs(np.gradient(yaw,DT)); ve=gauss(sp+.30*yr,.10)
    evs=[(t,k) for (t,n,k,f,l) in EVENTS if n==name]
    act=np.zeros(N,bool); kw=np.zeros(N)
    for t,k in evs:
        act|=(T>t-1.1)&(T<t+.6)
        if k!='dribble': kw=np.maximum(kw,smooth(t-.55,t-.40,T)*(1-smooth(t+.35,t+.5,T)))
    back=gauss(1-np.clip(vf/np.maximum(sp,.6),0,1),.15)*smooth(.8,2.,sp)
    f=np.clip(.85+.175*ve,.95,2.25)*(1+.45*back)
    base=np.interp(ve,[0,1.5,2.5,4,6,8],[.62,.60,.48,.36,.28,.22])
    dR=base*(1-kw)+.45*kw; dL=base*(1-kw)+.62*kw
    cap=np.interp(back,[0,1],[.80,.62])*f/np.maximum(sp,.5); dR=np.minimum(dR,cap); dL=np.minimum(dL,np.maximum(cap,.25))
    ph=np.empty(N); c=dR[0]-.04+.5*(sum(map(ord,name))%2); hold=True; h0=0
    for i in range(N):
        fr,fl=c%1,(c+.5)%1; both=(fr<dR[i]-.015) and (fl<dL[i]-.015) and (fr>dR[i]-.075 or fl>dL[i]-.075)
        if not act[i] and ve[i]<.35 and both:
            if not hold: hold=True; h0=i
            drift=np.linalg.norm(p[i]-p[h0]); tw=abs(yaw[i]-yaw[h0])
            if drift>.22 or tw>.4: hold=False
        elif hold and (act[i] or ve[i]>=.35): hold=False
        if not hold: c+=f[i]*DT
        ph[i]=c
    if evs:
        corr=[0.];ts=[max(0,evs[0][0]-1.3)]; last=0.
        for t,k in evs:
            i=int(round(t/DT)); want={'kick':.72,'touch':.74,'dribble':.90}[k]
            d=(want-(ph[i]+last))%1
            if d>.5: d-=1
            last+=d; ts.append(t); corr.append(last)
        ts.append(ts[-1]+2); corr.append(last)
        ph=ph+pchip(ts,corr,T); ph=np.maximum.accumulate(ph)
    return ph,dR,dL,ve

def foot(p,yaw,sp,vf,ph,duty,side,stance_w):
    fr=ph%1; st=fr<duty
    G=np.empty((N,2)); fy=np.empty(N); h=np.zeros(N); pit=np.zeros(N)
    idx=np.flatnonzero(np.diff(st.astype(int)))+1
    segs=np.split(np.arange(N),idx); pl=[]
    for s in segs:
        if st[s[0]]:
            m=(s[0]+s[-1])//2
            if s[0]==0: m=min(s[-1],int(.1/DT))
            y=yaw[m]; bias=-.011*vf[m]
            pm=.5*p[m]+.25*(p[max(s[0],0)]+p[s[-1]]) if s[0]>0 else p[m]
            pl.append((s[0],s[-1],pm+np.array([np.cos(y)*bias-np.sin(y)*side*stance_w[m],np.sin(y)*bias+np.cos(y)*side*stance_w[m]]),y+side*.14))
    ext=[]
    if pl[0][0]>0: ext=[(-1,-1,p[0]+side*stance_w[0]*np.array([-np.sin(yaw[0]),np.cos(yaw[0])]),yaw[0]+side*.14)]
    e=N-1; v=p[-1]-p[-2]
    pl=ext+pl
    if pl[-1][1]<N-1:
        k=int(.25/DT); pl.append((N+k,N+k,p[-1]+v*k+side*stance_w[-1]*np.array([-np.sin(yaw[-1]),np.cos(yaw[-1])]),yaw[-1]+side*.14))
    fwd=np.clip(vf/np.maximum(sp,.5),0,1)
    thTO=np.interp(sp,[0,.5,1.5,4,7],[0,.15,.5,.8,.95])*(.25+.75*fwd); thL=-np.interp(sp,[0,.8,1.5,4,7],[0,.1,.25,.12,0])*fwd
    for j,(a,b,g,y) in enumerate(pl):
        i=np.arange(max(a,0),min(b,N-1)+1)
        if len(i):
            q=(i-a)/max(b-a,1); G[i]=g; fy[i]=y
            pit[i]=thTO[min(b,N-1)]*smooth(.5,1,q)*(b<N-1)+thL[max(a,0)]*(1-smooth(0,.2,q))*(a>0)
        if j+1<len(pl):
            a2,_,g2,y2=pl[j+1]; i=np.arange(max(b+1,0),min(a2,N))
            if len(i):
                u=(i-b)/(a2-b); s=u*u*(3-2*u); G[i]=g+(g2-g)*s[:,None]; fy[i]=y+(y2-y)*s
                d=np.linalg.norm(g2-g); vm=sp[i].mean()
                h[i]=np.interp(vm,[0,1.5,3,5,7.5],[.05,.07,.17,.30,.40])*smooth(.0,.2,d+.08)*np.sin(np.pi*u**.8)
                t0=thTO[min(max(b,0),N-1)]; t1=thL[min(a2,N-1)]
                pit[i]=t0*(1-smooth(.1,.75,u))+np.interp(vm,[1,6],[0,.35])*np.sin(np.pi*np.clip(u*1.6,0,1))+t1*smooth(.6,1,u)
    return G,fy,h,pit,st

def ankle(G,fy,h,pit):
    pp=np.clip(pit,0,None); pn=np.clip(-pit,0,None)
    f=.13-.13*np.cos(pp)+ANKZ*np.sin(pp); z=.13*np.sin(pp)+ANKZ*np.cos(pp)+.06*np.sin(pn)
    return np.stack([G[:,0]+np.cos(fy)*f,G[:,1]+np.sin(fy)*f,h+z],1)

def animate(name,P,Y,ball,sc=1.):
    p,yaw=P[name],Y[name]
    v=np.stack([gauss(np.gradient(p[:,k],DT),.06) for k in (0,1)],1); sp=np.linalg.norm(v,axis=1)
    a=np.stack([gauss(np.gradient(v[:,k],DT),.12) for k in (0,1)],1)
    c,s=np.cos(yaw),np.sin(yaw); vf=v[:,0]*c+v[:,1]*s; af=a[:,0]*c+a[:,1]*s; al=-a[:,0]*s+a[:,1]*c
    ph,dR,dL,ve=phases(name,p,yaw,sp,vf)
    bd=np.linalg.norm(ball-p,axis=1)
    ready=gauss((1-smooth(9,16,bd))*(1-smooth(2,4,sp)),.2)*(1. if name[0]=='B' else .6)
    sw=np.interp(sp,[0,2,5],[.13,.10,.055])+.07*ready
    F={}
    for k,side,d in (('L',1,dL),('R',-1,dR)):
        G,fy,h,pit,st=foot(p,yaw,sp,vf,ph+(0 if k=='R' else .5),d,side,sw)
        F[k]=[ankle(G,fy,h,pit*1.),fy,pit,st]
    # --- Ballaktionen rechter Fuss
    A,fy,pit,_=F['R']; kick=np.zeros(N); touchinfo=[]
    for j,(t,n,kind,ft,l) in enumerate(EVENTS):
        if n!=name: continue
        i=int(round(t/DT)); C=ball[i]; u=T-t
        dout=norm(ball[min(i+6,N-1)]-C); din=norm(C-ball[max(i-6,0)]) if i>6 and np.linalg.norm(C-ball[i-6])>1e-3 else dout
        gk=name=='A_01_TW'
        if kind=='kick':
            kt=[-.5,-.30,-.13,0,.10,.28,.6]
            off=.24 if gk else (.20 if name=='A_04_RIV' else .163)
            al_=pchip(kt,[-.6,-.75,-.62,-off,.22,.42,.4] if gk else [-.4,-.52,-.45,-off,.15,.28,.25],u)
            hh=pchip(kt,[.1,.28,.30,.075,.22,.42,.3] if gk else [.06,.14,.15,.03,.10,.18,.1],u)
            d=dout; w=smooth(-.34,-.18,u)*(1-smooth(.12,.34,u))
            ky=np.arctan2(d[1],d[0]); rel=wrap(ky-(.15 if gk else 1.25)-yaw[i]); rel=np.clip(rel,-1.15,.3); fyk=yaw[i]+rel; pk=.4 if gk else -.1
            drift=.6
        elif kind=='touch':
            kt=[-.4,-.22,0,.12,.4]; al_=pchip(kt,[.05,.08,.165,.22,.2],u); hh=pchip(kt,[.1,.13,.04,.05,.05],u)
            d=din; w=smooth(-.30,-.14,u)*(1-smooth(.06,.26,u))
            ky=np.arctan2(-d[1],-d[0]); rel=np.clip(wrap(ky-1.25-yaw[i]),-1.0,.3); fyk=yaw[i]+rel; pk=-.2; drift=.6
        else:
            al_=np.full(N,-.27); hh=.03+.25*np.clip(-u,0,.2)+.15*np.clip(u,0,.2); d=dout
            w=smooth(-.15,-.05,u)*(1-smooth(.02,.12,u)); fyk=yaw[i]-.1; pk=.15; drift=1.
        K=np.empty((N,3)); K[:,:2]=C+d*al_[:,None]+v[i]*drift*u[:,None]; K[:,2]=hh+ANKZ
        A=A+(K-A)*w[:,None]; fy=fy+(yaw+wrap(fyk-yaw[i])-fy)*w; pit=pit+(pk-pit)*w
        if kind=='kick': kick=np.maximum(kick,smooth(-.4,-.12,u)*(1-smooth(.15,.45,u)))
        touchinfo.append((t,kind,i,C))
    F['R'][0],F['R'][1],F['R'][2]=A,fy,pit
    for k in 'LR':      # Sohle nie unter den Rasen
        z,pp=F[k][0][:,2],F[k][2]; sp_,cp_=np.sin(pp),np.cos(pp)
        low=np.min([z-a_*sp_-b_*cp_ for a_,b_ in ((.205,.062),(.17,.076),(.13,.08),(-.065,.08),(-.085,.06))],0)
        F[k][0]=F[k][0]+np.stack([0*z,0*z,np.maximum(0,-low)],1)
    # --- in Koerperkoordinaten
    loc={}
    for k in 'LR':
        r=F[k][0][:,:2]-p; loc[k]=np.stack([(r[:,0]*c+r[:,1]*s)/sc,(-r[:,0]*s+r[:,1]*c)/sc,F[k][0][:,2]],1)
    lean=gauss(np.clip(.03+.016*np.clip(vf,-2,9)+.035*af,-.16,.42),.08)+.12*ready
    roll=gauss(np.clip(-.045*al,-.28,.28),.1)
    amp=np.interp(ve,[.2,1.5,4,7],[0,.35,.8,1])
    tw=-np.clip((loc['R'][:,0]-loc['L'][:,0])*.28,-.28,.28)*amp       # Becken dreht mit Bein, Brust dagegen
    bob=np.interp(sp,[0,1,2.2,4,8],[0,-.012,.0,.03,.04])*np.cos(4*np.pi*(ph-.5*dR))*-1
    hz=HIPZ+.0-np.interp(sp,[0,1.5,4,7],[.015,.025,.05,.06])-.055*ready-.03*kick+bob
    Dp=R('z',-tw*.6)@R('y',lean*.35+.04)@R('x',roll*.7)
    lim=(THIGH+SHIN)*.992; need=np.zeros(N)
    for k,side in (('L',1),('R',-1)):
        hj=mv(Dp,np.array([0,side*HIPY,0])); r2=(loc[k][:,0]-hj[:,0])**2+(loc[k][:,1]-hj[:,1])**2
        zmax=loc[k][:,2]+np.sqrt(np.clip(lim**2-r2,.25,None))-hj[:,2]
        need=np.maximum(need,np.where(F[k][3],np.clip(hz-zmax,0,.22),0))
    w=int(.05/DT); pad=np.pad(need,w,mode='edge'); need=np.max(np.lib.stride_tricks.sliding_window_view(pad,2*w+1),1)
    hz=hz-gauss(need,.03)
    D={'Becken':Dp}; pel=np.stack([np.zeros(N),np.zeros(N),hz-HIPZ],1)
    stretch=0.; slide=0.
    for k,side in (('L',1),('R',-1)):
        H=np.array([0,0,HIPZ])+pel+mv(Dp,np.array([0,side*HIPY,0])); A=loc[k]; d=A-H; Ln=np.linalg.norm(d,axis=1)
        L=np.clip(Ln,.30,(THIGH+SHIN)*.998); stretch=max(stretch,(Ln-L)[F[k][3]].max()); dr=norm(d)
        ry=wrap(F[k][1]-yaw); pole=np.stack([np.cos(ry*.6),np.sin(ry*.6)+side*.06,np.zeros(N)],1)
        pole=norm(pole-dr*(pole*dr).sum(1,keepdims=True))
        ca=np.clip((THIGH**2+L**2-SHIN**2)/(2*THIGH*L),-1,1); sa=np.sqrt(1-ca**2)
        Kn=H+dr*(THIGH*ca)[:,None]+pole*(THIGH*sa)[:,None]; An=H+dr*L[:,None]
        for nm,dv in (('Oberschenkel.',Kn-H),('Unterschenkel.',An-Kn)):
            z=-norm(dv); x=norm(pole-z*(pole*z).sum(1,keepdims=True)); y=np.cross(z,x)
            D[nm+k]=np.stack([x,y,z],2)
        D['Fuss.'+k]=R('z',ry)@R('y',F[k][2])
    # Kopf zum Ball
    ba=np.arctan2(ball[:,1]-p[:,1],ball[:,0]-p[:,0]); rel=wrap(ba-yaw); look=np.clip(gauss(np.clip(rel,-1.35,1.35),.12),-1.3,1.3)
    down=gauss(np.arctan2(1.45,np.maximum(bd,.6)),.1)
    own=gauss((bd<2.5).astype(float),.2) if name in ('A_02_RAV','A_04_RIV','A_06_ZDM') else 0*T
    down=np.clip(down,0,.75)*(1-.35*own*(.5+.5*np.sin(2*np.pi*.5*T)))
    D['Bauch']=R('z',tw*.3+look*.08)@R('y',lean*.75)@R('x',roll*.9)
    D['Brust']=R('z',tw*.9+look*.2)@R('y',lean*1.05)@R('x',roll)
    D['Hals']=R('z',look*.55)@R('y',lean*.5+down*.35)@R('x',roll*.5)
    D['Kopf']=R('z',look)@R('y',down*.8+.02)@R('x',roll*.2)
    br=.02*np.sin(2*np.pi*.3*T+len(name)+ord(name[3]))
    for k,o,side in (('L','R',1),('R','L',-1)):
        sg=np.clip(gauss(loc[o][:,0],.03)*np.interp(sp,[0,1.5,5],[.5,.8,1.35]),-.95,.95)*(1-kick)-np.interp(sp,[0,5],[0,.12])+br
        ab=.13+.16*ready+.05*amp+kick*(.85 if k=='L' else .4)
        if name.endswith('TW'): ab=ab+.12*(1-smooth(1,4,sp))
        fl=np.interp(sp,[0,1.5,4,7],[.22,.35,1.25,1.5])+.45*ready+.25*np.clip(sg,-1,1)*amp
        sg=sg+kick*(.35 if k=='L' else -.5)+.15*ready
        D['Oberarm.'+k]=D['Brust']@R('x',side*ab)@R('y',-sg)
        D['Unterarm.'+k]=D['Oberarm.'+k]@R('z',-side*.35*np.interp(fl,[0,1.5],[0,1]))@R('y',-np.clip(fl,.1,1.9))
        D['Hand.'+k]=D['Unterarm.'+k]@R('y',np.full(N,-.12))
    # Pruefwerte
    for k in 'LR':
        st=F[k][3].copy()
        if k=='R':
            for t,kind,i,C in touchinfo: st&=~((T>t-.36)&(T<t+.36))
        g=F[k][0]; flat=st&(abs(F[k][2])<1e-3); m=flat[1:]&flat[:-1]
        if m.any(): slide=max(slide,(np.linalg.norm(np.diff(g[:,:2],axis=0),axis=1)[m]).max())
    hit=[(t,round(float(np.linalg.norm(F['R'][0][i,:2]-C)),2)) for t,kind,i,C in touchinfo]
    lowest=min(F[k][0][:,2].min() for k in 'LR')
    return D,pel,dict(strecke=round(float(stretch),3),rutschen=float(slide),kontakt=hit,minknoechel=round(float(lowest),3),hueftMin=(round(float(hz.min()),2),round(float(T[hz.argmin()]),2),round(float(sp[hz.argmin()]),1)),tief=round(float((hz<.78).mean()),3))

if __name__=='__main__':
    P,Y,b=build()
    for n in NAMES:
        D,pel,i=animate(n,P,Y,b); print(n,i)
