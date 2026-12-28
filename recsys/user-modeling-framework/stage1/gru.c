
// Small GRU classifier for event sequences, batch laid out as SIMD lanes.
// input per step: event-type embedding + F continuous features (may be absent); head: tanh MLP on [last h, mean h, static vector]
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#ifndef R
#define R float
#endif
#define B 64
typedef struct { uint64_t s; } rng;
static inline uint64_t nx(rng*r){ uint64_t z=(r->s+=0x9E3779B97F4A7C15ULL); z=(z^(z>>30))*0xBF58476D1CE4E5B9ULL; z=(z^(z>>27))*0x94D049BB133111EBULL; return z^(z>>31);}
static inline double un(rng*r){ return (nx(r)>>11)*(1.0/9007199254740992.0);}
static double gs(rng*r){ double u=un(r)+1e-300,v=un(r); return sqrt(-2*log(u))*cos(6.283185307179586*v);}
static inline R cl(R v){ return v>30?30:(v<-30?-30:v); }  // 限幅，避免指数溢出
static inline void sigv(R*x){ for(int b=0;b<B;b++) x[b]=(R)1/((R)1+(R)exp(-cl(x[b]))); }
static inline void tanv(R*x){ for(int b=0;b<B;b++) x[b]=(R)2/((R)1+(R)exp(-2*cl(x[b])))-(R)1; }
typedef struct { int L,K,S,E,T,H,M,I,P; int oE,oW[3],oU[3],ob[3],oP,obp,oV,oc,np; } net;
static void layout(net*n){ n->I=n->E+n->T; n->P=2*n->H+n->S; int o=0; n->oE=o;o+=n->K*n->E;
  for(int g=0;g<3;g++){n->oW[g]=o;o+=n->H*n->I;n->oU[g]=o;o+=n->H*n->H;n->ob[g]=o;o+=n->H;}
  n->oP=o;o+=n->M*n->P;n->obp=o;o+=n->M;n->oV=o;o+=n->M;n->oc=o;o+=1;n->np=o; }
