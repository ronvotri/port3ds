"""Bounded GameCube TPL decoder for private localization inspection (no assets included)."""
import struct
from PIL import Image


def rgb565(v):return ((v>>11)*255//31,((v>>5)&63)*255//63,(v&31)*255//31,255)
def rgb5a3(v):
    if v&0x8000:return (((v>>10)&31)*255//31,((v>>5)&31)*255//31,(v&31)*255//31,255)
    return (((v>>8)&15)*17,((v>>4)&15)*17,(v&15)*17,((v>>12)&7)*255//7)


def palette(data,d):
    if not d['palette']:return []
    p=d['palette'];count=struct.unpack_from('>H',data,p)[0];pf,pa=struct.unpack_from('>II',data,p+4)
    return [rgb5a3(v) if pf==2 else rgb565(v) if pf==1 else (v&255,v&255,v&255,v>>8)
            for v in struct.unpack_from('>'+str(count)+'H',data,d['base']+pa)]


def descriptors(data,base=0):
    magic,count,table=struct.unpack_from('>III',data,base)
    if magic!=0x20af30 or not 0<count<4096 or base+table+count*8>len(data):raise ValueError('Bad TPL descriptor table')
    result=[]
    for i in range(count):
        header,palette=struct.unpack_from('>II',data,base+table+i*8)
        h,w,fmt,at=struct.unpack_from('>HHII',data,base+header)
        if not 0<w<=4096 or not 0<h<=4096:raise ValueError('TPL dimensions')
        result.append(dict(index=i,width=w,height=h,format=fmt,at=base+at,header=base+header,palette=base+palette if palette else 0,base=base))
    return result


def decode(data,d):
    w,h,fmt,at=d['width'],d['height'],d['format'],d['at'];im=Image.new('RGBA',(w,h));px=im.load();pal=[]
    pal=palette(data,d)
    sizes={0:(8,8,32),1:(8,4,32),2:(8,4,32),3:(4,4,32),4:(4,4,32),5:(4,4,32),6:(4,4,64),8:(8,8,32),9:(8,4,32),14:(8,8,32)}
    if fmt not in sizes:raise ValueError(f'Unsupported GX format {fmt}')
    bw,bh,bs=sizes[fmt]
    for by in range(0,h,bh):
        for bx in range(0,w,bw):
            block=data[at:at+bs];at+=bs
            if len(block)!=bs:raise ValueError('Truncated tiled texture')
            if fmt==14:
                colors=[]
                for sub in range(4):
                    c0,c1,bits=struct.unpack_from('>HHI',block,sub*8);a=rgb565(c0);b=rgb565(c1)
                    if c0>c1:cl=[a,b,tuple((2*a[k]+b[k])//3 for k in range(3))+(255,),tuple((a[k]+2*b[k])//3 for k in range(3))+(255,)]
                    else:cl=[a,b,tuple((a[k]+b[k])//2 for k in range(3))+(255,),(0,0,0,0)]
                    for y in range(4):
                        for x in range(4):
                            xx=bx+(sub%2)*4+x;yy=by+(sub//2)*4+y
                            if xx<w and yy<h:px[xx,yy]=cl[(bits>>(30-2*(y*4+x)))&3]
                continue
            for y in range(bh):
                for x in range(bw):
                    n=y*bw+x
                    if fmt in (0,8):v=(block[n//2]>>(4 if n%2==0 else 0))&15;color=(v*17,)*4 if fmt==0 else pal[v]
                    elif fmt==1:v=block[n];color=(v,)*4
                    elif fmt==2:v=block[n];color=((v&15)*17,)*3+((v>>4)*17,)
                    elif fmt==3:a,v=block[n*2:n*2+2];color=(v,v,v,a)
                    elif fmt in (4,5):v=struct.unpack_from('>H',block,n*2)[0];color=rgb565(v) if fmt==4 else rgb5a3(v)
                    elif fmt==6:a,r=block[n*2:n*2+2];g,b=block[32+n*2:34+n*2];color=(r,g,b,a)
                    elif fmt==9:color=pal[block[n]]
                    if bx+x<w and by+y<h:px[bx+x,by+y]=color
    return im


def to565(c):return (c[0]*31//255)<<11 | (c[1]*63//255)<<5 | c[2]*31//255


def _cmpr(block):
    solid=[c for c in block if c[3]>=96]
    if not solid:return bytes.fromhex('00000000ffffffff')
    bright=max(solid,key=lambda c:sum(c[:3]));dark=min(solid,key=lambda c:sum(c[:3]))
    lo,hi=sorted((to565(dark),to565(bright)))
    transparent=len(solid)!=16
    c0,c1=(lo,hi) if transparent else (hi,lo)
    if not transparent and c0==c1:c0=min(65535,c0+1);c1=max(0,c1-1)
    a,b=rgb565(c0),rgb565(c1)
    if c0>c1:colors=[a,b,tuple((2*a[k]+b[k])//3 for k in range(3))+(255,),tuple((a[k]+2*b[k])//3 for k in range(3))+(255,)]
    else:colors=[a,b,tuple((a[k]+b[k])//2 for k in range(3))+(255,)]
    bits=0
    for c in block:
        index=3 if transparent and c[3]<96 else min(range(len(colors)),key=lambda i:sum((c[k]-colors[i][k])**2 for k in range(3)))
        bits=(bits<<2)|index
    return struct.pack('>HHI',c0,c1,bits)


def patch_texture(output,original,d,image,rectangles):
    """Change texels in selected rectangles only; headers, palette, dimensions and offsets stay intact."""
    w,h,fmt,at=d['width'],d['height'],d['format'],d['at'];px=image.convert('RGBA').load();pal=palette(original,d);cache={}
    def hit(x,y):return any(rx<=x<rx+rw and ry<=y<ry+rh for rx,ry,rw,rh in rectangles)
    sizes={0:(8,8,32),1:(8,4,32),2:(8,4,32),3:(4,4,32),4:(4,4,32),5:(4,4,32),6:(4,4,64),8:(8,8,32),9:(8,4,32),14:(8,8,32)}
    bw,bh,bs=sizes[fmt]
    for by in range(0,h,bh):
        for bx in range(0,w,bw):
            if fmt==14:
                for sub in range(4):
                    xx,yy=bx+sub%2*4,by+sub//2*4
                    if not any(hit(xx+x,yy+y) for y in range(4) for x in range(4)):continue
                    block=[px[min(w-1,xx+x),min(h-1,yy+y)] for y in range(4) for x in range(4)]
                    output[at+sub*8:at+sub*8+8]=_cmpr(block)
                at+=bs;continue
            for y in range(bh):
                for x in range(bw):
                    if bx+x>=w or by+y>=h or not hit(bx+x,by+y):continue
                    n=y*bw+x;c=px[bx+x,by+y];v=sum(c[:3])//3
                    if fmt in (8,9):
                        if c not in cache:
                            # Compare premultiplied colors: transparent white must remain transparent,
                            # rather than being mistaken for opaque black in an indexed UI palette.
                            cache[c]=min(range(len(pal)),key=lambda k:sum((c[j]*c[3]//255-pal[k][j]*pal[k][3]//255)**2 for j in range(3))+3*(c[3]-pal[k][3])**2)
                        value=cache[c]
                    if fmt in (0,8):
                        value=c[3]//17 if fmt==0 else value;p=at+n//2;shift=4 if n%2==0 else 0
                        output[p]=(output[p]&~(15<<shift))|(value<<shift)
                    elif fmt==1:output[at+n]=c[3]
                    elif fmt==2:output[at+n]=(c[3]//17)<<4 | v//17
                    elif fmt==3:output[at+n*2:at+n*2+2]=bytes((c[3],v))
                    elif fmt==4:struct.pack_into('>H',output,at+n*2,to565(c))
                    elif fmt==5:
                        value=(0x8000|(c[0]*31//255)<<10|(c[1]*31//255)<<5|c[2]*31//255) if c[3]>=240 else ((c[3]*7//255)<<12|(c[0]//17)<<8|(c[1]//17)<<4|c[2]//17)
                        struct.pack_into('>H',output,at+n*2,value)
                    elif fmt==6:output[at+n*2:at+n*2+2]=bytes((c[3],c[0]));output[at+32+n*2:at+34+n*2]=bytes(c[1:3])
                    elif fmt==9:output[at+n]=value
            at+=bs
