import json
from pathlib import Path as P
from PIL import Image,ImageDraw
for f in P('candidates').glob('*/manifest.json'):
 d=json.loads(f.read_text());r=[x for x in d['rows'] if x['status']=='await_visual']
 for j in range(0,len(r),20):
  rows=r[j:j+20];out=Image.new('RGB',(4*290,((len(rows)+3)//4)*100),'white');dr=ImageDraw.Draw(out)
  for i,row in enumerate(rows):
   x,y=(i%4)*290,(i//4)*100
   dr.text((x+3,y+1),row['group']+' m=%.2f'%row['motion'],fill='black')
   for a,n in enumerate(('F0','F1','F2')):out.paste(Image.open(f.parent/row['group']/(n+'.png')).resize((94,84)),(x+95*a,y+15))
  out.save(f.parent/f'audit_{j//20}.jpg',quality=89)