typedef struct { R *x,*h,*z,*r,*c,*rh,*mean,*u,*lg; R *dh,*dz,*dr,*dc,*drh,*dx,*dm; } buf;
static R* al(size_t n){ void*p; if(posix_memalign(&p,64,n*sizeof(R)+64)) return 0; memset(p,0,n*sizeof(R)); return p; }
static void mkbuf(const net*n,buf*b){ int L=n->L,H=n->H; b->x=al((size_t)L*n->I*B);b->h=al((size_t)(L+1)*H*B);b->z=al((size_t)L*H*B);b->r=al((size_t)L*H*B);b->c=al((size_t)L*H*B);b->rh=al((size_t)L*H*B);b->mean=al(H*B);b->u=al(n->M*B);b->lg=al(B);b->dh=al(H*B);b->dz=al(H*B);b->dr=al(H*B);b->dc=al(H*B);b->drh=al(H*B);b->dx=al(n->I*B);b->dm=al(H*B);}
static void frbuf(buf*b){ R**p=(R**)b; for(size_t i=0;i<sizeof(buf)/sizeof(R*);i++) free(p[i]); }
static inline void matadd(R*o,const R*W,const R*x,int no,int ni){ for(int i=0;i<no;i++){R*oi=o+i*B; for(int j=0;j<ni;j++){R w=W[i*ni+j];const R*xj=x+j*B; for(int b=0;b<B;b++) oi[b]+=w*xj[b];}} }
static inline void backadd(R*gW,R*dx,const R*W,const R*x,const R*d,int no,int ni){ for(int i=0;i<no;i++){const R*di=d+i*B; for(int j=0;j<ni;j++){const R*xj=x+j*B;R w=W[i*ni+j],s=0; if(dx){R*dxj=dx+j*B; for(int b=0;b<B;b++){s+=di[b]*xj[b];dxj[b]+=w*di[b];}} else for(int b=0;b<B;b++) s+=di[b]*xj[b]; gW[i*ni+j]+=s;}} }
// types: idx[b] gives row; xt rows of length L
static void fwd(const net*n,const R*p,buf*k,const uint8_t*tp,const float*tf,const float*st,int noseq){
  int L=n->L,H=n->H,I=n->I,E=n->E; memset(k->h,0,(size_t)(noseq?L+1:1)*H*B*sizeof(R)); memset(k->mean,0,H*B*sizeof(R));
  if(!noseq) for(int t=0;t<L;t++){
    R*x=k->x+(size_t)t*I*B; for(int b=0;b<B;b++){const R*e=p+n->oE+tp[b*L+t]*E; for(int j=0;j<E;j++)x[j*B+b]=e[j]; for(int j=0;j<n->T;j++)x[(E+j)*B+b]=(R)tf[(size_t)(b*L+t)*n->T+j];}
    R*h=k->h+(size_t)t*H*B,*hn=h+H*B,*z=k->z+(size_t)t*H*B,*r=k->r+(size_t)t*H*B,*c=k->c+(size_t)t*H*B,*rh=k->rh+(size_t)t*H*B;
    R*g[2]={z,r}; for(int q=0;q<2;q++){ for(int i=0;i<H;i++)for(int b=0;b<B;b++)g[q][i*B+b]=p[n->ob[q]+i]; matadd(g[q],p+n->oW[q],x,H,I); matadd(g[q],p+n->oU[q],h,H,H); for(int i=0;i<H;i++)sigv(g[q]+i*B);}
    for(int i=0;i<H*B;i++)rh[i]=r[i]*h[i];
    for(int i=0;i<H;i++)for(int b=0;b<B;b++)c[i*B+b]=p[n->ob[2]+i]; matadd(c,p+n->oW[2],x,H,I); matadd(c,p+n->oU[2],rh,H,H); for(int i=0;i<H;i++)tanv(c+i*B);
    for(int i=0;i<H*B;i++){hn[i]=h[i]+z[i]*(c[i]-h[i]);k->mean[i]+=hn[i]/L;}
  }
  const R*W=p+n->oP; const R*hl=k->h+(size_t)L*H*B;
  for(int i=0;i<n->M;i++){R*u=k->u+i*B; for(int b=0;b<B;b++)u[b]=p[n->obp+i];
    for(int j=0;j<H;j++){R a=W[i*n->P+j],m=W[i*n->P+H+j]; for(int b=0;b<B;b++)u[b]+=a*hl[j*B+b]+m*k->mean[j*B+b];}
    for(int j=0;j<n->S;j++){R a=W[i*n->P+2*H+j]; for(int b=0;b<B;b++)u[b]+=a*(R)st[b*n->S+j];} tanv(u);}
  for(int b=0;b<B;b++)k->lg[b]=p[n->oc]; for(int i=0;i<n->M;i++)for(int b=0;b<B;b++)k->lg[b]+=p[n->oV+i]*k->u[i*B+b];
}
static double bwd(const net*n,const R*p,R*g,buf*k,const uint8_t*tp,const float*st,const uint8_t*y,int noseq){
  int L=n->L,H=n->H,I=n->I,E=n->E; memset(g,0,n->np*sizeof(R)); double ls=0; R dl[B],du[B];
  for(int b=0;b<B;b++){R s=(R)1/((R)1+(R)exp(-cl(k->lg[b]))); dl[b]=(s-y[b])/B; double a=k->lg[b]; ls+=(a>0?a:0)-a*y[b]+log1p(exp(-fabs(a)));}
  for(int b=0;b<B;b++)g[n->oc]+=dl[b]; memset(k->dh,0,H*B*sizeof(R)); memset(k->dm,0,H*B*sizeof(R));
  const R*W=p+n->oP; R*gW=g+n->oP; const R*hl=k->h+(size_t)L*H*B;
  for(int i=0;i<n->M;i++){const R*u=k->u+i*B;R v=p[n->oV+i],s=0,sb=0; for(int b=0;b<B;b++){s+=dl[b]*u[b];du[b]=dl[b]*v*(1-u[b]*u[b]);sb+=du[b];} g[n->oV+i]+=s;g[n->obp+i]+=sb;
    for(int j=0;j<H;j++){R a=W[i*n->P+j],m=W[i*n->P+H+j],s1=0,s2=0; for(int b=0;b<B;b++){s1+=du[b]*hl[j*B+b];s2+=du[b]*k->mean[j*B+b];k->dh[j*B+b]+=a*du[b];k->dm[j*B+b]+=m*du[b];} gW[i*n->P+j]+=s1;gW[i*n->P+H+j]+=s2;}
    for(int j=0;j<n->S;j++){R s1=0; for(int b=0;b<B;b++)s1+=du[b]*(R)st[b*n->S+j]; gW[i*n->P+2*H+j]+=s1;}}
  if(!noseq) for(int t=L-1;t>=0;t--){
    const R*x=k->x+(size_t)t*I*B,*h=k->h+(size_t)t*H*B,*z=k->z+(size_t)t*H*B,*r=k->r+(size_t)t*H*B,*c=k->c+(size_t)t*H*B,*rh=k->rh+(size_t)t*H*B;
    for(int i=0;i<H*B;i++){R d=k->dh[i]+k->dm[i]/L; k->dz[i]=d*(c[i]-h[i])*z[i]*(1-z[i]); k->dc[i]=d*z[i]*(1-c[i]*c[i]); k->dh[i]=d*(1-z[i]);}
    memset(k->dx,0,I*B*sizeof(R)); memset(k->drh,0,H*B*sizeof(R));
    backadd(g+n->oW[2],k->dx,p+n->oW[2],x,k->dc,H,I); backadd(g+n->oU[2],k->drh,p+n->oU[2],rh,k->dc,H,H);
    for(int i=0;i<H*B;i++){k->dr[i]=k->drh[i]*h[i]*r[i]*(1-r[i]); k->dh[i]+=k->drh[i]*r[i];}
    R*d[2]={k->dz,k->dr}; for(int q=0;q<2;q++){backadd(g+n->oW[q],k->dx,p+n->oW[q],x,d[q],H,I);backadd(g+n->oU[q],k->dh,p+n->oU[q],h,d[q],H,H);}
    R*da[3]={k->dz,k->dr,k->dc}; for(int q=0;q<3;q++)for(int i=0;i<H;i++){R s=0;for(int b=0;b<B;b++)s+=da[q][i*B+b];g[n->ob[q]+i]+=s;}
    for(int b=0;b<B;b++){R*e=g+n->oE+tp[b*L+t]*E; for(int j=0;j<E;j++)e[j]+=k->dx[j*B+b];}
  }
  return ls/B;
}
static void init(const net*n,R*p,rng*r,double base){ for(int i=0;i<n->np;i++)p[i]=0; for(int i=0;i<n->K*n->E;i++)p[n->oE+i]=0.5*gs(r);
  for(int g=0;g<3;g++){for(int i=0;i<n->H*n->I;i++)p[n->oW[g]+i]=gs(r)/sqrt(n->I);for(int i=0;i<n->H*n->H;i++)p[n->oU[g]+i]=gs(r)/sqrt(n->H);} for(int i=0;i<n->H;i++)p[n->ob[0]+i]=-1;
  for(int i=0;i<n->M*n->P;i++)p[n->oP+i]=gs(r)/sqrt(n->P); for(int i=0;i<n->M;i++)p[n->oV+i]=gs(r)/sqrt(n->M); p[n->oc]=base; }
