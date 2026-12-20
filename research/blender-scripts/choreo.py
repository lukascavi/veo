"""Choreografie: Laufwege, Ball, Blickrichtung (nur numpy). Meter / Sekunden.
Team A spielt nach +x, rechte Seite von A = y<0. Wegpunkte hier aendern, dann build.py ausfuehren."""
import numpy as np
FPS, SUB = 30, 4            # Ausgabe-fps, interne Unterschritte
DUR = 13.0
DT = 1.0/(FPS*SUB)
N = int(round(DUR/DT))+1
T = np.arange(N)*DT

# ---------------------------------------------------------------- Ballkontakte
# (Zeit, Spieler, Art, Fuss, Beschriftung)
EVENTS = [
 (1.6,'A_01_TW','kick','R','Abstoss TW'),
 (2.7,'A_04_RIV','touch','R','RIV Annahme (1)'),
 (3.5,'A_04_RIV','kick','R','RIV Pass (2)'),
 (4.8,'A_02_RAV','touch','R','RAV Annahme (1)'),
 (5.7,'A_02_RAV','kick','R','RAV Pass auf 6er (2)'),
 (6.6,'A_06_ZDM','kick','R','6er klatscht (Doppelpass)'),
 (7.8,'A_02_RAV','dribble','R','RAV Mitnahme im Lauf'),
 (8.9,'A_02_RAV','dribble','R','Dribbling'),
 (10.0,'A_02_RAV','dribble','R','Dribbling'),
 (10.6,'A_02_RAV','dribble','R','Dribbling'),
 (11.2,'A_02_RAV','dribble','R','Dribbling'),
 (11.8,'A_02_RAV','dribble','R','Dribbling'),
 (12.4,'A_02_RAV','dribble','R','Dribbling'),
]

