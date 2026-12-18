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
start(780)
t(46,60,'再生稻全年产量的相对差异',29,dark,True)
t(46,123,'同组对照为基准，向左为减产，向右为增产',20,muted)
for i,(name,key) in enumerate([('一季稻','single'),('双季稻','double')]):
 y=202+i*270
 t(46,y,'和'+name+'比',24,dark,True)
 vals=[values['annual_'+key],100*(values['survey_'+key+'_r']/values['survey_'+key]-1)]
 a.plot([417,417],[y+39,y+200],color=dark,lw=1.15)
 for j,v in enumerate(vals):
  yy=y+80+82*j
  color=green if j==0 else '#587F99'
  t(46,yy,['田间试验','农户调查'][j],22,dark)
  bar(min(417,417+v*7.35),yy,abs(v)*7.35,44,color)
  t(956,yy,('+' if v>0 else '−')+str(round(abs(v)))+'%',25,color,True,'right')
bar(46,436,904,2,'#DCE7DF')
t(46,731,'两组均按全年稻谷产量比较，差幅取整。',20,muted)
save('yield')
start(550)
t(46,63,'再生稻组比双季稻组少用多少？',29,dark,True)
t(46,126,'农户调查 · 全年每亩平均用量的差幅',21,muted)
for i,(name,key) in enumerate([('用工','labor'),('肥料折纯量','fertilizer'),('灌溉用水','water')]):
 y=222+i*108;v=values[key]; t(46,y,name,22,dark,True);bar(259,y,v*13,49,green if not i else '#4C9C83');t(278+v*13,y,f'{v:g}%',26,green,True)
for x in range(0,41,10):t(259+x*13,510,f'{x}%',19,muted,False,'center')
save('inputs')
start(592)
t(46,63,'从移栽到收获',29,dark,True)
t(46,125,'论文方法部分列举的三种农时安排',21,muted)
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
t(35,558,'左侧为再生季亩产，横条为全年每亩净收益差额。',19,muted)
save('balance')
