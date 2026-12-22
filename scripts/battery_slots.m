#import <AppKit/AppKit.h>
#import <IOKit/IOKitLib.h>
#include <unistd.h>
typedef struct {
 uint32_t key;
 uint8_t ver[6];
 uint32_t lim[4];
 struct {uint32_t n, type; uint8_t flags;} info;
 uint8_t result, status, cmd;
 uint32_t data; uint8_t bytes[32];
} S;
io_connect_t con;
double readkey(char *key,double scale) {
 S a={0},b={0}; size_t sz=sizeof(b);
 for(int i=0;i<4;i++) a.key=(a.key<<8)+key[i];
 a.cmd=9;
 if(IOConnectCallStructMethod(con,2,&a,sizeof(a),&b,&sz)||b.result||b.info.n<1||b.info.n>2)return -1;
 a.info.n=b.info.n;a.cmd=5;
 if(IOConnectCallStructMethod(con,2,&a,sizeof(a),&b,&sz)||b.result)return -1;
 return (a.info.n==1?b.bytes[0]:b.bytes[0]*256+b.bytes[1])/scale;
}

int main(void){
 io_service_t s=IOServiceGetMatchingService(kIOMainPortDefault, IOServiceMatching("AppleSMC"));
 if(!s||IOServiceOpen(s,mach_task_self(),0,&con))return 1;
 for(char slot='0';slot<='1';slot++){
  char *fields[]={"BI","FC","RM","AV","St"};
  int v[5];char k[5];
  for(int i=0;i<5;i++){snprintf(k,sizeof(k),"B%c%s",slot,fields[i]);v[i]=(int)readkey(k,1);}
  printf("B%c present=%d full_mAh=%d remaining_mAh=%d voltage_mV=%d status=%d ",slot,v[0],v[1],v[2],v[3],v[4]);
  if(v[0]<0) puts("no key");
  else if(!v[0]) puts("not present");
  else if(v[1]<=0||v[1]>=65535||v[2]<0||v[2]>v[1]||v[3]<=0||v[3]>=65535) puts("unusable sample");
  else printf("%.1f%%\n",100.0*v[2]/v[1]);
 }
 IOServiceClose(con);IOObjectRelease(s);return 0;
}