# ---------------------------------------------------------------- Schluesselspieler
KEY = {
 'A_01_TW':[(0,-48.4,0.1),(.7,-48.35,0.0),(1.6,-47.3,-2.75),(2.3,-46.7,-4.2),(4,-46,-6),(7,-44.5,-8),(13,-37,-6)],
 'A_04_RIV':[(0,-44.5,-12.5),(1.2,-44.6,-12.8),(2,-44.1,-14.3),(2.7,-43.4,-15.4),(3.5,-42.4,-16.4),(4.3,-41.8,-17.6),(6,-41.3,-19),(8,-38,-19.4),(13,-22,-16)],
 'A_02_RAV':[(0,-35,-29),(1.5,-35.3,-29.5),(2.7,-35,-30.5),(3.8,-33.8,-30.8),(4.8,-33,-30.6),(5.7,-31.8,-30),(6.2,-29.9,-30.4),(7,-25.2,-30.6),(7.8,-19.6,-29.8),(8.9,-12.9,-28.9),(10,-6.6,-27.8),(11.2,-.8,-26.4),(12.4,4.2,-25),(13,6.3,-24.4)],
 'A_06_ZDM':[(0,-32,0),(1.5,-32.5,.8),(2.7,-32.3,-2.2),(3.5,-31.5,-5.5),(4.8,-29.6,-12.3),(5.7,-28,-16.4),(6.6,-27,-18.6),(7.3,-26,-19.3),(9,-20,-19),(13,-5,-14)],
 'A_08_HR':[(0,-20,-11.5),(2.7,-18.5,-12.5),(4.8,-14.5,-13),(6.6,-10,-14.5),(8,-4,-16),(10,5,-16),(13,17,-14)],
 'A_07_RA':[(0,-2,-31),(2.7,-4,-31),(4.8,-8,-30.8),(5.7,-8.6,-30.5),(6.6,-6,-29.5),(7.8,1,-26),(8.9,8,-22.3),(10,14.5,-19.8),(13,25,-17.5)],
 'B_09_STL':[(0,-34.3,-5),(1.5,-34.5,-5.5),(1.9,-35.3,-6.1),(2.3,-36.9,-7.4),(2.9,-39.6,-10.1),(3.5,-41.3,-12.7),(4,-41.6,-14.1),(4.8,-40.6,-15.8),(5.5,-38.5,-17.8),(7,-35,-20),(9,-27,-20),(13,-12,-12)],
 'B_08_HL':[(0,-22,-15),(1.6,-22.3,-15.2),(2.7,-23.2,-17),(3.5,-24.4,-19.5),(4.2,-26.2,-23),(5,-28.6,-26.8),(5.6,-29.6,-28.1),(6.1,-29.2,-28.4),(7,-26.3,-27.6),(7.8,-22.3,-27.2),(8.9,-16,-26.4),(10,-10,-25.2),(13,2,-20.5)],
 'B_10_ZOM':[(0,-28.5,.5),(1.5,-28.6,.8),(2.7,-29.2,-.8),(3.5,-29.2,-3.8),(4.8,-27.6,-10),(5.7,-26.2,-14),(6.6,-25.5,-16.4),(7.3,-24.2,-18.2),(8.9,-16.5,-20.5),(10.5,-9,-20),(13,0,-17)],
 'B_06_ZDM':[(0,-14,0),(2.7,-14.5,-4),(4.8,-14,-9.6),(6.6,-12.8,-14),(7.8,-9.5,-19.5),(8.9,-5.5,-23),(10,-1.5,-24.3),(11.2,3.4,-23.8),(13,10.5,-22.4)],
 'B_03_LV':[(0,-1,-27),(2.7,-2.4,-27.5),(4.8,-5,-28.2),(5.7,-5.4,-28),(6.6,-3.2,-26.8),(7.8,3.5,-24),(8.9,10.2,-21.2),(10,17,-19.2),(13,27.6,-17)],
}
# ---------------------------------------------------------------- Block: Basis + k*(Ball-Ballstart) + Offsets
# name: (x, y, kx, ky, Reaktionszeit, [(t,dx,dy)...])
BLOCK = {
 'A_05_LIV':(-44.5,13,.35,.35,.30,[(0,0,0),(13,0,0)]),
 'A_03_LAV':(-34,30,.40,.35,.45,[(0,0,0),(13,0,0)]),
 'A_10_HL':(-20,12,.38,.38,.35,[(0,0,0),(1.2,1,-.8),(13,0,0)]),
 'A_11_LA':(-2,31,.38,.40,.40,[(0,0,0),(13,0,0)]),
 'A_09_ST':(2,0,.35,.20,.30,[(0,0,0),(3,-2,0),(4.8,-6,-1),(6,-6,-1),(8,0,0),(13,0,0)]),
 'B_11_STR':(-34.2,6.5,.40,.30,.30,[(0,0,0),(1.6,0,0),(2.7,-3.5,-2.5),(4.8,-6,0),(8,-2,0),(13,0,0)]),
 'B_07_HR':(-22,13,.30,.50,.35,[(0,0,0),(1.6,0,0),(4.8,-4,0),(7,-2,0),(13,0,0)]),
 'B_04_IVR':(6.5,6,.35,.40,.35,[(0,0,0),(4.8,-5,0),(6,-5,0),(8,0,0),(13,0,0)]),
 'B_05_IVL':(5.5,-6.5,.36,.30,.28,[(0,0,0),(4.8,-5,0),(6,-5,0),(8,0,0),(13,3,2)]),
 'B_02_RV':(-1,25,.35,.45,.42,[(0,0,0),(4.8,-4,0),(6,-4,0),(8,0,0),(13,0,0)]),
 'B_01_TW':(38,0,.15,.10,.35,[(0,0,0),(13,0,0)]),
}
# Blickrichtungs-Vorgaben in Grad: (von, bis, Winkel)
FACE = {
 'A_01_TW':[(.0,.6,-62),(.7,1.85,-73)],
 'A_04_RIV':[(.9,1.9,88),(2.35,2.8,42),(3.1,3.75,-42)],
 'A_02_RAV':[(2.6,3.9,120),(4.3,4.95,88),(5.2,5.85,62),(6.25,13,None)],
 'A_06_ZDM':[(4.9,5.8,-105),(5.95,6.75,-84)],
}
NAMES = sorted(list(KEY)+list(BLOCK))
R_BALL = .11

def pchip(tk, yk, t):
    tk=np.asarray(tk,float); yk=np.asarray(yk,float)
    h=np.diff(tk); d=np.diff(yk)/h
    if len(tk)==2: return np.interp(t,tk,yk)
    m=np.zeros_like(yk); m[0]=d[0]; m[-1]=d[-1]
    for i in range(1,len(tk)-1):
        if d[i-1]*d[i]>0:
            w1=2*h[i]+h[i-1]; w2=h[i]+2*h[i-1]
            m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    i=np.clip(np.searchsorted(tk,t,side='right')-1,0,len(h)-1)
    u=(t-tk[i])/h[i]; u=np.clip(u,0,1)
    return ((1+2*u)*(1-u)**2*yk[i]+u*(1-u)**2*h[i]*m[i]+u*u*(3-2*u)*yk[i+1]+u*u*(u-1)*h[i]*m[i+1])

