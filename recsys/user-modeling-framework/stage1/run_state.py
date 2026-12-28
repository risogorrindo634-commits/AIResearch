
"""阶段 1 补充：任务二的小状态缺了什么。用法：python run_state.py <数据与 so 目录> <结果目录>"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from run_stage1 import *
def main():
    N=dict(np.load(Dp/'future.npz')); n=tuple(int(v) for v in N['n']); te=slice(n[0]+n[1],None); xd,dl,tab,S,y,yz=[N[k] for k in ('xd','daily','tab','S','y','y0')]; base=state_feats(S); K=5; C=dict(M=32); e8=dict(K=K,noseq=1,M=32,epochs=8); o1=np.ascontiguousarray(xd[:,:1]); res={}; J=[]
    sets=dict(A=np.concatenate([base,tab[:,40:41]],1),B=np.concatenate([base,tab[:,40:41],tab[:,56:]],1),C=np.concatenate([tab,base],1)); xo,do,yo,ho=plant_old(xd,dl,y,0,120,3,2,np.random.default_rng([0,2,2]),.135)
    def add(nm,mk,yy): J.extend((nm,s,mk,yy,n) for s in SEEDS)
    for k,F in sets.items():
        st=std(F,n[0])
        for p,yy in (('',y),)+((('z',yz),) if k!='A' else ()):
            add(f'{p}s{k}',lambda s,st=st:((o1,None,st),e8),yy); add(f'{p}hd{k}',lambda s,st=st:((xd,dl,st),dict(K=K,**C)),yy); res[f'{p}g{k}#0']=gbdt(F,yy,n)[1].astype(np.float32)
        if k=='C': add('psC',lambda s,st=st:((o1,None,st),e8),yo); add('phC',lambda s,st=st:((xo,do,st),dict(K=K,**C)),yo)
        if k=='B':
            for L in (28,60): add(f'h{L}B',lambda s,st=st,L=L:((np.ascontiguousarray(xd[:,-L:]),np.ascontiguousarray(dl[:,-L:]),st),dict(K=K,**C)),y)
    runall('补充',J,y,n,res); np.savez_compressed(Out/'state.npz',y=y[te],yo=yo[te],yz=yz[te],u=N['u'][te],**res); print('完成',f'{time.time()-T0:.0f}s')
if __name__=='__main__': main()
