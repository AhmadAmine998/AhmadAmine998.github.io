"""Hero graphic: a closed track with successive laps converging on a racing line. Writes an inline SVG include."""
import numpy as np, math

# control points of a circuit (clockwise), hand-placed in a 1000 x 640 box
P = np.array([[140,560],[330,600],[560,600],[760,560],[900,460],[920,310],[840,200],[700,160],[590,210],[520,300],[420,335],[300,290],[215,190],[130,150],[70,230],[70,430]], float)

def catmull_closed(P, n=600):
    m=len(P); pts=[]
    for i in range(m):
        p0,p1,p2,p3=P[(i-1)%m],P[i],P[(i+1)%m],P[(i+2)%m]
        for t in np.linspace(0,1,n//m,endpoint=False):
            t2,t3=t*t,t*t*t
            pts.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t2+(-p0+3*p1-3*p2+p3)*t3))
    return np.array(pts)

C=catmull_closed(P, 720)
# arc-length resample
d=np.linalg.norm(np.diff(np.vstack([C,C[:1]]),axis=0),axis=1); s=np.concatenate([[0],np.cumsum(d)]); L=s[-1]
u=np.linspace(0,L,720,endpoint=False)
Cx=np.interp(u,s,np.append(C[:,0],C[0,0])); Cy=np.interp(u,s,np.append(C[:,1],C[0,1])); C=np.stack([Cx,Cy],1)
# tangent, normal, curvature
T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
N=np.stack([-T[:,1],T[:,0]],1)
dT=np.gradient(T,axis=0); kappa=(dT[:,0]*N[:,0]+dT[:,1]*N[:,1])/ (L/720)
def smooth(x,w):
    k=np.ones(w)/w; xp=np.concatenate([x[-w:],x,x[:w]]); return np.convolve(xp,k,mode='same')[w:-w]
kappa=smooth(kappa,25)
W=34.0  # half width
inner=C+N*W; outer=C-N*W
# racing line: offset toward the inside of each corner, bounded, smoothed; preview of upcoming corners
race=np.clip(kappa*9000,-0.72*W,0.72*W)
race=smooth(np.roll(race,-18),40)
rng=np.random.default_rng(7)
laps=[]
n_laps=6
for i in range(n_laps):
    a=1-(i/(n_laps-1))          # 1 early .. 0 final
    noise=smooth(rng.normal(0,1,720),30); noise/=np.abs(noise).max()
    off=(1-a)*race + a*(0.55*W*noise) + a*0.15*W*np.sin(np.linspace(0,6*math.pi,720)+i)
    off=np.clip(off,-0.85*W,0.85*W)
    laps.append(C+N*off[:,None])
def path(pts, close=True, step=6):
    # Catmull-Rom through every step-th point, emitted as cubic Beziers
    q=pts[::step]; m=len(q); out=[f'M{q[0][0]:.1f},{q[0][1]:.1f}']
    for i in range(m):
        p0,p1,p2,p3=q[(i-1)%m],q[i],q[(i+1)%m],q[(i+2)%m]
        c1=p1+(p2-p0)/6; c2=p2-(p3-p1)/6
        out.append(f'C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}')
    return ' '.join(out)+(' Z' if close else '')
def length(pts):
    q=np.vstack([pts,pts[:1]]); return float(np.linalg.norm(np.diff(q,axis=0),axis=1).sum())
svg=['<svg class="hero-track" viewBox="0 0 1000 640" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="hero-track-title"><title id="hero-track-title">Successive laps on a closed track converge from a cautious first lap to a fast racing line</title>']
svg.append(f'<path class="track-edge" d="{path(outer)}"/>')
svg.append(f'<path class="track-edge" d="{path(inner)}"/>')
# start line
i0=0; a=inner[i0]; b=outer[i0]
svg.append(f'<path class="track-start" d="M{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f}"/>')
for i,lap in enumerate(laps):
    Ln=length(lap)
    svg.append(f'<path class="lap" style="--i:{i};--len:{Ln:.0f}" pathLength="1000" d="{path(lap)}"/>')
svg.append('</svg>')
open('_includes/hero-track.svg','w').write('\n'.join(svg))
print('laps', n_laps, 'track length', round(L))


# The page-head watermark reuses the two edge paths only.
import re as _re
_svg = open('_includes/hero-track.svg').read()
_edges = _re.findall(r'<path class="track-edge"[^>]*/>', _svg)
with open('_includes/track-outline.svg', 'w') as _f:
    _f.write('<svg class="track-outline" viewBox="0 0 1000 640" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">\n' + '\n'.join(_edges) + '\n</svg>\n')