static void pred(const net*n,const R*p,buf*k,int N,const uint8_t*x,const float*tf,const float*st,int noseq,uint8_t*tb,float*fb,float*sb,float*out){
  int L=n->L,S=n->S; for(int i=0;i<N;i+=B){ for(int b=0;b<B;b++){int j=i+b<N?i+b:N-1; memcpy(tb+b*L,x+(size_t)j*L,L); if(n->T)memcpy(fb+(size_t)b*L*n->T,tf+(size_t)j*L*n->T,(size_t)L*n->T*sizeof(float)); if(S)memcpy(sb+b*S,st+(size_t)j*S,S*sizeof(float));} fwd(n,p,k,tb,fb,sb,noseq); for(int b=0;b<B&&i+b<N;b++)out[i+b]=(float)k->lg[b]; } }
// rows are ordered train | val | test. xte2/tfe2: optional extra versions of the test rows (test-time-only shuffles)
int fit(int ntr,int nva,int nte,int nx2,int L,int K,int F,int S,const uint8_t*x,const float*tf,const float*st,const uint8_t*y,const uint8_t*xte2,const float*tfe2,
        int noseq,int E,int H,int M,int epochs,double lr,double wd,uint64_t seed,float*pva,float*pte,float*vloss){
  net n={0}; n.L=L;n.K=K;n.S=S;n.E=E;n.H=H;n.M=M;n.T=F; layout(&n); buf k; mkbuf(&n,&k); rng r={seed*7919+13};
  R*p=al(n.np),*g=al(n.np),*m=al(n.np),*v=al(n.np),*best=al(n.np); double pos=0; for(int i=0;i<ntr;i++)pos+=y[i]; pos/=ntr; init(&n,p,&r,log(pos/(1-pos)));
  int*o=malloc(ntr*sizeof(int)); for(int i=0;i<ntr;i++)o[i]=i; uint8_t*tb=calloc(B*L,1),yb[B]; float*fb=calloc((size_t)B*L*(F+1),4),*sb=calloc(B*(S+1),4),*pv=malloc(nva*4);
  int nb=ntr/B,tot=nb*epochs,step=0; double bl=1e9; int be=0; size_t rw=(size_t)L*F;
  for(int ep=0;ep<epochs;ep++){ for(int i=ntr-1;i>0;i--){int j=nx(&r)%(i+1),t=o[i];o[i]=o[j];o[j]=t;}
    for(int q=0;q<nb;q++){ for(int b=0;b<B;b++){int j=o[q*B+b]; memcpy(tb+b*L,x+(size_t)j*L,L); yb[b]=y[j]; if(F&&!noseq)memcpy(fb+b*rw,tf+j*rw,rw*4); if(S)memcpy(sb+b*S,st+(size_t)j*S,S*4);}
      fwd(&n,p,&k,tb,fb,sb,noseq); bwd(&n,p,g,&k,tb,sb,yb,noseq); step++;
      double gn=0; for(int i=0;i<n.np;i++)gn+=g[i]*g[i]; gn=sqrt(gn); R sc=gn>1?1/gn:1; double a=lr*0.5*(1+cos(M_PI*step/tot))*fmin(1,step/200.0); double c1=1-pow(.9,step),c2=1-pow(.999,step);
      for(int i=0;i<n.np;i++){R gi=g[i]*sc; m[i]=(R).9*m[i]+(R).1*gi; v[i]=(R).999*v[i]+(R).001*gi*gi; p[i]-=(R)a*((m[i]/(R)c1)/((R)sqrt(v[i]/(R)c2)+(R)1e-8)+(R)wd*p[i]);} }
    pred(&n,p,&k,nva,x+(size_t)ntr*L,tf?tf+ntr*rw:0,S?st+(size_t)ntr*S:0,noseq,tb,fb,sb,pv); double vl=0; for(int i=0;i<nva;i++){double a=pv[i];vl+=(a>0?a:0)-a*y[ntr+i]+log1p(exp(-fabs(a)));} vl/=nva; if(vloss)vloss[ep]=vl; if(vl<bl){bl=vl;be=ep+1;memcpy(best,p,n.np*sizeof(R));memcpy(pva,pv,nva*4);} }
  size_t s0=ntr+nva; if(nte)pred(&n,best,&k,nte,x+s0*L,tf?tf+s0*rw:0,S?st+s0*S:0,noseq,tb,fb,sb,pte);
  for(int q=0;q<nx2;q++) pred(&n,best,&k,nte,xte2+(size_t)q*nte*L,tfe2?tfe2+(size_t)q*nte*rw:0,S?st+s0*S:0,noseq,tb,fb,sb,pte+(size_t)(q+1)*nte);
  frbuf(&k);free(p);free(g);free(m);free(v);free(best);free(o);free(tb);free(fb);free(sb);free(pv); return be; }
