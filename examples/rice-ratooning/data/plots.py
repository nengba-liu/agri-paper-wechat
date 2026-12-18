"""从随包 CSV 生成四张中文图。可通过 CJK_FONT 指定中文字体文件。"""
import os,csv
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, fontManager
from matplotlib.patches import Rectangle
D=Path(__file__).resolve().parent
OUT=D.parent/'images';OUT.mkdir(exist_ok=True)
font_file=os.environ.get('CJK_FONT')
available={font.name for font in fontManager.ttflist}
family=next((n for n in ('Microsoft YaHei','PingFang SC','Noto Sans CJK SC','Source Han Sans SC','SimHei','WenQuanYi Zen Hei') if n in available),None)
if not font_file and not family:
 raise RuntimeError('请安装中文字体，或将 CJK_FONT 设置为中文字体文件路径。')
values={r['key']:float(r['value']) for r in csv.DictReader((D/'plot-data.csv').open(encoding='utf-8-sig'))}
dark='#153F37';green='#10785E';mint='#AFD6C6';gold='#C67C24';muted='#48665E';pale='#E7F0EA'
def start(height):
 global f,a
 f=plt.figure(figsize=(10,height/100),dpi=150,facecolor='#F8FBF8')
 a=f.add_axes([0,0,1,1]);a.set(xlim=(0,1000),ylim=(height,0));a.axis('off')
def t(x,y,v,s=24,c=dark,b=False,h='left'):
 prop=FontProperties(fname=font_file,family=family,weight='bold' if b else 'normal',size=s*1.13)
 a.text(x,y,v,ha=h,va='center',color=c,fontproperties=prop)
def bar(x,y,w,h,c): a.add_patch(Rectangle((x,y-h/2),w,h,fc=c,lw=0))
def save(k): f.savefig(OUT/(k+'.png'),dpi=150);plt.close(f)
start(688)
t(46,63,'再生稻与当地常规种法的产量比较',29,dark,True)
t(46,126,'以各组对照的全年产量为 100',21,muted)
for i,(name,key) in enumerate([('一季稻','annual_single'),('双季稻','annual_double')]):
 y=227+i*260; change=values[key]
 for j,(lab,val,col) in enumerate([(name,100,'#B2CCC3'),('再生稻',100+change,green)]):
  yy=y+j*85;t(45,yy,lab,24,dark,j==1);bar(188,yy,4.35*val,48,col);t(207+4.35*val,yy,f'{val:g}',25,dark,True)
 a.plot([623,623],[y-43,y+126],color=muted,ls=(0,(3,3)),lw=1.25)
 t(188,y+151,'全年平均'+('多收 ' if change>0 else '少收约 ')+f'{abs(change):g}%',22,green if change>0 else '#985C17',True)
bar(499-450,435,902,2,'#DCE7DE');save('yield')
start(550)
t(46,63,'与双季稻相比，再生稻的投入降幅',29,dark,True)
t(46,126,'按每亩全年的实际用量计算',21,muted)
for i,(name,key) in enumerate([('用工','labor'),('肥料','fertilizer'),('用水','water')]):
 y=222+i*108;v=values[key]; t(46,y,name,25,dark,True);bar(183,y,v*15,49,green if not i else '#4C9C83');t(208+v*15,y,f'{v:g}%',26,green,True)
for x in range(0,41,10):t(183+x*15,510,f'{x}%',19,muted,False,'center')
save('inputs')
start(592)
t(46,63,'从移栽到收获',29,dark,True)
t(46,125,'南方试验田的三种稻作安排',21,muted)
x=lambda m:186+(m-4)*96
for m in range(4,12):
 t(x(m+.5),204,str(m)+'月',22,muted,False,'center')
 a.plot([x(m),x(m)],[239,532],lw=1,zorder=0,c='#D8E7DF')
for i,(lab,phases) in enumerate([('一季稻',[('一季稻','s',green)]),('再生稻',[('头季','m',green),('再生季','r','#9C6219')]),('双季稻',[('早稻','e',green),('晚稻','l','#9C6219')])]):
 y=285+i*101;t(40,y,lab,23,dark,True)
 for label,k,col in phases:
  left=x(values[k+'0']);right=x(values[k+'1']);bar(left,y,right-left-3,68,col);t((left+right)/2,y,label,21,'white',True,'center')
t(46,561,'各地农时有差异，月份仅作示意。',21,muted)
save('calendar')
start(624)
t(46,65,'一季稻改种再生稻的收支测算',29,dark,True)
t(46,130,'假设稻谷每斤 1.50 元，每亩需补回 360 元',21,muted)
x=lambda v: 548+v*1.35
for i,yld in enumerate((160,240,320)):
 y=235+107*i;net=values['price']*yld-values['cost']-values['lost']
 t(46,y,str(yld)+' 斤',24,dark,True)
 if net:bar(min(x(0),x(net)),y,abs(net)*1.35,45,green if net>0 else gold)
 else:a.scatter([548],[y],s=135,color=dark,zorder=3)
 t(x(net)+(21 if net>=0 else -21),y,('多' if net>0 else '少')+f'{abs(net):g} 元' if net else '持平',22,green if net>0 else '#935713' if net<0 else dark,True,'left' if net>=0 else 'right')
a.plot([548,548],[187,498],c=dark,lw=1.3)
t(35,558,'左侧为亩产，横条为全年每亩净收益差额。',19,muted)
save('balance')
