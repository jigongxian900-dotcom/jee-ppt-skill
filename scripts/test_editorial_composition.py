from pathlib import Path
import tempfile
from PIL import Image
from editorial_composition import type_block,image_landmarks,purchase_rows

def rejects(f):
 try:f()
 except ValueError:return
 raise AssertionError('invalid input accepted')

def run():
 rejects(lambda:type_block('t','降噪\n从细节开始',[0,0,850,190],size=64))
 t=type_block('t','降噪\n从细节开始',[0,0,850,230],size=64);assert t['text']=='降噪\n从细节开始' and t['size']==64
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp)/'a.png';Image.new('RGB',(200,100)).save(p)
  i,o,r=image_landmarks('image',p,[100,100,400,400],[dict(id='m',anchor=[.5,.5],label_box=[600,200,200,100],text='Label',source='actual image',edge='left')]);assert r[0]['effective_anchor']==[300,300]
  i,o,r=image_landmarks('cropped',p,[100,100,400,400],[dict(id='m',anchor=[.5,.5],label_box=[600,200,200,100],text='Label',source='actual image',edge='left')],source_crop=[.25,0,.25,0]);assert r[0]['effective_anchor']==[300,300] and i['w']==400 and i['h']==400
  rejects(lambda:image_landmarks('i',p,[0,0,400,400],[dict(id='x',anchor=[.1,.5],label_box=[500,0,100,100],text='x',source='a')],source_crop=[.25,0,.25,0]))
  rejects(lambda:image_landmarks('i',p,[0,0,400,400],[dict(id='x',anchor=[2,0],label_box=[500,0,100,100],text='x',source='a')]))
  rejects(lambda:image_landmarks('i',p,[0,0,400,400],[dict(id='x',anchor=[.5,.5],label_box=[100,100,200,200],text='x',source='a')]))
 row=dict(question='设备',answer='蓝牙连接',implication='功能按设备核验',source='vendor')
 assert len(purchase_rows([row],box=[0,0,1400,140]))==4
 rejects(lambda:purchase_rows([dict(question='卖点',answer='好',implication='买')],box=[0,0,1400,140]))
 print('PASS: multiline budget, contain/crop anchor mapping, exclusion, overlap and missing-evidence rejection')
if __name__=='__main__':run()
