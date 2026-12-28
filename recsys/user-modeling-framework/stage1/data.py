
"""阶段 1：Yambda-50M 数据构造。时间戳是收听的结束时间，因此预测时点定为上一首收听结束时，历史截到那一条为止。"""
import ctypes, os, numpy as np, polars as pl, pathlib
DAY=86400.; HL=0.6931471805599453
_lib=None
def load(path):
    global _lib; _lib=ctypes.CDLL(str(path)); _lib.fit.restype=ctypes.c_int
def P(a,ty): return None if a is None else a.ctypes.data_as(ctypes.POINTER(ty))
def ema(ustart,qidx,qt,t,sig,half):
    """指数衰减计数。half：半衰期（秒）。每个事件到来时即可用旧状态加新事件更新，不必重读历史。"""
    tau=np.asarray(half,float)/HL; out=np.empty((len(qidx),sig.shape[1]*len(tau)),np.float32); sig=np.ascontiguousarray(sig,np.float32); t=np.ascontiguousarray(t,np.float64)
    o=np.lexsort((qidx,ustart)); a,b,c=[np.ascontiguousarray(z[o],ty) for z,ty in ((ustart,np.int64),(qidx,np.int64),(qt,np.float64))]; r=np.empty_like(out)
    _lib.ema(ctypes.c_int64(len(o)),P(a,ctypes.c_int64),P(b,ctypes.c_int64),P(c,ctypes.c_double),P(t,ctypes.c_double),P(sig,ctypes.c_float),sig.shape[1],P(tau,ctypes.c_double),len(tau),P(r,ctypes.c_float)); out[o]=r; return out
def read(folder):
    E=pl.read_parquet(folder/'flat_50m_multi_event.parquet'); A=pl.read_parquet(folder/'artist_item_mapping.parquet').group_by('item_id').agg(pl.col('artist_id').min())
    E=E.join(A,on='item_id',how='left',maintain_order='left')
    d=dict(t=E['timestamp'].to_numpy().astype(np.float64), item=E['item_id'].to_numpy(), art=E['artist_id'].fill_null(0).to_numpy(), typ=E['event_type'].to_physical().to_numpy().astype(np.int8), org=E['is_organic'].to_numpy().astype(np.int8), ratio=E['played_ratio_pct'].fill_null(0).to_numpy().astype(np.float32), ln=E['track_length_seconds'].fill_null(0).to_numpy().astype(np.float32))
    u=E['uid'].to_numpy(); d['u']=np.unique(u,return_inverse=True)[1].astype(np.int32); st=np.flatnonzero(np.r_[True,u[1:]!=u[:-1]]); d['ustart']=st; d['uend']=np.r_[st[1:],len(u)]
    d['listen']=d['typ']==0; d['fin']=d['listen']&(d['ratio']>50); d['skip']=d['listen']&(d['ratio']<10); return d
def signals(d):
    l=d['listen']; return np.stack([l,d['fin'],d['skip'],l&(d['org']==1),d['skip']&(d['org']==1),d['typ']==2,(d['typ']==1)|(d['typ']==4),np.where(l,d['ratio']/100*d['ln']/3600,0)],1).astype(np.float32)
SIG=['听歌数','听过半','跳过','主动收听','主动且跳过','喜欢','不喜欢或取消喜欢','时长']
def state_feats(S,ns=8):
    """对数计数，加上每个时间尺度的听过半比例、跳过比例、主动比例。"""
    nt=S.shape[1]//ns; Z=S.reshape(len(S),nt,ns); r=np.stack([(Z[:,:,j]+p*2)/(Z[:,:,0]+2) for j,p in ((1,.63),(2,.27),(3,.52))],2); return np.concatenate([np.log1p(Z).reshape(len(S),-1),r.reshape(len(S),-1)],1).astype(np.float32)
# ---------- 任务一：下一首会不会听过一半 ----------
PADN,M1N,M2N,KN=36,37,38,39
def pick(d,lo,hi,per,rng,minhist=64):
    i=np.flatnonzero(d['listen']&(d['t']>=lo*DAY)&(d['t']<hi*DAY)&(np.arange(len(d['t']))-d['ustart'][d['u']]>=minhist+20)); i=i[rng.permutation(len(i))]; o=np.argsort(d['u'][i],kind='stable'); i=i[o]; uu=d['u'][i]; f=np.r_[0,np.flatnonzero(np.diff(uu))+1]; rk=np.arange(len(i))-np.repeat(f,np.diff(np.r_[f,len(i)])); return i[rk<per]
