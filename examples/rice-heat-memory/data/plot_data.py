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


init('两代水稻，三种温度组合','从开花到收获，分别保持 25 ℃ 或 30 ℃',682)
for x,s in zip([95,307,600,857],['组别','亲代灌浆','下一代灌浆','垩白粒比例']):center(x,217,s,21,muted,True)
for j,(g,f,n,r) in enumerate([('CC',25,25,'最低  c'),('CH',25,30,'最高  a'),('HH',30,30,'居中  b')]):
 y=305+105*j
 center(95,y,g,23,ink,True)
 for x,temp in [(307,f),(600,n)]:
  block(x-98,y,196,72,pale if temp==25 else sand)
  center(x,y,str(temp)+' ℃',25,green if temp==25 else rust,True)
 a.add_patch(FancyArrowPatch((414,y),(493,y),arrowstyle='-|>',mutation_scale=22,color=muted,lw=1.8))
 center(857,y,r,23,green if g=='HH' else ink,True)
line(43,581,957,581,'#CDDED6')
t(43,626,'下一代同在 30 ℃ 下灌浆，HH 的垩白粒比例低于 CH。',20,green,True)
finish('overview')
init('从开花到收获，研究人员看了什么？','下一代水稻的取样时间，以开花当天为第 0 天',775)
line(225,200,225,676,'#79A895',3)
for i,(day,organ,measure) in enumerate([(0,'旗叶','比较两种种子来源的叶片形态'),(15,'籽粒','测定淀粉代谢相关基因表达'),(20,'旗叶','测定过氧化氢含量'),(26,'旗叶','测定光合、气孔导度和蒸腾'),(49,'收获','按盆统计垩白粒比例')]):
 y=215+108*i;col=green if organ=='旗叶' else rust
 t(46,y,'第 '+str(day)+' 天',22,ink,True);a.scatter(225,y,s=190,color=col,zorder=4);t(273,y,organ,22,col,True);t(410,y,measure,21)
t(45,730,'同一批旗叶每隔 5 天测一次叶色，时间点按顺序排列。',19,muted)
finish('design')
init('同样在 30 ℃ 下灌浆，哪些指标有差异？','以亲代在 25 ℃ 下灌浆的 CH 组为参照',761)
for j,(name,v) in enumerate([('旗叶过氧化氢含量','较低'),('旗叶光合速率','较高'),('气孔导度','较高'),('蒸腾速率','较高'),('收获时垩白粒比例','较低')]):
 y=278+88*j;c=green if v=='较高' else slate
 if j%2==0:block(41,y,923,83,'#EFF4EF')
 t(58,y,name,23);center(495,y,['花后20天','花后26天','花后26天','花后26天','成熟收获'][j],20,muted)
 up=v=='较高';a.add_patch(FancyArrowPatch((705,y+(22 if up else -22)),(705,y+(-22 if up else 22)),arrowstyle='-|>',mutation_scale=23,color=c,lw=3))
 t(758,y,v,24,c,True)
for x,s in zip([60,437,668],['观测指标','取样时间','HH 相对 CH']):t(x,200,s,20,muted,True)
t(44,715,'箭头表示差异方向。各项组间比较均达到显著水平。',19,muted)
finish('findings')
init('籽粒中三种基因的相对表达量','下一代花后第 15 天，每个基因的 CH 组均设为 1',603)
for j,r in enumerate(data('expression_ratios.csv')):
 y=240+106*j;v=float(r['HH_div_CH']);c=green if v>1 else rust
 t(40,y,r['gene'],21,ink,True);block(265,y,205*v,50,c)
 t(288+205*v,y,f'{v:g}',23,c,True)
a.plot([470,470],[180,504],ls='--',c=ink,lw=1.5)
for i in range(4):center(265+i*205,543,i,20,muted)
finish('expression')
init('从种子到下一代籽粒','两次取样，各自与同一时期的对照比较',770)
for x,u,v in [(190,'基因',''),(497,'亲代所结种子','启动子甲基化'),(802,'下一代籽粒','基因表达量')]:
 center(x,206,u,21,ink,True);center(x,250,v,20,muted)
for j,s in enumerate(['OsAGPS2b','OsGBSSI','OsSuSy2','OsAmy1A','OsAmy3D']):
 y=325+78*j;t(50,y,s,22,ink,True)
 for x,up in [(497,j>=3),(802,j<3)]:
  block(x-147,y,294,71,pale if up else sand)
  center(x,y,'较高' if up else '较低',21,green if up else rust,True)
t(45,719,'甲基化比较 30 ℃ 与 25 ℃ 来源，表达量比较 HH 与 CH。',19,muted)
finish('mechanism')
