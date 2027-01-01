import sys, os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
from folk import *
import paint
def lab(l):
    X=l@np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]]).T/np.array([.9505,1,1.089])
    f=np.where(X>.008856,np.cbrt(X),7.787*X+16/116); return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
from PIL import Image
w=sys.argv[1]; p=Person(w)
G={}
for nm in ('head','body'):
    o_=getattr(paint,nm)
    def f(s,*a,_o=o_,_n=nm,**k):
        r=_o(s,*a,**k); G[_n]=(s,r); return r
    setattr(paint,nm,f)
import folk
for nm in ('head','body'):
    if hasattr(folk,nm): setattr(folk,nm,getattr(paint,nm))
import photo
_h=photo.head_skin
def hs(F,part,*a,**k):
    r=_h(F,part,*a,**k)
    if part==0: G['head']=(r[0],r)
    return r
photo.head_skin=hs
p.paint_head(384,'/tmp/sl_'+w+'_h'); p.paint_body(384,'/tmp/sl_'+w+'_b',(1,2,3))
def rd(f):
    a=np.array(Image.open(f+'_col.png').convert('RGB'))/255; return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
s=paint.Surface.__new__(paint.Surface)
F=p.F; h,b=G['head'][0],G['body'][0]
A,B=lab(rd('/tmp/sl_'+w+'_h'))[h.mask],lab(rd('/tmp/sl_'+w+'_b'))[b.mask]
P=h.P; ax=np.abs(P[:,0])
ch=(np.abs(ax-.045)<.015)&(P[:,2]<F.eye['L'][2]-.018)&(P[:,2]>F.mouth[2]+.008)&(P[:,1]<F.eye['L'][1]+.025)
fo=(ax<.03)&(P[:,2]>F.eye['L'][2]+.03)&(P[:,2]<F.eye['L'][2]+.05)&(P[:,1]<F.eye['L'][1]+.02)
m=b.m; hd=(m['hand']>.8)&(b.N[:,2]>.3); ar=(m['arm']>.8)&(m['hand']<.1)
tr=(m['arm']<.05)&(b.P[:,2]>p.F.chin-.45)&(b.P[:,2]<p.F.chin-.2)&(b.N[:,1]>.4)
for k,v in (('cheek',A[ch]),('forehead',A[fo]),('back of hand',B[hd]),('arm',B[ar]),('trunk back',B[tr])): print(w,k,len(v),v.mean(0).round(1))