def gauss(x, sig):
    n=int(4*sig/DT); k=np.exp(-.5*(np.arange(-n,n+1)*DT/sig)**2); k/=k.sum()
    pre=2*x[0]-x[n:0:-1]; post=2*x[-1]-x[-2:-n-2:-1]
    return np.convolve(np.concatenate([pre,x,post]),k,'valid')

def smooth(a,b,x):
    u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)

def wander(seed, amp):
    r=np.random.default_rng(seed); o=np.zeros(N)
    for f in (.11,.19,.31): o+=np.sin(2*np.pi*(f*T+r.random()))*amp*r.uniform(.5,1)/2
    return o-o[0]

def wrap(a): return (a+np.pi)%(2*np.pi)-np.pi

def yaw_follow(target, y0):
    """Kritisch gedaempfter Winkelfolger mit Ratenlimit."""
    y=np.empty(N); v=0.; c=y0; w=11.
    for i in range(N):
        a=w*w*wrap(target[i]-c)-2*w*v
        v=np.clip(v+a*DT,-7.,7.); c+=v*DT; y[i]=c
    return y

def contact_point(pos,yaw,kind,foot):
    fwd={'kick':.40,'touch':.42,'dribble':.62}[kind]; side=.13 if foot=='R' else -.13
    c,s=np.cos(yaw),np.sin(yaw)
    return pos+np.array([c*fwd+s*side, s*fwd-c*side])

def build():
    P={};Y={}
    for n,w in KEY.items():
        w=np.array(w,float)
        xy=np.stack([gauss(pchip(w[:,0],w[:,k],T),.22) for k in (1,2)],1)
        P[n]=xy
    ball=None
    for it in range(3):
        # Blickrichtung braucht Ball, Ball braucht Blickrichtung -> kurz iterieren
        b=ball if ball is not None else np.stack([np.interp(T,[0,1.6,2.7,3.5,4.8,5.7,6.6,7.8,13],v) for v in
            ([-47.3,-47.3,-43.3,-42,-33,-31.5,-27,-19.3,7],[-3.2,-3.2,-15.7,-16.7,-30.8,-29.7,-18.8,-29.6,-24])],1)
        for n in KEY: Y[n]=facing(n,P[n],b)
        ev=[]
        for (t,n,k,f,l) in EVENTS:
            i=int(round(t/DT)); ev.append((t,i,contact_point(P[n][i],Y[n][i],k,f)))
        ball=np.empty((N,2)); ball[:]=ev[0][2]
        for j,(t,i,p) in enumerate(ev):
            kind=EVENTS[j][2]
            if j+1<len(ev): i1,p1=ev[j+1][1],ev[j+1][2]
            else:
                dt=.6; i1=i+int(round(dt/DT)); n=EVENTS[j][1]; e=min(i1,N-1)
                p1=contact_point(P[n][e],Y[n][e],'dribble','R')
            k=.12 if (kind=='kick') else .42
            u=np.clip((np.arange(i,min(i1,N-1)+1)-i)/(i1-i),0,1)[:,None]
            ball[i:min(i1,N-1)+1]=p+(p1-p)*(u*(1+k)-k*u*u)
    # ---- Blockspieler: verzoegerte Ballreaktion, Tempo-/Beschleunigungslimit, Abstandhaltung
    bs=np.stack([gauss(ball[:,k],.30) for k in (0,1)],1)
    tg={}
    for m,(n,(x,y,kx,ky,lag,off)) in enumerate(BLOCK.items()):
        o=np.array(off,float); L=int(lag/DT)
        bl=np.concatenate([np.repeat(bs[:1],L,0),bs])[:N]
        tg[n]=np.stack([gauss(x+kx*(bl[:,0]-ball[0,0])+pchip(o[:,0],o[:,1],T)+wander(m*2+1,.55),.25),
                        gauss(y+ky*(bl[:,1]-ball[0,1])+pchip(o[:,0],o[:,2],T)+wander(m*2+2,.55),.25)],1)
    names=list(BLOCK); pos=np.array([tg[n][0] for n in names]); vel=np.zeros_like(pos)
    tv=np.array([np.gradient(tg[n],DT,axis=0) for n in names]); tp=np.array([tg[n] for n in names])
    vel=tv[:,0].copy(); out=np.empty((len(names),N,2))
    kp=np.array([P[n] for n in KEY])
    for i in range(N):
        out[:,i]=pos
        a=9.*(tp[:,i]-pos)+6.*(tv[:,i]-vel)
        allp=np.concatenate([pos,kp[:,i]]); d=pos[:,None]-allp[None]; r=np.linalg.norm(d,axis=2); r[r<1e-6]=99
        a+=((np.clip(2.-r,0,None)*10/r)[:,:,None]*d).sum(1)
        s=np.linalg.norm(a,axis=1,keepdims=True); a*=np.minimum(1,5./np.maximum(s,1e-6))
        vel=vel+a*DT; s=np.linalg.norm(vel,axis=1,keepdims=True); vel*=np.minimum(1,7.8/np.maximum(s,1e-6))
        pos=pos+vel*DT
    for j,n in enumerate(names):
        P[n]=out[j]; Y[n]=facing(n,P[n],ball)
    return P,Y,ball

