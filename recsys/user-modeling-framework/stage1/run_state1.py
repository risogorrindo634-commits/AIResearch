
"""阶段 1 补充：任务一换成丰富统计后，原始历史还有没有额外价值。"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from run_stage1 import *
def main():
    N=dict(np.load(Dp/'next.npz')); n=tuple(int(v) for v in N['n']); te=slice(n[0]+n[1],None); X,y=N['x'],N['y']; x=np.ascontiguousarray(X[:,-64:]); res={}; J=[]; K=40; o1=np.ascontiguousarray(x[:,:1]); e8=dict(K=K,noseq=1,M=32,epochs=8)
    F5=np.concatenate([N['cand'],state_feats(N['S'])]+[tokfeats(x,k) for k in (4,8,16,64)]+[since(x)],1); st=std(np.concatenate([F5,np.log1p(F5[:,52:])],1),n[0]); print('统计维数',F5.shape[1]); Xo,_,yo,ho=plant_old(X,None,y,0,192,36,37,np.random.default_rng([0,2]),.35)
    def add(nm,mk,yy): J.extend((nm,s,mk,yy,n) for s in SEEDS)
    add('sC',lambda s:((o1,None,st),e8),y); add('hC',lambda s:((X,None,st),dict(K=K,M=32)),y); add('psC',lambda s:((o1,None,st),e8),yo); add('phC',lambda s:((Xo,None,st),dict(K=K,M=32)),yo)
    res['gC#0']=gbdt(F5,y,n)[1].astype(np.float32); runall('补充一',J,y,n,res); np.savez_compressed(Out/'state1.npz',y=y[te],yo=yo[te],u=N['u'][te],**res); print('完成')
if __name__=='__main__': main()