def build_next(d,rng,L=256,per=(24,6,15),days=((60,200),(200,207),(207,250))):
    idx=[pick(d,*w,p,rng) for w,p in zip(days,per)]; idx=[i[rng.permutation(len(i))] for i in idx]; n=[len(i) for i in idx]; i=np.concatenate(idx); u=d['u'][i]
    # 上一条时间更早的收听：历史到它为止（含）
    lis=np.flatnonzero(d['listen']); firstsame=np.searchsorted(d['t'][lis]+d['u'][lis]*1e9, d['t'][i]+u*1e9, side='left')-1; e=lis[firstsame]+1; assert (d['u'][e-1]==u).all() and (d['t'][e-1]<d['t'][i]).all()
    now=d['t'][e-1]; pb=np.digitize(d['ratio'],[10,50.5,95]).astype(np.int8); base=np.where(d['listen'],pb*2+d['org'],8+d['typ']-1).astype(np.int8)       # 0–7 收听（播放程度×是否主动），8–11 其他行为
    x=np.empty((len(i),L),np.uint8); tf=np.empty((len(i),64,2),np.float32); age=np.empty((len(i),64),np.float32)
    for c0 in range(0,len(i),20000):                      # 分批，控制内存；时间信息只留最近 64 条
        k=slice(c0,c0+20000); pos=e[k,None]-L+np.arange(L)[None]; ok=pos>=d['ustart'][u[k]][:,None]; q=np.where(ok,pos,0); ii=i[k,None]
        match=np.where(d['item'][q]==d['item'][ii],2,np.where((d['art'][q]==d['art'][ii])&(d['art'][ii]>0),1,0)); x[k]=np.where(ok,base[q]+12*match,PADN)
        q,ok=q[:,-64:],ok[:,-64:]; tt=np.where(ok,d['t'][q],now[k,None]); gap=np.diff(tt,axis=1,prepend=tt[:,:1]); tf[k]=np.stack([np.log1p(np.maximum(gap,0))/4-1,np.log1p(now[k,None]-tt)/6-1],2); age[k]=(now[k,None]-tt)/DAY
    # 歌曲和歌手的整体情况只用第 60 天以前的数据
    old=d['listen']&(d['t']<60*DAY); ni=int(max(d['item'].max(),0))+1; ci=np.bincount(d['item'][old],minlength=ni); fi=np.bincount(d['item'][old],weights=d['fin'][old],minlength=ni); na=int(d['art'].max())+1; ca=np.bincount(d['art'][old],minlength=na); fa=np.bincount(d['art'][old],weights=d['fin'][old],minlength=na); ca[0]=0; fa[0]=0
    it,ar=d['item'][i],d['art'][i]; ra=(fa[ar]+.63*20)/(ca[ar]+20); ri=(fi[it]+ra*10)/(ci[it]+10); hr=2*np.pi*(now%DAY)/DAY
    cand=np.stack([np.log(np.maximum(d['ln'][i],10)),np.log1p(ci[it]),ri,np.log1p(ca[ar]),ra,d['org'][i],np.sin(hr),np.cos(hr)],1).astype(np.float32)
    S=ema(d['ustart'][u],e,now,d['t'],signals(d),[3600,DAY,7*DAY,60*DAY])
    return dict(n=n,u=u,y=d['fin'][i].astype(np.uint8),x=x,tf=tf,age=age,cand=cand,S=S,day=(d['t'][i]/DAY).astype(np.float32),e=e,i=i)
