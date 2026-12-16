from PIL import Image,ImageDraw,ImageFont
import numpy as np, subprocess, wave, math
from pathlib import Path
p=Path(__file__).parent
W,H=720,1280
sans='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
mono='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
serif='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
navy='#111A2B'; white='#FCF1DF'; muted='#B3C4C8'; lime='#A9F2C2'; amber='#FFBC8F'
scenes=[
(5,'ЛОВУШКА В ОТЧЁТЕ',['Две суммы.','Одна не меняется.'],['На вид одинаково: 1200 и 1200.'],['1200','1200'],'mystery'),
(8,'01   /   ИСХОДНЫЕ ДАННЫЕ',['3 штуки × 400'],['D2 считает по формуле.','D3 хранит введённое число.'],['=B2*C2','1200'],'setup'),
(8,'02   /   ПРОВЕРКА',['Что внутри D2?'],['В E2 проверяем ячейку D2.','TRUE: внутри есть формула.'],['=ISFORMULA(D2)','TRUE'],'code'),
(8,'03   /   СТРОКА НИЖЕ',['Копируем в E3'],['Проверка сдвигается на D3.','FALSE: здесь обычное число.'],['=ISFORMULA(D3)','FALSE'],'code'),
(9,'04   /   ПРОВЕРКА ДАННЫМИ',['Меняем 3 на 4'],['D2 пересчиталась. D3 нет.','Так и нашли ручную подмену.'],['1600','1200'],'result'),
(8,'05   /   ВОССТАНОВЛЕНИЕ',['Возвращаем формулу'],['Если число не было правкой,','в D3 возвращаем расчёт.'],['=B3*C3','1600'],'code'),
(8,'06   /   ВАЖНЫЙ НЮАНС',['Формула ≠ верный','расчёт'],['Даже =1200 вернёт TRUE.','Пустая ячейка вернёт FALSE.'],['=1200','TRUE'],'code'),
(9,'07   /   СОХРАНИТЕ',['Проверьте перед','правкой'],['Формула и пример в подписи.','Перешлите тому, кто обновляет отчёт.'],['=ISFORMULA(D2)','✓'],'code')]
total=sum(s[0] for s in scenes)
yy,xx=np.mgrid[0:H,0:W]; rng=np.random.default_rng(42)
glow=np.exp(-(((xx-500)/385)**2+((yy-300)/470)**2))
glow2=np.exp(-(((xx-15)/320)**2+((yy-850)/700)**2))
bg=np.clip(np.dstack([13+24*glow+3*glow2,20+40*glow+17*glow2,38+42*glow+17*glow2])+rng.normal(0,.8,(H,W,1)),0,255).astype('uint8')
def frame(index,S):
 sec,label,titles,subs,tags,kind=S
 im=Image.fromarray(bg.copy());d=ImageDraw.Draw(im)
 def rr(box,r,fill,outline=None,w=1):d.rounded_rectangle(box,r,fill,outline,w)
 def tx(x,y,s,size=25, color=white, role='normal',anchor=None):
  f={'normal':sans,'bold':bold,'mono':mono,'serif':serif}[role]
  if x==50 or x==78:
   while ImageFont.truetype(f,size).getlength(s)>575:size-=1
  d.text((x,y),s,font=ImageFont.truetype(f,size),fill=color,anchor=anchor)
 # decorative grid and portrait, original vector art
 for x in range(24,W,48):d.line((x,160,x,584),fill='#23394A')
 for y in range(160,590,48):d.line((20,y,699,y),fill='#23394A')
 d.ellipse((358,176,645,463),fill='#2B4A55',outline='#578379',width=2)
 d.arc((372,191,632,451),185,310,fill='#90C6AC',width=2)
 d.ellipse((437,224,573,361),fill='#422638')
 d.polygon([(415,407),(438,361),(477,346),(532,347),(573,371),(597,417),(597,487),(415,487)],fill='#397664')
 d.line([(426,475),(446,388),(484,366),(533,370),(569,386),(588,473)],fill='#4B8D75',width=5)
 rr((484,327,521,372),16,'#E5A789')
 d.ellipse((455,250,549,350),fill='#F7B99A')
 d.polygon([(446,285),(453,249),(479,231),(515,232),(542,247),(552,270),(541,304),(530,270),(506,258),(476,270),(461,303)],fill='#6D3B43')
 d.polygon([(444,272),(457,284),(460,335),(446,312),(439,282)],fill='#573442')
 d.arc((450,235,545,292),193,314,fill='#BB6C5B',width=4)
 for x in [474,521]:
  rr((x-17,286,x+18,311),8,None,'#553848',3)
  d.ellipse((x-3,294,x+4,302),fill='#56363D')
 d.line((492,296,504,296),fill='#553848',width=3)
 d.arc((491,310,512,329),5,165,fill='#9B5456',width=3)
 d.ellipse((539,322,549,333),fill='#FAD58D')
 rr((394,414,614,487),13,'#B0C7BD','#DDE5CF',2)
 rr((480,445,526,450),3,'#467769')
 # status chips and brand
 rr((48,147,354,192),22,'#1D3744','#40756F',1)
 tx(68,158,'ТОЧКА РАСЧЁТА   /   ТАБЛИЦЫ',17,lime,'bold')
 tx(49,252,'ВЕРА',25,white,'bold'); tx(49,292,'Проверяет отчёт',21,muted)
 tx(49,369,'×',38,amber,'bold'); tx(100,372,'ƒ(x)',30,lime,'mono')
 rr((43,505,677,1032),28,'#172337','#385465',2)
 tx(73,535,label,20,lime,'bold')
 for j,s in enumerate(titles): tx(72,582+j*54,s,39,white,'serif')
 for j,s in enumerate(subs):tx(74,703+j*39,s,24,muted)
 if kind in ('mystery','setup','result'):
  for j,tag in enumerate(tags):
   left=74+j*285; rr((left,813,left+265,948),16,'#21364A','#365564',2)
   tx(left+18,832,('D2','D3')[j],19,muted,'bold')
   tx(left+18,866,tag,34, (amber if j==1 else lime),'mono')
 else:
  rr((74,813,647,945),17,'#20364A','#365564',2)
  tx(98,840,tags[0],32,lime,'mono')
  tx(100,892,tags[1],25,amber if tags[1]=='FALSE' else muted,'bold')
 for j in range(len(scenes)):
  x=78+j*71; rr((x,980,x+58,986),3,lime if j<=index else '#374E60')
 tx(49,1060,'@goog.lesheets',21,muted,'bold')
 tx(654,1060,f'{index+1:02d}/{len(scenes):02d}',21,muted,'mono','ra')
 im.save(p/f's{index}.png')
