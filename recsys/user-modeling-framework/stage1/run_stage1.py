
"""阶段 1 正式运行。用法：python run_stage1.py <数据与 so 目录> <结果目录>"""
import os, sys, time, pathlib, numpy as np
os.environ.setdefault('OMP_NUM_THREADS','2'); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import data; from arms import *
Dp,Out=pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]); Out.mkdir(parents=True,exist_ok=True); data.load(Dp/'gru2.so'); SEEDS=(1,2,3); T0=time.time()
def retrieval(d,N):
    """全部历史中同歌曲、同歌手的收听次数、听过半、跳过、喜欢，以及距上次多少天。"""
    u,i,e=N['u'],N['i'],N['e']; out=[]; idx=np.arange(len(d['t']),dtype=np.uint64); now=d['t'][e-1]
    for c in ('item','art'):
        k=(d['u'].astype(np.uint64)<<np.uint64(50))|(d[c].astype(np.uint64)<<np.uint64(26))|idx; o=np.argsort(k); ks=k[o]; b=(u.astype(np.uint64)<<np.uint64(50))|(d[c][i].astype(np.uint64)<<np.uint64(26)); lo=np.searchsorted(ks,b); hi=np.searchsorted(ks,b|e.astype(np.uint64))
        cs=lambda v: np.r_[0,np.cumsum(v[o].astype(np.int64))]; f=[(lambda C:(C[hi]-C[lo]).astype(float))(cs(v)) for v in (d['listen'],d['fin'],d['skip'],d['typ']==2)]; last=np.where(hi>lo,(now-d['t'][o[np.maximum(hi-1,0)]])/data.DAY,400.)
        out+=[np.log1p(f[0]),np.log1p(f[1]),np.log1p(f[2]),np.log1p(f[3]),(f[1]+1.26)/(f[0]+2),np.log1p(last)]
    return np.stack(out,1).astype(np.float32)
def runall(tag,jobs,y,n,res):
    def do(j):
        nm,s,mk,yy,nn=j; a,k=mk(s); t=time.time(); pv,pt,be,vl=gru(*a,yy,nn,s,**k); return nm,s,pt,be,time.time()-t,vl
    with ThreadPoolExecutor(2) as ex:
        for nm,s,pt,be,dt,vl in ex.map(do,jobs):
            res[f'VL|{nm}#{s}']=vl.copy()
            res[f'{nm}#{s}']=pt[0].copy()
            for q in range(1,len(pt)): res[f'{nm}t{q}#{s}']=pt[q].copy()
            if s==3: print(f'{tag} {nm} 最佳轮 {be} 用时 {dt:.0f}s 累计 {time.time()-T0:.0f}s',flush=True)
