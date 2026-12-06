"""Empacota fontes nativos; nao compila EX5 nem altera resultados financeiros."""
from pathlib import Path
import hashlib,json,re,subprocess,zipfile
p=Path(__file__).resolve().parent;r=p.parents[1];old=p.parent/'v2_13_05_demo'
def sha(b):return hashlib.sha256(b).hexdigest()
log=(p/'validacao/TESTES_LOCAIS.txt').read_text()
assert 'DEMO_21400;Checks=88;Failures=0;' in log and 'EXIT_STATUS=0' in log
source=old/'MQL5/Experts/ModeloD_Demo';target=p/'MQL5/Experts/ModeloD_Demo'
changes=[];unchanged=[]
for f in sorted(source.iterdir()):
 b=f.read_bytes();n=(target/f.name).read_bytes()
 item={'file':f.name,'base_sha256':sha(b),'new_sha256':sha(n)}
 (unchanged if b==n else changes).append(item)
 for inc in re.findall(r'#include "([^"]+)"',n.decode()):assert (target/inc).is_file(),inc
assert not list((p/'MQL5').rglob('*.ex5'))
assert not subprocess.check_output(['git','diff','HEAD','--','entregas/v2_13_05_demo'],cwd=r).strip()
(p/'PRESERVACAO.json').write_text(json.dumps({'baseline_commit':'702c4d57d9de66ecf0d3e7dad11f580089a6ae42','baseline_delivery':'v2_13_05_demo','unchanged':unchanged,'changed':changes,'old_sources_untouched':True},ensure_ascii=False,indent=2)+'\n')
z=p/'ModeloD_DEMO_v2_14_00_Quatro_Niveis.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as archive:
 for f in sorted((p/'MQL5').rglob('*')):
  if f.is_file():archive.write(f,f.relative_to(p))
 for name in ['LEIA_PRIMEIRO.txt','MUDANCAS.txt','VALIDACAO.txt','FONTES_ROLAGEM.txt','configuracao/ModeloD_DEMO_v2_14_00_Observacao.set']:
  archive.write(p/name,name)
with zipfile.ZipFile(z) as archive:
 assert archive.testzip() is None
 for f in (p/'MQL5').rglob('*'):
  if f.is_file():assert archive.read(str(f.relative_to(p)))==f.read_bytes()
manifest={'version':'2.14.00','MQL5_version':'2.140','date':'2026-12-06','native_compilation':'PENDING_USER_METAEDITOR','EX5_produced':False,'demo_execution':'PENDING_NATIVE_HOMOLOGATION','checks_new':88,'checks_baseline_separate':240,'sanitizers':['address','undefined'],'checks_failed':0,'modified_MQL_sources':len(changes),'unchanged_MQL_sources':len(unchanged),'zip_verified':True,'files':[]}
for f in sorted(p.rglob('*')):
 if f.is_file() and '__pycache__' not in str(f) and f.name!='MANIFESTO.json':manifest['files'].append({'path':str(f.relative_to(p)),'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())})
(p/'MANIFESTO.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(f'ZIP verified: {z.name}, {z.stat().st_size} bytes; {len(changes)} changed/{len(unchanged)} unchanged MQL files; 88 checks passed')