# ---------- 任务二：未来 14 天周均收听是否降到前 4 周的一半以下 ----------
NORM,PADU,M1U,M2U,KU=0,1,2,3,4
def build_future(d,L=64,Ts=(tuple(range(60,176,5)),(190,197),(212,226,240)),LD=180):
    n=len(d['ustart']); l=d['listen']; day=np.floor(d['t']/DAY).astype(int); ND=302
    sig=signals(d); DM=np.zeros((n,ND,8),np.float32); np.add.at(DM,(d['u'],day),sig)
    # 听歌段：上一次收听结束到本次开始超过 30 分钟就算新的一段
    li=np.flatnonzero(l); ul,tl=d['u'][li],d['t'][li]; du=d['ratio'][li]/100*d['ln'][li]; new=np.r_[True,(ul[1:]!=ul[:-1])|(tl[1:]-du[1:]-tl[:-1]>1800)]; sid=np.cumsum(new)-1; ns=sid[-1]+1
    b=lambda w=None: np.bincount(sid,weights=w,minlength=ns); c=b(); su=ul[new]; send=tl[np.r_[np.flatnonzero(new)[1:]-1,len(li)-1]]
    lk=np.flatnonzero(d['typ']==2); k=np.searchsorted(tl+ul*1e9,d['t'][lk]+d['u'][lk]*1e9); k=np.minimum(k,len(li)-1); likes=np.bincount(sid[k],minlength=ns)
    F=np.stack([np.log1p(c)/2-1,b(d['fin'][li])/c-.63,b(d['skip'][li])/c-.27,b(d['org'][li])/c-.52,np.log1p(likes),np.log1p(b(du)/600)/1.5-1],1).astype(np.float32); us=np.searchsorted(su,np.arange(n)); 
    out=[];cnt=[]
    for grp in Ts:
        m=0
        for T in grp:
            w=DM[:,T-28:T,0].sum(1)/4; f=DM[:,T:T+14,0].sum(1)/2; uu=np.flatnonzero(w>=5); out.append(np.stack([uu,np.full(len(uu),T),(f[uu]<.5*w[uu]),(f[uu]==0)],1).astype(int)); m+=len(uu)
        cnt.append(m)
    Q=np.concatenate(out); r=np.random.default_rng(7); o=np.concatenate([a+r.permutation(m) for a,m in zip(np.r_[0,np.cumsum(cnt)[:-1]],cnt)]); Q=Q[o]; u,T,y,y0=Q.T
    e=np.searchsorted(send+su*1e9,T*DAY+u*1e9); pos=e[:,None]-L+np.arange(L)[None]; ok=pos>=us[u][:,None]; q=np.where(ok,pos,0); x=np.where(ok,NORM,PADU).astype(np.uint8); cf=np.where(ok[:,:,None],F[q],0).astype(np.float32)
    now=T*DAY; tt=np.where(ok,send[q],now[:,None]); gap=np.diff(tt,axis=1,prepend=tt[:,:1]); gap[(~ok)|(np.c_[np.zeros(len(ok),bool),~ok[:,:-1]])]=0; tf=np.stack([np.log1p(np.maximum(gap,0)/DAY)-.5,np.log1p((now[:,None]-tt)/DAY)/2-1],2).astype(np.float32)
    ev=np.searchsorted(d['t']+d['u']*1e9,now+u*1e9); S=ema(d['ustart'][u],ev,now.astype(float),d['t'],sig,[2*DAY,7*DAY,28*DAY,90*DAY])
    # 每日序列（检验 H1 用）
    daily=np.empty((len(u),LD,6),np.float32); xd=np.empty((len(u),LD),np.uint8)
    for c0 in range(0,len(u),20000):
        k=slice(c0,c0+20000); dd=T[k,None]-LD+np.arange(LD)[None]; first=np.floor(d['t'][d['ustart'][u[k]]]/DAY)[:,None]; okd=(dd>=0)&(dd>=first); Z=DM[u[k,None],np.maximum(dd,0)]; c=Z[:,:,0]; g=np.maximum(c,1)
        D_=np.stack([np.log1p(c)/2-.7,np.where(c>0,Z[:,:,1]/g-.63,0),np.where(c>0,Z[:,:,2]/g-.27,0),np.where(c>0,Z[:,:,3]/g-.52,0),np.log1p(Z[:,:,5]),(c>0)-.4],2); D_[~okd]=0; daily[k]=D_; xd[k]=np.where(okd,NORM,PADU)
    W=lambda a,b_: DM[u[:,None],T[:,None]-np.arange(a+1,b_+1)[None]].sum(1)
    win=[W(0,1),W(0,3),W(0,7),W(7,14),W(14,28),W(0,28),W(0,60)]; act=np.stack([(DM[u[:,None],T[:,None]-np.arange(1,k+1)[None]][:,:,0]>0).sum(1) for k in (7,14,28,60)],1)
    nse=np.stack([((age:=(now[:,None]-tt)/DAY)<k).sum(1)-(~ok).sum(1)*(1) for k in (7,28)],1); lastd=(now-send[np.maximum(e-1,0)])/DAY
    tab=np.concatenate([np.log1p(np.stack(win,1).reshape(len(u),-1)),act,nse,lastd[:,None],(now/DAY-d['t'][d['ustart'][u]]/DAY)[:,None]],1).astype(np.float32)
    return dict(n=cnt,u=u,T=T,y=y.astype(np.uint8),y0=y0.astype(np.uint8),x=x,cf=cf,tf=tf,age=((now[:,None]-tt)/DAY).astype(np.float32),S=S,xd=xd,daily=daily,tab=tab)
