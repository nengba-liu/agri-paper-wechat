"""Render the accompanying study charts via Python and matplotlib. Set CJK_FONT if needed."""
from pathlib import Path
import csv,os
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Rectangle,Ellipse,FancyArrowPatch
D=Path(__file__).resolve().parent
out=D.parent/'images'
out.mkdir(exist_ok=True)
fonts={f.name for f in fm.fontManager.ttflist}
family=next((x for x in ['Microsoft YaHei','Noto Sans CJK SC','PingFang SC','SimHei','WenQuanYi Zen Hei'] if x in fonts),None)
face=os.getenv('CJK_FONT')
if not family and not face:raise ValueError('Set CJK_FONT to a CJK font path')
green='#10654F';ink='#153E38';muted='#486A60';rust='#A94D30';pale='#E5F1E9';sand='#F9E8DB';slate='#577993'
def init(title,sub,h):
 global fig,a
 fig=plt.figure(figsize=(10,h/100),dpi=154,facecolor='#F9FBF7')
 a=fig.add_axes([0,0,1,1],xlim=(0,1000),ylim=(h,0));a.axis('off')
 t(43,61,title,30,ink,True);t(43,128,sub,20,muted)
def t(x,y,s,z=22,c=ink,b=False,align='left'):
 f=fm.FontProperties(fname=face,family=family,size=z,weight='bold' if b else 'normal')
 a.text(x,y,str(s),color=c,fontproperties=f,ha=align,va='center',zorder=5)
def block(x,y,w,h,c):a.add_patch(Rectangle((x,y-h/2),w,h,color=c,lw=0))
def line(x,y,u,v,c=muted,l=1):a.plot([x,u],[y,v],color=c,lw=l,solid_capstyle='round')
def finish(name):
 fig.savefig(out/(name+'.png'));plt.close(fig)
def data(file):
 with (D/file).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def center(x,y,s,z=22,c=ink,b=False):t(x,y,s,z,c,b,'center')


rows=data('yield.csv')
for key,hdr,sub,mult,cap,name in [('产量_吨每公顷','每平方米多插 10 穴，稻谷多收多少？','四个品种的平均产量（公斤/亩）',1000/15,'产量统计字母','f02'),('抽穗后干物质_吨每公顷','抽穗后，稻株又积累了多少干物质？','从抽穗到成熟的地上部干物质增量（吨/公顷）',1,'干物质统计字母','f06')]:
 init(hdr,sub,850)
 for x,n,c in [(53,'20 穴/平方米','#A6CBBB'),(500,'30 穴/平方米',green)]:
  block(x,207,45,28,c);t(x+66,207,n,21,ink,True)
 for i,r in enumerate(rows):
  y=297+i*63+(53 if i>=4 else 0);val=float(r[key])*mult
  if i%2==0:
   t(47,y+32,r['年份'],20,muted);t(175,y+32,r['前茬管理'],22,ink,True)
  width=val*(.945 if name=='f02' else 77)
  block(263,y,width,43,green if i%2 else '#A6CBBB')
  valtext=f'{val:.0f}' if name=='f02' else f'{val:.2f}'
  t(278+width,y,valtext+' '+r[cap],20,ink,True)
 line(43,543,957,543,'#CCDCD1')
 finish(name)
init('加密后，四个品种的产量走向','2025 年综合管理组（SF），单位为吨/公顷',748)
for i,r in enumerate(data('varieties.csv')):
 y=234+i*113;lo,hi=map(float,[r['D1'],r['D2']]);x=lambda v:285+128*(v-6)
 t(44,y,r['品种'],22,ink,True);line(x(lo),y,x(hi),y,muted,2.6)
 for val,sgn,c in [(lo,-1,slate),(hi,1,green)]:
  a.scatter(x(val),y,s=140,color=c,zorder=4);center(x(val),y+sgn*34,f'{val:.2f}',19,c,True)
for i in range(6,12):center(x(i),654,str(i),17,muted)
for x0,col,s in [(78,slate,'20 穴/平方米'),(512,green,'30 穴/平方米')]:
 a.scatter(x0,704,s=130,color=col);t(x0+31,704,s,18,col,True)
finish('varieties')
init('水稻移栽前，土壤有什么差别？','水稻种植前取样，土层深度 10 至 20 厘米',824)
for j,s in enumerate(['2024 年','2025 年']):
 center(440+j*348,205,s,23,green,True)
 for i,k in enumerate(['FP','SF']):center(353+i*169+j*348,265,k,21,muted)
for i,r in enumerate(data('soil.csv')):
 y=338+84*i
 if i%2==0:block(34,y,930,80,'#E7F1EA')
 t(51,y,r['项目'],20,ink,True)
 for j,k in enumerate(['24FP','24SF','25FP','25SF']):center([353,522,701,870][j],y,r[k],19,green if j%2 else ink)
t(47,765,'全氮和有机质用克/千克，速效磷、速效钾用毫克/千克。',18,muted)
finish('f04')
