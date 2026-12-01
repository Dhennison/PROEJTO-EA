from pathlib import Path
import zipfile,csv,json,pickle,re,datetime,collections,posixpath
from array import array
from decimal import Decimal
import numpy as np
from lxml import etree as ET
P=Path(__file__).parent;C=Path('/workspace/work/fechamento_14_horarios_20261201');C.mkdir(exist_ok=True);raw=Path('/workspace/dados_brutos_modelo_d/replay_profit/14.pendencias_20261201.xlsx')
NS='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}';REL='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
def cols(n):
 s=''
 while n:n,r=divmod(n-1,26);s=chr(65+r)+s
 return s
def msec(s):
 h,m,s=s.split(':');s,f=s.split('.');return int(h)*3600000+int(m)*60000+int(s)*1000+int(f)
def fmt(t):return f'{t//3600000:02d}:{t//60000%60:02d}:{t//1000%60:02d}.{t%1000:03d}'
def num(v):
 if isinstance(v,str) and ',' in v:v=v.replace('.','').replace(',','.')
 d=Decimal(v);assert d==int(d);return int(d)
blockmeta=[];blocks={};annotations=[]
with zipfile.ZipFile(raw) as z:
 strings=[]
 if 'xl/sharedStrings.xml' in z.namelist():
  with z.open('xl/sharedStrings.xml') as f:
   for ev,e in ET.iterparse(f,events=('end',),tag=NS+'si'):
    strings.append(''.join(e.itertext()));e.clear()
    while e.getprevious() is not None:del e.getparent()[0]
 def val(c):
  v=c.find(NS+'v');t=c.get('t')
  if t=='s':return strings[int(v.text)] if v is not None else None
  if t=='inlineStr':return ''.join(c.find(NS+'is').itertext())
  return v.text if v is not None else None
 relationships={e.get('Id'):e.get('Target') for e in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
 workbook=ET.fromstring(z.read('xl/workbook.xml'));sheets=[(e.get('name'),posixpath.normpath('xl/'+relationships[e.get(REL+'id')])) for e in workbook.find(NS+'sheets')]
 for title,path in sheets:
  day=datetime.datetime.strptime(title[:8],'%d-%m-%y').date().isoformat()
  if title=='02-04-25':day='2026-04-02' # Explicit user confirmation in this chat.
  parts=[];lookup={};buffers={};chunks=collections.defaultdict(int)
  with z.open(path) as f:
   for event,row in ET.iterparse(f,events=('end',),tag=NS+'row'):
    rn=int(row.get('r'))
    if rn==1:
     header={c.get('r').rstrip('0123456789'):val(c) for c in row}
     for index in range(1,40):
      col=cols(index)
      if header.get(col)=='Data' and header.get(cols(index+2))=='Valor' and header.get(cols(index+3))=='Quantidade':
       parts.append((col,cols(index+2),cols(index+3)));buffers[col]=array('q')
     assert parts,(title,header);lookup={c for part in parts for c in part}
    else:
     v={c.get('r').rstrip('0123456789'):val(c) for c in row if c.get('r').rstrip('0123456789') in lookup}
     for tcol,pcol,qcol in parts:
      t=v.get(tcol)
      if not t:continue
      if t=='Data':
       if buffers[tcol]:blocks[day,tcol,chunks[tcol]]=np.frombuffer(buffers[tcol],dtype=np.int64).reshape(-1,4).copy();chunks[tcol]+=1;buffers[tcol]=array('q')
       continue
      if not re.fullmatch(r'\d{2}:\d{2}:\d{2}\.\d{3}',t):annotations.append(dict(sheet=title,row=rn,column=tcol,text=t));continue
      try:p=num(v[pcol]);q=num(v[qcol]);assert p>0 and p%5==0 and q>0
      except Exception as e:raise RuntimeError((title,rn,tcol,t,v.get(pcol),v.get(qcol))) from e
      buffers[tcol].extend((msec(t),p,q,rn))
    row.clear()
    while row.getprevious() is not None:del row.getparent()[0]
  for col,buf in buffers.items():
   if buf:blocks[day,col,chunks[col]]=np.frombuffer(buf,dtype=np.int64).reshape(-1,4).copy()
  for key,a in list(blocks.items()):
   if key[0]!=day:continue
   dif=np.diff(a[:,0]);up=int((dif>0).sum());down=int((dif<0).sum());assert up==0 or down==0,('Mixed chronology',title,key,up,down)
   chronological=a[::-1].copy() if down else a.copy();blocks[key]=chronological
   blockmeta.append(dict(sheet=title,date=day,time_column=key[1],chunk=key[2],records=len(a),original_order='DESCENDING' if down else 'ASCENDING',first=fmt(int(chronological[0,0])),last=fmt(int(chronological[-1,0]))))
  print(title,'mapped',day,[(r['time_column'],r['records'],r['first'],r['last']) for r in blockmeta if r['date']==day],flush=True)
(C/'blocos.pickle').write_bytes(pickle.dumps(dict(blocks=blocks,metadata=blockmeta,annotations=annotations),protocol=4))
with (P/'INVENTARIO_BLOCOS.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(blockmeta[0]),delimiter=';');w.writeheader();w.writerows(blockmeta)
(P/'ANOTACOES_NAO_NEGOCIOS.json').write_text(json.dumps(annotations,ensure_ascii=False,indent=2)+'\n');print('BLOCKS',len(blockmeta),'RECORDS',sum(r['records'] for r in blockmeta),flush=True)
