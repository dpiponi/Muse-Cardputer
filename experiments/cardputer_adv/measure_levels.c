#include "instruments.h"
#include <stdio.h>
#include <math.h>
int main(void){
 for(int g=0;g<instrument_pool_count;g++) for(int v=0;v<2;v++) for(int j=0;j<3;j++){
 const Instrument *p=(v?instrument_pools[g].basses:instrument_pools[g].leads)+j;
 float ctl[INSTRUMENT_CONTROLS],buf[512];double sum=0;float peak=0;
 for(int k=0;k<p->count;k++)ctl[k]=p->controls[k].initial;
 p->init();
 for(int t=0;t<8;t++)for(int b=0;b<48;b++){
 p->render(((v?-19:5)+(t*5)%12)/120.f,b<38,ctl,buf,256);
 for(int i=0;i<512;i+=2){double x=buf[i];sum+=x*x;if(fabs(x)>peak)peak=fabs(x);}
 }
 printf("%d %d %d %.6f %.5f %s\n",g,v,j,sqrt(sum/98304),peak,p->name);
 }
}