def quarter(n,rng,*arr):
    k=np.sort(rng.choice(n[0],n[0]//4,replace=False)); idx=np.r_[k,np.arange(n[0],sum(n))]; return (len(k),n[1],n[2]),[None if a is None else a[idx] for a in arr]
def task1():
    N=dict(np.load(Dp/'next.npz')); n=tuple(int(v) for v in N['n']); y=N['y']; te=slice(n[0]+n[1],None); X=N['x']; x=np.ascontiguousarray(X[:,-64:]); tf=N['tf']; age=N['age']; cand=N['cand']; S=N['S']; res={}
    d=data.read(Dp); R=retrieval(d,N); del d
    st=std(np.concatenate([cand,state_feats(S)],1),n[0]); str_=std(np.concatenate([cand,state_feats(S),R],1),n[0]); k8=np.ascontiguousarray(((63-np.arange(64))//8)[None].repeat(len(x),0)).astype(np.float32); day=np.floor(age); z0=np.zeros_like(age)
    rg=lambda s,c: np.random.default_rng([s,c]); K=40; C=dict(M=32)
    xp,_,yp,hp,fp=plant_pair(x,None,y,k8,36,37,38,rg(0,1),.48); Xo,_,yo,ho=plant_old(X,None,y,0,192,36,37,rg(0,2),.35)
    sd=lambda m: std(np.concatenate([cand,np.log1p(S.reshape(len(S),4,8)[:,:,list(m)]).reshape(len(S),-1)],1),n[0])
    nq,(xq,Xq,stq,yq,kq)=quarter(n,rg(0,3),x,X,st,y,k8)
    J=[]
    def add(nm,mk,yy=y,nn=n): J.extend((nm,s,mk,yy,nn) for s in SEEDS)
    add('1',lambda s:((x,tf,st),dict(K=K,**C)))
    add('2',lambda s:((x,None,st),dict(K=K,x2=[perm(x[te],k8[te],36,rg(s,11))[0],perm(x[te],z0[te],36,rg(s,12))[0]],**C)))
    add('3',lambda s:((perm(x,k8,36,rg(s,13))[0],None,st),dict(K=K,**C))); add('3d',lambda s:((perm(x,day,36,rg(s,14))[0],None,st),dict(K=K,**C))); add('4',lambda s:((perm(x,z0,36,rg(s,15))[0],None,st),dict(K=K,**C)))
    add('p2',lambda s:((xp,None,st),dict(K=K,**C)),yp); add('p3',lambda s:((perm(xp,k8,36,rg(s,16))[0],None,st),dict(K=K,**C)),yp)
    o1=np.ascontiguousarray(x[:,:1]); e8=dict(K=K,noseq=1,M=32,epochs=8)
    add('s',lambda s:((o1,None,st),e8)); add('s8',lambda s:((o1,None,sd((0,1))),e8)); add('s16',lambda s:((o1,None,sd((0,1,2,3))),e8)); add('c',lambda s:((o1,None,std(cand,n[0])),e8)); add('sr',lambda s:((o1,None,str_),e8))
    add('h16',lambda s:((np.ascontiguousarray(X[:,-16:]),None,st),dict(K=K,**C))); add('h256',lambda s:((X,None,st),dict(K=K,**C))); add('2r',lambda s:((x,None,str_),dict(K=K,**C)))
    add('ps',lambda s:((o1,None,st),e8),yo); add('ph',lambda s:((Xo,None,st),dict(K=K,**C)),yo)
    add('2q',lambda s:((xq,None,stq),dict(K=K,**C)),yq,nq); add('3q',lambda s:((perm(xq,kq,36,rg(s,17))[0],None,stq),dict(K=K,**C)),yq,nq); add('sq',lambda s:((np.ascontiguousarray(xq[:,:1]),None,stq),e8),yq,nq); add('h256q',lambda s:((Xq,None,stq),dict(K=K,**C)),yq,nq)
    F5=np.concatenate([cand,state_feats(S)]+[tokfeats(x,k) for k in (4,8,16,64)]+[since(x)],1)
    for nm,F in (('5',F5),('6',np.concatenate([F5,last_tokens(x)],1)),('5r',np.concatenate([F5,R],1)),('gs',np.concatenate([cand,state_feats(S)],1)),('gsr',np.concatenate([cand,state_feats(S),R],1))): res[nm+'#0']=gbdt(F,y,n)[1].astype(np.float32); print('任务一 GBDT',nm,f'{time.time()-T0:.0f}s',flush=True)
    runall('任务一',J,y,n,res); np.savez_compressed(Out/'task1.npz',y=y[te],yp=yp[te],yo=yo[te],u=N['u'][te],i=N['i'][te],match=x[te][:,-1],day=N['day'][te],**res)
def task2():
    N=dict(np.load(Dp/'future.npz')); n=tuple(int(v) for v in N['n']); te=slice(n[0]+n[1],None); x,cf,tf,age,S,xd,dl,tab=[N[k] for k in ('x','cf','tf','age','S','xd','daily','tab')]; full=np.concatenate([cf,tf],2); wk=np.floor(age/7); z0=np.zeros_like(age); K=5; C=dict(M=32); rg=lambda s,c: np.random.default_rng([s,c,2])
    st=std(state_feats(S),n[0]); sd=lambda m: std(np.log1p(S.reshape(len(S),4,8)[:,:,list(m)]).reshape(len(S),-1),n[0]); o1=np.ascontiguousarray(x[:,:1]); e8=dict(K=K,noseq=1,M=32,epochs=8); G5=np.concatenate([tab,state_feats(S)],1); y=N['y']; res={}
    xp,cp,yp,hp,fp=plant_pair(x,cf,y,wk,3,1,2,rg(0,1),.16); xo,do,yo,ho=plant_old(xd,dl,y,0,120,3,2,rg(0,2),.135); nq,(xq,cq,stq,yq,wq,xdq,dq)=quarter(n,rg(0,3),x,cf,st,y,wk,xd,dl); J=[]
    def add(nm,mk,yy=y,nn=n): J.extend((nm,s,mk,yy,nn) for s in SEEDS)
    def sh(x,cf,b,s,c): a,f=perm(x,b,3,rg(s,c),cf); return a,f
    def two(s): a=[sh(x[te],cf[te],wk[te],s,11),sh(x[te],cf[te],z0[te],s,12)]; return dict(K=K,x2=[v[0] for v in a],f2=[v[1] for v in a],**C)
    def main(pre,yy,ex):
        add(pre+'1',lambda s:((x,full,st),dict(K=K,**C)),yy); add(pre+'2',lambda s:((x,cf,st),two(s) if ex else dict(K=K,**C)),yy); add(pre+'3',lambda s:((*sh(x,cf,wk,s,13),st),dict(K=K,**C)),yy); add(pre+'s',lambda s:((o1,None,st),e8),yy); add(pre+'hd',lambda s:((xd,dl,st),dict(K=K,**C)),yy)
        for nm,F in ((pre+'5',G5),(pre+'gs',state_feats(S))): res[nm+'#0']=gbdt(F,yy,n)[1].astype(np.float32)
    main('',y,True); add('4',lambda s:((*sh(x,cf,z0,s,15),st),dict(K=K,**C))); add('p2',lambda s:((xp,cp,st),dict(K=K,**C)),yp); add('p3',lambda s:((*sh(xp,cp,wk,s,16),st),dict(K=K,**C)),yp)
    add('s8',lambda s:((o1,None,sd((0,1))),e8)); add('s16',lambda s:((o1,None,sd((0,1,2,3))),e8)); add('ps',lambda s:((o1,None,st),e8),yo); add('ph',lambda s:((xo,do,st),dict(K=K,**C)),yo)
    add('2q',lambda s:((xq,cq,stq),dict(K=K,**C)),yq,nq); add('3q',lambda s:((*sh(xq,cq,wq,s,17),stq),dict(K=K,**C)),yq,nq); add('sq',lambda s:((np.ascontiguousarray(xq[:,:1]),None,stq),e8),yq,nq); add('hdq',lambda s:((xdq,dq,stq),dict(K=K,**C)),yq,nq)
    main('z',N['y0'],False); runall('任务二',J,y,n,res); np.savez_compressed(Out/'task2.npz',y=y[te],yp=yp[te],yo=yo[te],yz=N['y0'][te],u=N['u'][te],T=N['T'][te],**res)
if __name__=='__main__':
    if '--task1' not in sys.argv: task2()
    task1(); print('全部完成',f'{time.time()-T0:.0f}s')
