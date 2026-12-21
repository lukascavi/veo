import json, math, numpy as np
V=json.load(open('variante_3x_rollei.json',encoding='utf-8')); L=V['kameras'][0]['linse']; k=L['k']; S=36.0
thd=lambda t: t*(1+t*t*(k[0]+t*t*(k[1]+t*t*(k[2]+t*t*k[3]))))
rr=max(math.hypot((u-L['cx'])/L['fx'],(v-L['cy'])/L['fy']) for u in (0,L['w']-1) for v in (0,L['h']-1))
ts=np.arange(0,math.pi,0.0005); d=np.gradient(thd(ts),ts)
grenze=ts[np.argmax(d<0.5)] if (d<0.5).any() else math.pi
print('Ecke r_norm',round(rr,3),'thd(grenze)',round(thd(grenze),3),'grenze_deg',round(math.degrees(grenze),1),'max thd',round(thd(ts).max(),3),'bei',round(math.degrees(ts[np.argmax(thd(ts))]),1))
r_edge_x=max(L['cx'],L['w']-1-L['cx'])/L['fx']; r_edge_y=max(L['cy'],L['h']-1-L['cy'])/L['fy']
def fit(tmax):
    th=np.linspace(0,tmax,400); rpx=L['fx']*thd(th); rmm=rpx*S/L['w']; w=np.gradient(rpx,th)
    A=np.c_[rmm,rmm**2,rmm**3,rmm**4]; c,*_=np.linalg.lstsq(A*w[:,None],-th*w,rcond=None)
    r=rmm.copy()
    for _ in range(50):
        f=-(np.c_[r,r**2,r**3,r**4]@c)-th; df=-(np.c_[np.ones_like(r),2*r,3*r**2,4*r**3]@c); r-=f/df
    return th,rpx,np.abs(r-rmm)*L['w']/S
th,rpx,e=fit(grenze)
for lim in (0.5,1,2,5):
    ok=rpx[e>lim]; print(f'Fehler>{lim}px ab r={ok.min():.0f}px' if len(ok) else f'nie >{lim}px')
print('max',e.max().round(2),'bei r_px',rpx[e.argmax()].round(0),'| Rand x',round(L['fx']*r_edge_x),'Rand y',round(L['fy']*r_edge_y),'Ecke',round(L['fx']*rr),'Profilgrenze r_px',round(L['fx']*thd(grenze)))
print('--- Fehler über r (Fit bis Profilgrenze)')
for rq in (200,500,1000,1127,1500,1800):
    i=np.argmin(abs(rpx-rq)); print(f'r={rq}px: {e[i]:.2f}px')
# Alternative: direkte Minimierung des Pixelfehlers (Gauss-Newton auf r(θ))
from numpy.linalg import lstsq
def fit_px(tmax, it=30):
    th=np.linspace(1e-4,tmax,600); rpx=L['fx']*thd(th); rmm=rpx*S/L['w']
    A=np.c_[rmm,rmm**2,rmm**3,rmm**4]; c,*_=lstsq(A,-th,rcond=None)
    for _ in range(it):
        r=rmm.copy()
        for _ in range(50):
            f=-(np.c_[r,r**2,r**3,r**4]@c)-th; df=-(np.c_[np.ones_like(r),2*r,3*r**2,4*r**3]@c); r-=f/df
        df=-(np.c_[np.ones_like(r),2*r,3*r**2,4*r**3]@c)
        J=-np.c_[r,r**2,r**3,r**4]/df[:,None]  # dr/dc
        dc,*_=lstsq(J,(rmm-r),rcond=None); c=c+dc
    return rpx,np.abs(r-rmm)*L['w']/S
for name,tm in (('bis Profilgrenze',grenze),('bis Rand oben/unten (1127px)',None)):
    if tm is None:
        tm=ts[np.argmin(abs(L['fx']*thd(ts[:int(grenze/0.0005)])-1127))]
    rp,ee=fit_px(tm); print('Pixel-Fit',name,': max',ee.max().round(2),'px, P95',np.percentile(ee,95).round(2))