def facing(n,p,ball):
    v=np.stack([gauss(np.gradient(p[:,k],DT),.12) for k in (0,1)],1); sp=np.linalg.norm(v,axis=1)
    b=ball-p; ba=np.arctan2(b[:,1],b[:,0]); va=np.arctan2(v[:,1],v[:,0])
    dmax=np.interp(sp,[1.8,3,4,5,6],np.radians([180,115,65,30,8]))
    d=wrap(ba-va); d=np.clip(d,-dmax,dmax)
    tgt=np.where(sp<1.8,ba,va+d)
    for (a,e,deg) in FACE.get(n,[]):
        m=(T>=a)&(T<=e); tgt[m]=va[m] if deg is None else np.radians(deg)
    return yaw_follow(tgt,tgt[0])

def check(P,Y,ball):
    rep=[];ok=True
    for n in NAMES:
        v=np.gradient(P[n],DT,axis=0); a=np.gradient(v,DT,axis=0)
        s=np.linalg.norm(v,axis=1); am=np.linalg.norm(a,axis=1)[5:-5]
        rep.append(f"{n:10s} vmax {s.max():4.1f} amax {am.max():4.1f} @{T[5+am.argmax()]:4.1f}  start {P[n][0].round(1)} ende {P[n][-1].round(1)}")
        if s.max()>9 or am.max()>7: ok=False; rep[-1]+='  <<<'
    arr=np.array([P[n] for n in NAMES])
    for i in range(len(NAMES)):
        for j in range(i):
            d=np.linalg.norm(arr[i]-arr[j],axis=1); k=d.argmin()
            if d[k]<1.2: rep.append(f"Abstand {NAMES[i]}-{NAMES[j]} {d[k]:.2f} @ {T[k]:.2f}")
    i0=int(1.6/DT)
    for n in NAMES:
        if n[0]=='B':
            q=P[n][:i0+1]; inn=(q[:,0]<-36)&(abs(q[:,1])<20.16)
            if inn.any(): ok=False; rep.append(f"{n} zu frueh im Strafraum")
    for j in range(6):
        i,k=int(EVENTS[j][0]/DT),int(EVENTS[j+1][0]/DT)
        seg=np.linalg.norm(ball[k]-ball[i]); best=min((np.linalg.norm(P[n][i:k]-ball[i:k],axis=1).min(),n) for n in NAMES if n[0]=='B')
        rep.append(f"{EVENTS[j][4]:28s} {seg:5.1f} m, {seg/(T[k]-T[i]):4.1f} m/s, naechster Gegner {best[0]:.1f} m ({best[1]})")
    d=min((np.linalg.norm(P[n][int(7.8/DT):]-ball[int(7.8/DT):],axis=1).min(),n) for n in NAMES if n[0]=='B')
    rep.append(f"Dribbling naechster Gegner {d[0]:.1f} {d[1]}; Ball Start {ball[0].round(2)} Ende {ball[-1].round(2)}")
    # Ball im Spielerkoerper?
    for n in NAMES:
        d=np.linalg.norm(P[n]-ball,axis=1); 
        if d.min()<.3: rep.append(f"Ball in Koerper {n} {d.min():.2f} @ {T[d.argmin()]:.2f}")
    return ok,rep

if __name__=='__main__':
    P,Y,b=build(); ok,r=check(P,Y,b); print('\n'.join(r)); print('OK' if ok else 'NICHT OK')
    for (t,n,k,f,l) in EVENTS: print(t,n,'yaw',round(np.degrees(Y[n][int(t/DT)])))
