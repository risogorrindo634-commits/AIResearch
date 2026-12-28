
"""阶段 0 结果分析：读取各次重复，按写定的规则下判定。"""
import glob, numpy as np, pandas as pd
from scipy.stats import norm, t as tdist, beta
DELTA = .005
def verdict(d, se, crit95=1.959964, crit90=1.644854, delta=DELTA):
    d, se = np.asarray(d), np.asarray(se)
    diff = (np.abs(d) - crit95*se > 0) & (np.abs(d) >= delta); eq = (np.abs(d) + crit90*se < delta)
    return np.where(diff, np.where(d>0,'有差异','有差异(反向)'), np.where(eq, '等效', '未定'))
def contrast(f, g, A, B):
    nm, a, c = f[g+'|n'], f[g+'|a'], f[g+'|c'].astype(float); w = np.zeros(len(nm)); sv = 0.
    for arm, s in ((A,1),(B,-1)):
        i = np.array([x.split('#')[0]==arm for x in nm]); w[i] = s/i.sum()
        if i.sum()>1: sv += a[i].var(ddof=1)/i.sum()
    return w@a, np.sqrt(w@c@w), np.sqrt(w@c@w + sv)
CMP = [ # 组, 前者, 后者, 检验, 答案（1 有 / 0 无 / nan 不计分）
 ('A2','2','3','细顺序',1),('A1','2','3','细顺序',1),('B','2','3','细顺序',0),('C','2','3','细顺序',0),('D','2','3','细顺序',0),('E','2','3','细顺序',0),('F','2','3','细顺序',0),
 ('A2','3','4','远近',0),('B','3','4','远近',1),('C','3','4','远近',0),
 ('A2','1','2','时间间隔',0),('A1','1','2','时间间隔',0),('B','1','2','时间间隔',np.nan),('C','1','2','时间间隔',0),('D','1','2','时间间隔',0),('E','1','2','时间间隔',1),('F','1','2','时间间隔',0),
 ('P1','sh','s','H1 状态够不够',0),('P2','sh','s','H1 状态够不够',1),
 ('A2w','2','3','训练不足:细顺序',1),('P2w','sh','s','训练不足:H1',1),
 ('C_plant','2','3','植入对照',1),('A2w_plant','2','3','植入对照(训练不足)',1),
 ('P1','d_sh','d_s','删去对照',1),('P2','d_sh','d_s','删去对照',1),('P2w','d_sh','d_s','删去对照(训练不足)',1),
 ('P1_plant','sh','s','植入对照',1),('P2_plant','sh','s','植入对照',1),('P2w_plant','sh','s','植入对照(训练不足)',1),
 ('A2','2','3r','重打乱',1),('D','2','3r','重打乱',0),('A2','3r','3','重打乱-固定打乱',0),('D','3r','3','重打乱-固定打乱',0)]
for _w in ('A2','A1','B','C','D','E','F'):
    CMP += [(_w,'2','2t3','仅测试时周内打乱',np.nan),(_w,'2','2t4','仅测试时全部打乱',np.nan),(_w,'1','5','序列对GBDT',np.nan),(_w,'15','5','集成对GBDT',np.nan)]
def table(folder):
    R = []
    for p in sorted(glob.glob(folder+'/rep_*.npz')):
        f = np.load(p); rep = int(p[-7:-4])
        for g,A,B,test,ans in CMP:
            d,s1,s2 = contrast(f,g,A,B); R.append((rep,g,A,B,test,ans,d,s1,s2,int(f[g+'|pos'])))
    T = pd.DataFrame(R, columns=['rep','world','A','B','test','truth','d','se_test','se_seed','pos'])
    T['v'] = verdict(T.d, T.se_test); T['v_seed'] = verdict(T.d, T.se_seed); return T
def cp(k,n): return (0. if k==0 else beta.ppf(.025,k,n-k+1)), (1. if k==n else beta.ppf(.975,k+1,n-k))
