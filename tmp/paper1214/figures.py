from pathlib import Path
import json,csv
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
r=Path("tmp/paper1214")
c=json.loads((r/'content.json').read_text(encoding='utf-8'))
d=Path(c["dir"])/'补充材料'
data=list(csv.DictReader((d/'calls.csv').open(encoding='utf-8-sig')))
rows={int(x['row'][1:]):x for x in data}
def sec(a):
 b=a.split("Z")[0].split('+')[0]
 return int(datetime.fromisoformat(b.split('.')[0]).timestamp())*1000000000+int((b.split('.')[1]if '.'in b else '0').ljust(9,'0'))
F={}
s=4
def begin(h):
 global im,g
 im=Image.new("RGB",(720*s,h*s),"white")
 g=ImageDraw.Draw(im)
def tx(x,y,t,w=15,color='#152C3D',bold=False,anchor='lm'):
 k=(w,bold)
 if k not in F:F[k]=ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc'if bold else 'msyh.ttc'),int(s*w))
 g.text((s*x,s*y),str(t),fill=color,font=F[k],anchor=anchor)
def ln(x,y,a,b,col='#C9D4D9',width=1.0):
 g.line((s*x,s*y,s*a,s*b),fill=col,width=round(width*s))
def box(x,y,w,h,col):
 g.rectangle((int(x*s),int(y*s),int((x+w)*s),int((y+h)*s)),fill=col)
def end(n):
 im.save(r/(n+'.png'),dpi=(440,440))
ink='#102A3C'; b='#24587F'; z='#A24720'; grey='#415868'; pale='#EAF1F5'
begin(288)
box(191,11,24,6,b);tx(224,14,'v1 写入',14,b,True)
box(332,11,24,6,z);tx(365,14,'v2 写入',14,z,True)
tx(700,14,'区间交集',14,ink,True,'rm')
def xx(v):return 116+(v+200)*1.84
for v in [-200,-150,-100,-50,0,50]:
 ln(xx(v),33,xx(v),251,grey if v==0 else '#D3DDE1',1.2 if v==0 else .7)
 tx(xx(v),268,v,13,grey,False,'mm')
tx(655,268,'偏移 / ms',13,grey)
for j,(a,h) in enumerate([(1,3),(30,33),(42,43),(56,58),(81,84),(90,92),(97,99)]):
 y=48+j*31
 tx(2,y,'(%03d, %03d)'%(a,h),14,ink)
 ints=[]
 for iy,row,color in [(y-5,rows[a],b),(y+5,rows[h],z)]:
    l,u=[(sec(row[k])-sec(row['server_time']))/1e6 for k in ['start','end']]
    ints.append((l,u))
    box(xx(l),iy-3,xx(u)-xx(l),6,color)
 diff=min(v[1]for v in ints)-max(v[0]for v in ints)
 tx(693,y,('有' if diff>0 else '无'),14,grey if diff>0 else z,diff<0,'rm')
end("offsets")
begin(235)
def px(ms):return 134+ms*.55
for x in [0,200,400,600,800,1000]:
 ln(px(x),31,px(x),184,'#D4DFE3',.85)
 tx(px(x),202,x,13,grey,False,'mm')
tx(690,222,'时间 / ms',13,grey,False,'rm')
for j,k,text in [(0,44,'B 发布 v1'),(1,43,'A 写入 v2'),(2,46,'B 发布 v2')]:
 y=60+j*48
 tx(3,y-7,text,15,ink,True);tx(3,y+11,'W%03d'%k,12,grey)
 q=rows[k]
 a,e=[(sec(q[i])-sec('2026-11-18T12:54:44Z'))/1e6 for i in ('start','end')]
 box(px(a),y-8,px(e)-px(a),16,z if k==43 else b)
 if k==46:tx(px(a)-10,y,'638.926 - 928.414',13,b,True,'rm')
 else:tx(px(a)-9,y,f'{a:.3f} - {e:.3f}',13,b if k==44 else z,True,'rm')
ln(px(578.455),26,px(578.455),183,z,1.4)
tx(px(578.455),14,'v2 创建时间 578.455',14,z,True,'mm')
tx(133,14,'两次 Git 记录均为 0',14,b,True)
end('inside')
begin(194)
box(0,1,718,39,ink);tx(359,20,'固定 Git 引用    版本 v2     写入标识 9d16e25a…',16,'white',True,'mm')
for j,(a1,a2,a3,a4,col)in enumerate([('快照 130','仅有 v1','缺少所需版本','依赖未满足',grey),('快照 131','v2 可读','9d16e25a…','对应原写入',b),('快照 130 后重新写入','v2 可读','9618e8b1…','内容相同，来源不同',z)]):
 x=116+j*243
 ln(x,40,x,58,grey,1.2)
 box(x-112,58,224,130,pale if j<2 else '#FBF1EA')
 tx(x,78,a1,15,ink,True,'mm')
 tx(x,107,a2,15,ink,False,'mm')
 tx(x,134,a3,16,col,True,'mm')
 tx(x,165,a4,15,col,True,'mm')
end("restore")