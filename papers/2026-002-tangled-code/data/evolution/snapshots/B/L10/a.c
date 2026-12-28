#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include <immintrin.h>
typedef uint32_t u; typedef uint8_t b; typedef int32_t i;
typedef struct{b s[32];uint64_t m;uint64_t c;b z[16];}E;
#define KK 0xf1e93u
#define KB 21
#define HB 1536
static E e[1<<(32-KB)] __attribute__((aligned(64)));
static uint16_t x[256] __attribute__((aligned(64)));
typedef struct{i n,m,x,e;i a;u b;i l,h;}S;
typedef struct{S s[4];}R;
#define t_ s[1].h
#define c_ s[2].a
#define k_ s[3].a
static R r[2312] __attribute__((aligned(64)));
typedef int64_t __attribute__((may_alias)) I6;
#define GS ((I6*)(r+2048))
static __m256i e5,c0,c1,c2,c3,c4,c5,c6,c7,c8,c9,d0,d1,d2,d3,d4,d5,d6,d7,d8,d9;
typedef struct{u a[2][136],b[2][136],c[2][136],d[2][136];const b*p[2][136];__m256i w[136],x[136];uint64_t q[280];u m[136];}Z0;
static Z0 zz[2] __attribute__((aligned(64)));
static u q[8];
#define g_ s[0].h
#define NN (-2147483647-1)
#define mu(a,v) ((a)->g_=(1026-(i)(((a)-r)&~15))*128&-(i)(v))
__attribute__((constructor)) static void z(void){
#define BB(...) _mm256_broadcastsi128_si256(_mm_setr_epi8(__VA_ARGS__))
#define DD _mm256_set1_epi32
 c0=_mm256_set1_epi8(44);c1=_mm256_set1_epi8(10);c2=_mm256_set1_epi8(48);c3=_mm256_set1_epi8(9);
 e5=_mm256_insert_epi8(_mm256_set1_epi8(13),10,30);c4=_mm256_set1_epi16(0x010a);c5=DD(0x00010064);
 c6=BB(9,9,9,9,9,9,9,9,127,9,9,9,0x56,0x56,9,9);
 c7=BB(10,1,10,1,10,1,10,1,1,0,0,0,1,127,0,0);
 c8=_mm256_broadcastsi128_si256(_mm_setr_epi16(100,1,100,1,1,0,1,0));
 c9=_mm256_broadcastsi128_si256(_mm_setr_epi16(10000,1,1,16384,10000,1,16384,1));
 d0=BB(-1,-1,-1,-1,-1,-1,-1,-1,-1,0,0,-1,0,0,-1,-1);
 d1=BB(0,1,2,3,4,5,6,7,8,9,0x51,0x52,0x53,0x54,0x55,0x56);
 d2=_mm256_setr_epi32(0x60<<14,-1,0x64<<14,0x66<<14,0x78<<14,-1,0x7d<<14,-1);
 d3=_mm256_setr_epi32(999999,0,999999,5000,1000,0,1,0);
 d4=_mm256_setr_epi32(999999,0,1500,5000,1000,0,1,0);
 d5=_mm256_setr_epi32(32,0,0,96,64,0,80,0);
 d6=_mm256_setr_epi8(0,1,0,1,4,5,4,5,8,9,8,9,12,13,12,13,2,3,2,3,6,7,6,7,10,11,10,11,14,15,14,15);
 d7=DD(0x2c);d8=DD(0x7f01);d9=DD(10000);
 for(i j=0;j<256;j++)x[j]=(b)"0123456789abcdef"[j>>4]|"0123456789abcdef"[j&15]<<8;
 for(i j=1024;j<2048;j++)r[j].t_=j-1024u<2?1:2147483647;
 for(i f=1;f<10;f++)for(i g=1;g<5;g++)for(i h=1;h<8;h++){
  i c=f+1+g,d=c+3+h;u m=1u<<f|1u<<c|1u<<(c+2)|1u<<d|1u<<(d+3);E*w=e+(m*KK>>KB);
  memset(w,128,32);w->m=m|(uint64_t)((f+g+h)&1?0:0x30)<<32;w->c=c;
  for(i j=0;j<f;j++)w->s[12-f+j]=j;
  for(i j=0;j<g;j++)w->s[16-g+j]=f+1+j;
  for(i j=0;j<h;j++)w->s[24-h+j]=3+j;
  w->s[24]=1;w->s[25]=3;if(h>6)w->s[26]=2;w->s[28]=4+h;w->s[29]=5+h;
 }
}
#define N0 0x4000000000003840ull
#define N1 0x0010351ffff00001ull
#define N2 0x40000000fff00002ull
#define N3 0x40000000fff00003ull
static const uint64_t ts[16] __attribute__((aligned(64)))={N0,N2,N0,N1,N0,N3,N0,N1,N0,N0,N1,N1,N2,N2,N3,N3};
#undef N0
#undef N1
#undef N2
#undef N3
#define AL(s,z,U,Z) if(s==(S*)z+1){i h=U<158401;z->k_+=h;s->a=h?160001:0;s->b=h?1<<30:158401;}else{u h=(s->a&3)*2+(U>=14400)+(~Z&8);z->c_+=h==7;memcpy(&s->a,ts+h,8);}
__attribute__((noinline)) static const b*y(const b*p,const b*f){
 const b*n=memchr(p,10,f-p),*o=p,*ne;if(!n)n=f;ne=n;n-=n>p&&n[-1]==13;
 u T=0,s=0,v=0,g=0,c=0,k,w;i j,V;
 for(j=0;o<n&&(k=*o-48u)<10;o++,j++){if(j==9)goto B;T=T*10+k;c^=*o;}
 if(!j||o==n||*o!=44)goto B;
 o++;for(j=0;o<n&&(k=*o-48u)<10;o++,j++){if(j==4)goto B;s=s*10+k;c^=*o;}
 if(!j||s>1023||n-o<7||*o!=44||o[2]!=44)goto B;
 w=o[1];c^=w;if(w=='T')w=0;else if(w=='P')w=1;else if(w=='H')w=2;else if(w=='V')w=3;else if(w=='M')w=4;else goto B;
 o+=3;if(*o==45)g=1,c^=45,o++;
 for(j=0;o<n&&(k=*o-48u)<10;o++,j++){if(j==6)goto B;v=v*10+k;c^=*o;}
 if(!j||n-o!=3||*o!=44)goto B;
 for(j=1;j<3;j++){k=o[j];if(!(k-48<10||k-97<6))goto B;}
 c^=44;if(o[1]!=(x[c]&255)||o[2]!=x[c]>>8){q[1]++;goto Q;}
 V=g?-(i)v:(i)v;
 if((w==1&&V<0)||(w==2&&(u)V>1000)||(w==3&&(u)V>5000)||(w==4&&(u)V>1)){q[2]++;goto Q;}
 {R*a=r+s;S*d=a->s+w;
 if((i)T<=a->t_){if(a->t_-(i)T<=1000000){q[3]++;q[5]+=a->t_==(i)T;goto Q;}
  q[4]++;a->g_=0;for(j=0;j<4;j++)a->s[j].e=-2147483647-1;a->s[0].a=14400;a->s[0].b=1u<<30;a->s[1].a=0;a->s[1].b=158401;}
 q[3]++;a->t_=T;if(w==4){q[7]++;mu(a,V);goto Q;}if(a->g_){q[6]++;goto Q;}if(!w)V=V<-400?-400:V>1500?1500:V;
 d->n++;GS[d-(S*)r]+=V;d->l=V;if(V<d->m)d->m=V;if(V>d->x)d->x=V;
 if(d->e==-2147483647-1)d->e=V*16;else d->e+=(V*16-d->e)/8;
 if((u)(d->e-d->a)<d->b)AL(d,a,d->e,-1)
 goto Q;}
 B:q[0]++;
 Q:return ne+(ne<f);
}
static char*w(char*o,uint64_t v){char a[24];i n=24;do a[--n]=48+v%10;while(v/=10);memcpy(o,a+n,24-n);return o+24-n;}
static char*W(char*o,i v){if(v<0)*o++=45,v=-v;return w(o,v);}
#define L(a) (memcpy(o,a,sizeof(a)-1),o+=sizeof(a)-1)
#define F(Y,P,J,Z,m,g) __m256i m##0=_mm256_loadu_si256((const void*)P);\
 u m##1=_mm256_movemask_epi8(_mm256_cmpeq_epi8(m##0,c1))|1u<<31,m=_mm256_movemask_epi8(_mm256_cmpeq_epi8(m##0,c0)),m##4=m##1|(m##1>>1&(u)_mm256_movemask_epi8(_mm256_cmpeq_epi8(m##0,e5)));\
 m=(m|m##4)&(m##4^(m##4-1));const E*g=e+(m*KK>>KB);const b*m##2=P,*m##3=P+g->c;\
 Y->p[Z][J]=P;P=P+__builtin_ctz(m##1)+1;
#define V(p) _mm_loadu_si128((const void*)(p))
#define VV(p,q) _mm256_inserti128_si256(_mm256_castsi128_si256(V(p)),V(q),1)
#define H(J,N0,N1) HH(y0,p,P,J,N0,N1)HH((y0+1),t0,t1,J,N0,N1)
#define HH(Y,p,P,J,N0,N1) {F(Y,p,n+J,0,m,g)F(Y,P,n+J,1,M,G)\
 Y->q[2*n+N0]=g->m^m;Y->q[2*n+N1]=G->m^M;\
 __m256i a=_mm256_shuffle_epi8(_mm256_xor_si256(VV(m2,M2),c2),VV(g->s,G->s));\
 __m256i d=_mm256_shuffle_epi8(_mm256_xor_si256(VV(m3,M3),c2),VV(g->s+16,G->s+16));\
 Y->m[n+J]=_mm256_movemask_epi8(_mm256_cmpeq_epi8(_mm256_or_si256(_mm256_subs_epu8(a,c3),_mm256_subs_epu8(d,c6)),_mm256_setzero_si256()));\
 _mm256_store_si256(Y->x+n+J,_mm256_xor_si256(a,_mm256_and_si256(d,d0)));\
 a=_mm256_madd_epi16(_mm256_maddubs_epi16(a,c4),c5);d=_mm256_madd_epi16(_mm256_maddubs_epi16(d,c7),c8);\
 _mm256_store_si256(Y->w+n+J,_mm256_madd_epi16(_mm256_packus_epi32(a,d),c9));}
#define SS(a,b,c) _mm256_castps_si256(_mm256_shuffle_ps(_mm256_castsi256_ps(a),_mm256_castsi256_ps(b),c))
#define BL(a,b,c) _mm256_castps_si256(_mm256_blendv_ps(_mm256_castsi256_ps(a),_mm256_castsi256_ps(b),_mm256_castsi256_ps(c)))
#define UN(k,j) {u h=Y->c[k][j]-131072;if(h<129)q[h?2:0]--,Q++;}
#define SX(h,a) _mm_store_si128((void*)(h[0]+j),_mm256_castsi256_si128(a));_mm_store_si128((void*)(h[1]+j),_mm256_extracti128_si256(a,1));
size_t process(const char*I,size_t N,char*O,size_t C){
 (void)C;const b*p=(const b*)I,*f=p+N;i j,k;i Q=0;u X=0;Z0*const y0=zz;
 memset(q,0,32);memset(GS,0,32768);
 for(j=0;j<1024;j++){R*a=r+j;for(k=0;k<4;k++)a->s[k]=(S){0,2147483647,-2147483647-1,-2147483647-1,0,0,0,0};a->s[0].a=14400;a->s[0].b=1u<<30;a->s[1].a=0;a->s[1].b=158401;a->t_=-1;a->c_=0;a->s[2].h=NN;}
 for(j=0;j<16;j++){for(k=0;k<4;k++)r[1026+j].s[k]=(S){0,NN,2147483647,0,0,0,0,0};r[1026+j].s[2].h=NN;}
 while(f-p>12288){
  const b*o=memchr(p+HB,10,f-p-HB);if(!o||f-o<12288)break;
  const b*P=++o,*o1=memchr(o+HB,10,f-o-HB);if(!o1||f-o1<8192)break;
  const b*t0=++o1,*o2=memchr(o1+HB,10,f-o1-HB);if(!o2||f-o2<32*132+65)break;
  const b*t1=++o2;i n=0;
  do{H(0,0,2)H(1,1,3)H(2,4,6)H(3,5,7)n+=4;}while(((p<o)|(P<o1)|(t0<o2))&&n<132);
  const char*pf=(const char*)((uintptr_t)t1&~63)+6144;
  for(Z0*Y=y0;Y<y0+2;Y++)for(j=0;j<n;j+=4){
   _mm_prefetch(pf,_MM_HINT_T1);_mm_prefetch(pf+64,_MM_HINT_T1);_mm_prefetch(pf+128,_MM_HINT_T1);pf+=192;
   __m256i a=_mm256_unpacklo_epi32(Y->w[j],Y->w[j+1]),c=_mm256_unpacklo_epi32(Y->w[j+2],Y->w[j+3]),d=_mm256_unpackhi_epi32(Y->w[j],Y->w[j+1]),g=_mm256_unpackhi_epi32(Y->w[j+2],Y->w[j+3]);
   __m256i A=_mm256_unpacklo_epi64(a,c),B=_mm256_unpackhi_epi64(a,c),v=_mm256_unpacklo_epi64(d,g),M=_mm256_unpackhi_epi64(d,g);
   a=_mm256_xor_si256(_mm256_unpacklo_epi64(Y->x[j],Y->x[j+1]),_mm256_unpackhi_epi64(Y->x[j],Y->x[j+1]));
   c=_mm256_xor_si256(_mm256_unpacklo_epi64(Y->x[j+2],Y->x[j+3]),_mm256_unpackhi_epi64(Y->x[j+2],Y->x[j+3]));
   a=_mm256_xor_si256(SS(a,c,0x88),SS(a,c,0xdd));
   c=_mm256_load_si256((void*)(Y->q+2*j));d=_mm256_load_si256((void*)(Y->q+2*j+4));
   g=SS(c,d,0x88);c=SS(c,d,0xdd);
   a=_mm256_xor_si256(a,_mm256_srli_epi32(a,16));a=_mm256_xor_si256(a,_mm256_srli_epi32(a,8));
   a=_mm256_xor_si256(a,_mm256_xor_si256(c,d7));
   a=_mm256_or_si256(_mm256_and_si256(_mm256_srli_epi32(a,4),DD(15)),_mm256_and_si256(_mm256_slli_epi32(a,8),DD(3840)));
   a=_mm256_maddubs_epi16(_mm256_shuffle_epi8(d1,a),d8);
   c=_mm256_srli_epi32(M,15);
   a=_mm256_cmpeq_epi32(M,_mm256_or_si256(a,_mm256_permutevar8x32_epi32(d2,c)));
   d=_mm256_shuffle_epi8(_mm256_broadcastsi128_si256(_mm_load_si128((void*)(Y->m+j))),d6);
   __m256i e0=_mm256_cmpeq_epi32(g,_mm256_setzero_si256()),e1=_mm256_and_si256(e0,_mm256_and_si256(_mm256_cmpeq_epi32(d,DD(-1)),_mm256_cmpgt_epi32(DD(1024<<14),B)));
   a=_mm256_and_si256(a,e1);
   e1=_mm256_andnot_si256(_mm256_or_si256(e1,_mm256_or_si256(g,_mm256_andnot_si256(_mm256_slli_epi32(d,22),e0))),DD(-1));
   e0=_mm256_cmpgt_epi32(v,_mm256_permutevar8x32_epi32(d3,c));
   d=_mm256_and_si256(a,e0);
   a=_mm256_andnot_si256(e0,a);
   v=_mm256_min_epi32(v,_mm256_permutevar8x32_epi32(d4,c));
   A=_mm256_and_si256(a,_mm256_add_epi32(_mm256_mullo_epi32(A,d9),_mm256_and_si256(B,DD(16383))));
   B=_mm256_and_si256(_mm256_or_si256(_mm256_srli_epi32(B,14),_mm256_xor_si256(a,DD(-1))),DD(2047));
   B=BL(BL(B,DD(1024),e1),DD(1025),d);
   {u f0=_mm256_movemask_ps(_mm256_castsi256_ps(e1)),f1=_mm256_movemask_ps(_mm256_castsi256_ps(d));f0=__builtin_popcount(f0);f1=__builtin_popcount(f1);q[0]+=f0;q[2]+=f1;Q-=f0+f1;}
   B=_mm256_slli_epi32(B,7);
   c=_mm256_add_epi32(B,_mm256_permutevar8x32_epi32(d5,c));
   SX(Y->a,A)SX(Y->b,v)SX(Y->c,B)SX(Y->d,c)
  }
  const b*cc[4]={p,P,t0,t1},*oo[4]={o,o1,o2,(const b*)-1};
  for(i K=0;K<4;K++){
   Z0*Y=y0+(K>>1);k=K&1;P=cc[K];
   i l=n;while(l&&Y->p[k][l-1]>=oo[K]){l--;UN(k,l)}
   Z0*D=(Z0*)((u*)Y+136*k);char*r0=(char*)r;__asm__("":"+r"(D),"+r"(r0));
   for(j=0;j<l;){
    i T=D->a[0][j],v=D->b[0][j];R*z=(R*)(r0+D->c[0][j]);size_t gg=(u)(D->d[0][j]+z->g_);S*s=(S*)(r0+gg);
    i Z=z->t_-T,U;
    if(__builtin_expect(Z>1000000,0)||__builtin_expect((U=s->e)==-2147483647-1,0)){
     if(Z<=1000000){
      if((b*)s==(b*)z+80+z->g_){if(Z<0)z->t_=T,q[7]++,mu(z,v);else X+=!Z;j++;continue;}
     }
     const b*w=y(Y->p[k][j],f);j++;q[3]--;
     while(j<l&&Y->p[k][j]<w){UN(k,j)j++,q[3]--;}
     if(w>P)P=w;
     continue;}
    i J=v;v*=16;__asm__("test %3,%3\n\tcmovns %4,%0\n\tcmovns %5,%1\n\tcmovns %6,%2":"+&r"(v),"+&r"(T),"+&r"(J):"r"(Z),"r"(U),"m"(z->t_),"m"(s->l):"cc");s->l=J;
    if(__builtin_expect(!Z,0))X++;Z>>=31;z->t_=T;s->n-=Z;*(I6*)(r0+sizeof(R)*2048+(gg>>2))+=J&Z;
    if(__builtin_expect(J<s->m,0))s->m=J;
    if(__builtin_expect(J>s->x,0))s->x=J;
    v-=U;v=(v+(i)((u)v>>31<<3)-(i)((u)v>>31))>>3;U+=v;s->e=U;
    if(__builtin_expect((u)(U-s->a)<s->b,0))AL(s,z,U,Z)
    j++;
   }
   q[3]+=l;
   if(K<3&&cc[K]<oo[K]){for(K++;K<4;K++)for(j=0;j<n;j++){Y=y0+(K>>1);UN(K&1,j)}break;}
  }
  p=P;
 }
 while(p<f)p=y(p,f);
 q[5]+=X;
 char*o=O;for(j=0;j<16;j++)for(k=0;k<4;k++)q[6]+=r[1026+j].s[k].n;
 uint64_t K=(uint64_t)q[6]+q[7];
 for(j=0;j<1024;j++)for(k=0;k<4;k++){S*s=r[j].s+k;if(!s->n)continue;K+=(u)s->n;
  *o++='s';o=w(o,j);*o++=32;*o++="TPHV"[k];L(" n=");o=w(o,(u)s->n);L(" min=");o=W(o,s->m);L(" max=");o=W(o,s->x);L(" mean=");o=W(o,(i)(GS[j*4+k]/(int64_t)(u)s->n));L(" ema=");
  if(s->e==-2147483647-1)*o++=45;else o=W(o,s->e/16);L(" last=");o=W(o,s->l);
  if(k<2){L(" alarms=");o=w(o,(u)r[j].s[2+k].a);}*o++=10;}
 q[3]+=Q-(u)K;L("lines=");o=w(o,K+q[0]+q[1]+q[2]+q[3]);L(" ok=");o=w(o,K);L(" bad=");o=w(o,q[0]);L(" crc=");o=w(o,q[1]);L(" range=");o=w(o,q[2]);L(" stale=");o=w(o,q[3]-q[5]);L(" dup=");o=w(o,q[5]);L(" resets=");o=w(o,q[4]);L(" muted=");o=w(o,q[6]);*o++=10;
 return o-O;
}
