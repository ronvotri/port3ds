// Votri Valley's optional text overlay. No game text is compiled into the executable.
// MDT x0 is an unused stamp (mes.cpp MesTblBlock); tag the French block after verifying
// the original resource hash. All counts, offsets, control words and archive sizes stay intact.
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <atomic>
#ifdef VN_HOST_TEST
#include <mutex>
static std::mutex gVnLock;
struct VnGuard { VnGuard() { gVnLock.lock(); } ~VnGuard() { gVnLock.unlock(); } };
#else
#include <3ds.h>
static LightLock gVnLock;
__attribute__((constructor(103))) static void vnLockInit() { LightLock_Init(&gVnLock); }
struct VnGuard { VnGuard() { LightLock_Lock(&gVnLock); } ~VnGuard() { LightLock_Unlock(&gVnLock); } };
#endif

#ifndef VN_TEXT_PATH
#define VN_TEXT_PATH "sdmc:/3ds/pueblo/vn_text.bin"
#endif
#ifndef VN_FONT_PATH
#define VN_FONT_PATH "sdmc:/3ds/pueblo/data/disc0/files/font/common_p.fnt"
#endif
extern "C" void re4_log(const char*, ...);

namespace {
const uint32_t kStamp = 0x56570000u;
const uint64_t kBasis = UINT64_C(14695981039346656037), kPrime = UINT64_C(1099511628211);
unsigned char* gPack;
uint32_t gTables, gTableAt, gRecordAt, gWordsAt;
bool gAttempted;
std::atomic<bool> gReady(false);

uint32_t le32(const unsigned char* p) { return uint32_t(p[0]) | uint32_t(p[1])<<8 | uint32_t(p[2])<<16 | uint32_t(p[3])<<24; }
uint64_t le64(const unsigned char* p) { return uint64_t(le32(p)) | uint64_t(le32(p+4))<<32; }
uint32_t be32(const unsigned char* p) { return uint32_t(p[0])<<24 | uint32_t(p[1])<<16 | uint32_t(p[2])<<8 | p[3]; }
void putBe32(unsigned char* p, uint32_t v) { p[0]=v>>24; p[1]=v>>16; p[2]=v>>8; p[3]=v; }
uint64_t hashBytes(const unsigned char* p, size_t n, uint64_t h=kBasis) {
    while(n--) h=(h ^ *p++)*kPrime;
    return h;
}
bool range(uint32_t at, uint32_t count, uint32_t width, uint32_t size) {
    return at<=size && count<=(size-at)/width;
}

bool ensurePack() {
    if(gReady.load(std::memory_order_acquire)) return true;
    VnGuard guard;
    if(gReady.load(std::memory_order_acquire)) return true;
    if(gAttempted) return false;
    gAttempted=true;
    FILE* f=fopen(VN_TEXT_PATH,"rb");
    if(!f) { re4_log("VN: no vn_text.bin; original messages remain"); return false; }
    fseek(f,0,SEEK_END); long size=ftell(f); rewind(f);
    if(size<64 || size>4*1024*1024) { fclose(f); re4_log("VN: invalid text pack size"); return false; }
    unsigned char* p=(unsigned char*)malloc((size_t)size);
    if(!p) { fclose(f); return false; }
    bool ok=fread(p,1,(size_t)size,f)==(size_t)size; fclose(f);
    if(!ok) { free(p); re4_log("VN: short text-pack read"); return false; }
    uint32_t tables=le32(p+12), records=le32(p+16), ta=le32(p+32), ra=le32(p+36), wa=le32(p+40), words=le32(p+44);
    ok=ok && !memcmp(p,"PVNTXT01",8) && le32(p+8)==1 && le32(p+20)==(uint32_t)size;
    ok=ok && tables<=65535 && records<=20000 && ta==64 && !(wa&3) &&
        range(ta,tables,24,(uint32_t)size) && range(ra,records,12,(uint32_t)size) && range(wa,words,2,(uint32_t)size) &&
        ra==ta+tables*24 && wa==ra+records*12 && wa+words*2==(uint32_t)size &&
        le64(p+48)==hashBytes(p+64,(size_t)size-64) && le32(p+56)<=361;
    uint64_t previous=0;
    for(uint32_t i=0;ok && i<tables;i++) {
        const unsigned char* t=p+ta+i*24;
        uint64_t key=le64(t); uint32_t first=le32(t+8), count=le32(t+12), limit=le32(t+16);
        ok=(!i || key>previous) && first<=records && count<=records-first && limit<=8192;
        previous=key; uint32_t last=0;
        for(uint32_t j=0;ok && j<count;j++) {
            const unsigned char* r=p+ra+(first+j)*12;
            uint32_t no=le32(r), at=le32(r+4), len=le32(r+8);
            ok=no<limit && (!j || no>last) && len>0 && len<=4096 && at<=words && len<=words-at;
            last=no;
        }
    }
    uint64_t fontHash=kBasis;
    FILE* font=ok?fopen(VN_FONT_PATH,"rb"):0;
    if(font) {
        unsigned char buf[4096]; size_t n;
        while((n=fread(buf,1,sizeof(buf),font))!=0) fontHash=hashBytes(buf,n,fontHash);
        ok=!ferror(font) && fontHash==le64(p+24); fclose(font);
    } else ok=false;
    if(!ok) { free(p); re4_log("VN: text pack/font verification failed; original messages remain"); return false; }
    gPack=p;gTables=tables;gTableAt=ta;gRecordAt=ra;gWordsAt=wa;
    gReady.store(true,std::memory_order_release);
    re4_log("VN: verified %u message tables, %u translated messages",tables,records);
    return true;
}

uint64_t sourceHash(const char* name,const unsigned char* data,uint32_t size) {
    char normalized[192]; unsigned n=0;
    if(!name) name="";
    while(*name && *name!=' ' && n+1<sizeof(normalized)) {
        char c=*name++; if(c=='\\')c='/'; if(c>='A' && c<='Z')c+=32;
        normalized[n++]=c;
    }
    normalized[n]=0;
    const char* context=normalized;
    const char* files=strstr(context,"/files/");
    if(files)context=files+7;
    else if(!strncmp(context,"files/",6))context+=6;
    while(*context=='/')context++;
    uint64_t h=hashBytes((const unsigned char*)context,strlen(context));
    const unsigned char zero=0;h=hashBytes(&zero,1,h);
    while(size && (data[size-1]==0 || data[size-1]==0xcd))size--;
    return hashBytes(data,size,h);
}
}