// exponentially decayed counters, updated event by event. ev: sorted by user then time. q: queries sorted the same way; state uses events strictly before the query (index < qidx)
void ema(int64_t nq,const int64_t*ustart,const int64_t*qidx,const double*qt,const double*t,const float*sig,int ns,const double*tau,int nt,float*out){
  int D=ns*nt; double s[256]; int64_t cu=-1,i=0; double last=0;
  for(int64_t q=0;q<nq;q++){ if(ustart[q]!=cu){cu=ustart[q];i=cu;last=t[cu];for(int d=0;d<D;d++)s[d]=0;}
    for(;i<qidx[q];i++){ double dt=t[i]-last; last=t[i]; for(int k=0;k<nt;k++){double f=dt>0?exp(-dt/tau[k]):1; for(int j=0;j<ns;j++){double*z=s+k*ns+j;*z=*z*f+sig[i*ns+j];}} }
    double dt=qt[q]-last; for(int k=0;k<nt;k++){double f=dt>0?exp(-dt/tau[k]):1; for(int j=0;j<ns;j++)out[q*D+k*ns+j]=(float)(s[k*ns+j]*f);} } }
// numerical gradient check on one batch; returns max relative error over nchk random parameters
double gradcheck(int L,int K,int S,int E,int H,int M,int F,uint64_t seed,int nchk){ net n={0}; n.T=F; n.L=L;n.K=K;n.S=S;n.E=E;n.H=H;n.M=M;layout(&n);buf k;mkbuf(&n,&k);rng r={seed};R*p=al(n.np),*g=al(n.np),*g2=al(n.np);init(&n,p,&r,-1);
  uint8_t*tp=malloc(B*L),y[B];float*tf=malloc((size_t)B*L*(F+1)*4),*st=malloc(B*(S+1)*4);for(int i=0;i<B*L;i++)tp[i]=nx(&r)%K;for(int i=0;i<B*L*F;i++)tf[i]=gs(&r);for(int i=0;i<B*S;i++)st[i]=gs(&r);for(int b=0;b<B;b++)y[b]=nx(&r)&1;
  fwd(&n,p,&k,tp,tf,st,0);bwd(&n,p,g,&k,tp,st,y,0);double mx=0;for(int q=0;q<nchk;q++){int i=nx(&r)%n.np;double e=1e-5,s=p[i];p[i]=s+e;fwd(&n,p,&k,tp,tf,st,0);double a=bwd(&n,p,g2,&k,tp,st,y,0);p[i]=s-e;fwd(&n,p,&k,tp,tf,st,0);double c=bwd(&n,p,g2,&k,tp,st,y,0);p[i]=s;double num=(a-c)/(2*e),er=fabs(num-g[i])/(fabs(num)+fabs(g[i])+1e-7);if(er>mx)mx=er;}
  frbuf(&k);return mx;}
