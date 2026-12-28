
"""阶段 1：各实验组、打乱、植入信号、按用户聚类的 AUC 误差。"""
from data import *
import data as _d, time
from scipy.stats import rankdata
from concurrent.futures import ThreadPoolExecutor
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
from sklearn.linear_model import LogisticRegression
def gru(x,f,st,y,n,seed,K,noseq=0,E=8,H=16,M=16,epochs=6,lr=5e-3,wd=1e-4,x2=None,f2=None,test=True):
    """n=(训练,验证,测试)。返回 (验证打分, 测试打分[1+附加组, 测试数], 最佳轮次, 各轮验证损失)"""
    a,b,c=n; c=c if test else 0; N=a+b+c; x=np.ascontiguousarray(x[:N]); L=x.shape[1]; F=0 if f is None else f.shape[2]; f=None if f is None else np.ascontiguousarray(f[:N],np.float32); st=np.ascontiguousarray(st[:N],np.float32)
    nx=0 if (x2 is None or not test) else len(x2); xx=None if not nx else np.ascontiguousarray(np.concatenate(x2)); ff=None if (not nx or f2 is None) else np.ascontiguousarray(np.concatenate(f2),np.float32)
    pv=np.empty(b,np.float32); pt=np.empty((1+nx)*c+1,np.float32); vl=np.empty(epochs,np.float32); U8,FL=ctypes.c_uint8,ctypes.c_float; yy=np.ascontiguousarray(y[:N])
    be=_d._lib.fit(a,b,c,nx,L,K,F,st.shape[1],P(x,U8),P(f,FL),P(st,FL),P(yy,U8),P(xx,U8),P(ff,FL),noseq,E,H,M,epochs,ctypes.c_double(lr),ctypes.c_double(wd),ctypes.c_uint64(seed),P(pv,FL),P(pt,FL),P(vl,FL))
    return pv,pt[:(1+nx)*c].reshape(1+nx,c),be,vl
def auc(y,s):
    y=y.astype(bool); r=rankdata(s); m=y.sum(); return (r[y].sum()-m*(m+1)/2)/m/(~y).sum()
def infl(y,s):
    """AUC 及每个样本的贡献（DeLong 影响值，已除以样本数、去均值），按用户相加后平方和即为聚类稳健方差。"""
    y=y.astype(bool); m,n=y.sum(),(~y).sum(); r=rankdata(s); v=np.empty(len(s)); v[y]=(r[y]-rankdata(s[y]))/n; v[~y]=1-(r[~y]-rankdata(s[~y]))/m; a=v[y].mean(); v[y]=(v[y]-a)/m; v[~y]=(v[~y]-a)/n; return a,v
def perm(x,block,pad,rng,*arr):
    """同一 block 内随机打乱；补位（pad）留在最左边。block 越大表示越早。"""
    key=-block.astype(np.float64)+rng.random(x.shape)*.999; key[x==pad]=-1e9; o=np.argsort(key,1,kind='stable'); r=[np.take_along_axis(x,o,1)]
    for a in arr: r.append(np.take_along_axis(a,o[:,:,None],1))
    return r
def std(F,n0): m,s=F[:n0].mean(0),F[:n0].std(0)+1e-6; return np.clip((F-m)/s,-6,6).astype(np.float32)
def tokfeats(x,k,PAD=36):
    """最近 k 条的无序统计（任务一）。"""
    w=x[:,-k:]; v=w<PAD; b=np.where(v,w%12,99); mt=np.where(v,w//12,0); li=b<8; fin=(b>=4)&(b<8); sk=b<2; org=li&(b%2==1); f=[li.sum(1),fin.sum(1),sk.sum(1),org.sum(1),(sk&org).sum(1)]
    for m in (1,2): f+=[((mt>=m)&li).sum(1),((mt>=m)&fin).sum(1),((mt>=m)&sk).sum(1)]
    return np.stack(f,1).astype(np.float32)
def since(x,PAD=36):
    """距最近一次某类行为过去了几条事件（任务一）。"""
    L=x.shape[1]; v=x<PAD; b=np.where(v,x%12,99); mt=np.where(v,x//12,0); r=[]
    for c in (b<2,(b>=2)&(b<4),(b>=4)&(b<6),(b>=6)&(b<8),(b<8)&(b%2==1),(b<8)&(b%2==0),b==9,mt>=1,mt>=2): r.append(np.where(c.any(1),L-1-(L-1-np.argmax(c[:,::-1],1)),L+1))
    return np.stack(r,1).astype(np.float32)
def last_tokens(x,k=5,PAD=36):
    w=x[:,-k:].astype(int); b=np.where(w<PAD,w%12,-1); return np.concatenate([np.where(b<8,b//2,4+b-8),np.where(b<8,b%2,-1),np.where(w<PAD,w//12,-1)],1).astype(np.float32)
def gbdt(F,y,n,seed=0,test=True):
    a,b,c=n; m=HGB(max_iter=600,learning_rate=.06,max_leaf_nodes=31,min_samples_leaf=60,l2_regularization=2,early_stopping=True,n_iter_no_change=25,random_state=seed).fit(F[:a],y[:a],X_val=F[a:a+b],y_val=y[a:a+b])
    return m.decision_function(F[a:a+b]),(m.decision_function(F[a+b:a+b+c]) if test else None),m.n_iter_

def plant_pair(x,cf,y,block,pad,m1,m2,rng,q,rate=.6):
    """植入一对先后随机的标记（同一打乱窗口内相邻）；m1 在前者，q 比例的负例改为正例。返回新数据和(有标记,m1在前)。"""
    x=x.copy(); y=y.copy(); cf=None if cf is None else cf.copy(); n,L=x.shape; a=rng.integers(0,L-1,n); r=np.arange(n); has=(rng.random(n)<rate)&(x[r,a]!=pad)&(block[r,a]==block[r,a+1]); first=rng.random(n)<.5; i=np.flatnonzero(has)
    x[i,a[i]]=np.where(first[i],m1,m2); x[i,a[i]+1]=np.where(first[i],m2,m1)
    if cf is not None: cf[i,a[i]]=0; cf[i,a[i]+1]=0
    y[has&first&(y==0)&(rng.random(n)<q)]=1; return x,cf,y,has,first&has
def plant_old(x,cf,y,lo,hi,pad,m1,rng,q,rate=.5):
    """在较早的历史（第 lo 至 hi 个位置，从最早算起）换入一个稀少标记；有标记者 q 比例的负例改为正例。"""
    x=x.copy(); y=y.copy(); cf=None if cf is None else cf.copy(); n=len(x); a=rng.integers(lo,hi,n); r=np.arange(n); has=(rng.random(n)<rate)&(x[r,a]!=pad); i=np.flatnonzero(has); x[i,a[i]]=m1
    if cf is not None: cf[i,a[i]]=0
    y[has&(y==0)&(rng.random(n)<q)]=1; return x,cf,y,has
def value(y,score,base,sig):
    """植入信号值多少：在已有打分之上，再加入信号本身，AUC 提高多少点（逻辑回归，同一批验证数据）。"""
    f=lambda c: auc(y,LogisticRegression(C=1e3).fit(c,y).decision_function(c)); z=score.reshape(-1,1); A=np.concatenate([z,base.reshape(-1,1)],1).astype(float); return 100*(f(np.concatenate([A,sig.reshape(-1,1)],1))-f(A))