for i,S in enumerate(scenes): frame(i,S)
# Original quiet harmonic bed with simple voiced chords and soft lead.
sr=44100;t=np.arange(total*sr)/sr;y=np.zeros(t.size)
for start in range(0,total,4):
 n=min(4*sr,len(y)-start*sr);u=np.arange(n)/sr
 notes=([146.83,220,293.66],[130.81,196,261.63],[110,174.61,220],[123.47,185,246.94])[(start//4)%4]
 env=(1-np.exp(-u*3))*np.minimum(1,np.maximum(0,(4-u)*1.5))
 y[start*sr:start*sr+n]+=sum(np.sin(2*np.pi*f*u+0.12*np.sin(2*np.pi*.16*u)) for f in notes)*env*.015
 for j,delay in enumerate([0.6,1.65,2.4]):
  n2=min(n-int(delay*sr),sr)
  if n2<=0:continue
  z=np.arange(n2)/sr;f=notes[(j+1)%3]*2
  y[start*sr+int(delay*sr):start*sr+int(delay*sr)+n2]+=(np.sin(2*np.pi*f*z)+.15*np.sin(2*np.pi*2*f*z))*(1-np.exp(-z*55))*np.exp(-z*5)*.043
y*=np.minimum(1,t/.5)*np.minimum(1,np.maximum(0,(total-t)/1.3))
with wave.open(str(p/'music.wav'),'wb') as w:w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes((y*32767).astype('<i2').tobytes())
for i,S in enumerate(scenes):
 frames=S[0]*24
 # 0.6–1.6% gentle ease-in; very legible and well inside Reel crop.
 filt=f"scale=1440:2560,zoompan=z='1+0.015*on/{frames}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={frames}:s=720x1280:fps=24,format=yuv420p"
 subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(p/f's{i}.png'),'-vf',filt,'-frames:v',str(frames),'-c:v','libx264','-threads','2','-preset','veryfast','-crf','25',str(p/f'clip{i}.mp4')],check=True)
(p/'concat.txt').write_text(''.join(f"file 'clip{i}.mp4'\n" for i in range(len(scenes))))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',str(p/'concat.txt'),'-i',str(p/'music.wav'),'-c:v','copy','-c:a','aac','-b:a','80k','-movflags','+faststart','-shortest',str(p/'isformula-vera-reel.mp4')],check=True)