extern "C" unsigned int re4_vn_text_ready(void) {
    return gReady.load(std::memory_order_acquire) ? 1u : 0u;
}

extern "C" void re4_vn_mdt_register(void* destination,const unsigned char* source,unsigned int size,const char* name) {
    if(!ensurePack() || size<12)return;
    uint64_t key=sourceHash(name,source,size);
    uint32_t lo=0,hi=gTables;
    while(lo<hi) { uint32_t m=(lo+hi)/2; if(le64(gPack+gTableAt+m*24)<key)lo=m+1;else hi=m; }
    bool found=lo<gTables && le64(gPack+gTableAt+lo*24)==key;
    uint32_t block=0;
    if(be32(source)==6 && be32(source+4)==28) block=be32(source+12); // original European French slot
    if(block>size || size-block<12)return;
    uint32_t count=be32(source+block+4);
    if(count>8192 || count>(size-block-8)/4)return;
    if(found && count!=le32(gPack+gTableAt+lo*24+16))return;
    unsigned char* stamp=(unsigned char*)destination+block;
    if(found)putBe32(stamp,kStamp|lo);
    else if((be32(source+block)&0xffff0000u)==kStamp)putBe32(stamp,0);
}

extern "C" unsigned short* re4_vn_mdt_lookup(unsigned int stamp,int no,unsigned int language) {
    if(language!=2 || no<0 || (stamp&0xffff0000u)!=kStamp || !gReady.load(std::memory_order_acquire))return 0;
    uint32_t table=stamp&65535;
    if(table>=gTables)return 0;
    const unsigned char* t=gPack+gTableAt+table*24;
    uint32_t first=le32(t+8),lo=0,hi=le32(t+12);
    while(lo<hi) {uint32_t m=(lo+hi)/2; if(le32(gPack+gRecordAt+(first+m)*12)<(uint32_t)no)lo=m+1;else hi=m;}
    if(lo>=le32(t+12))return 0;
    const unsigned char* r=gPack+gRecordAt+(first+lo)*12;
    if(le32(r)!=(uint32_t)no)return 0;
    return (unsigned short*)(gPack+gWordsAt+le32(r+4)*2);
}
