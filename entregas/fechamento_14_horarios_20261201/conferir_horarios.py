from pathlib import Path
import pickle,csv,json,collections
import numpy as np
P=Path(__file__).parent;C=Path('/workspace/work/fechamento_14_horarios_20261201');m=pickle.load(open('/workspace/work/modelod_espera_5min_20261122/resultados.pickle','rb'));b=pickle.load(open(C/'blocos.pickle','rb'));data=m['base']['data'];blocks=b['blocks'];requested=list(csv.DictReader((P.parent/'combinacao_4_niveis_r61_venda_20261122/REPLAY_14_DATAS_28_JANELAS.csv').open(encoding='utf-8-sig'),delimiter=';'))
def fmt(t):return f'{t//3600000:02d}:{t//60000%60:02d}:{t//1000%60:02d}.{t%1000:03d}'
def mm(t):return f'{t//60:02d}:{t%60:02d}'
def minute(t):return int(t[:2])*60+int(t[3:5])
audit=[];accepted={};cand=collections.defaultdict(list)
for key,a in blocks.items():
 d,col,ch=key
 for mins in np.unique(a[:,0]//60000):
  mins=int(mins);v=a[a[:,0]//60000==mins];tm=mm(mins);bar=next((v for v in data['bars'][d] if v[0][:5]==tm),None)
  if bar is None:continue
  actual=(int(v[0,1]),int(v[:,1].max()),int(v[:,1].min()),int(v[-1,1]));expected=tuple(bar[1:5]);qty=int(v[:,2].sum());strict=actual==expected;ties=expected[0] in v[v[:,0]==v[0,0],1] and expected[3] in v[v[:,0]==v[-1,0],1];priceOK=actual[1:3]==expected[1:3] and bool(ties);ok=priceOK and qty==bar[5]
  r=dict(date=d,source_column=col,chunk=ch,minute=tm,records=len(v),first=fmt(int(v[0,0])),last=fmt(int(v[-1,0])),open=actual[0],high=actual[1],low=actual[2],close=actual[3],quantity=qty,expected_open=expected[0],expected_high=expected[1],expected_low=expected[2],expected_close=expected[3],expected_quantity=bar[5],strict_OHLC_match=strict,endpoints_compatible_same_ms=bool(ties),quantity_match=qty==bar[5],accepted=ok)
  audit.append(r);cand[d,tm].append((r,v))
  if ok:
   if (d,tm) in accepted:
    # Never count duplicate captures twice. Keep individual verified copy only.
    prev=accepted[d,tm];assert np.array_equal(prev[:,:3],v[:,:3]),('Different full copies',d,tm)
   else:accepted[d,tm]=v
with (P/'AUDITORIA_MINUTOS.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(audit[0]),delimiter=';');w.writeheader();w.writerows(audit)
resolution=[];missing=[]
for d in sorted({r['date'] for r in requested}):
 req=[r for r in requested if r['date']==d];level=req[0]['levels'];g=m['gates'][d,level];opening_tm=data['bars'][d][0][0][:5];en=int(g['o']['entry']);entry_tm=g['o']['entry_minute']
 if (d,opening_tm) not in accepted:
  missing.append(dict(date=d,level=level,reason='OPENING_MINUTE_NOT_VALIDATED',minute=opening_tm));continue
 opening=accepted[d,opening_tm];openingms=int(opening[0,0]);release=openingms+300000;gatetm=mm(release//60000)
 if (d,gatetm) not in accepted:
  missing.append(dict(date=d,level=level,reason='ACTIVATION_MINUTE_NOT_VALIDATED',minute=gatetm));continue
 assert gatetm==entry_tm,(d,gatetm,entry_tm)
 es=accepted[d,entry_tm];touches=es[es[:,1]<=en];assert len(touches);touch=int(touches[0,0]);keep=touch>release
 # Any earlier observed touch would contradict the frozen first-touch minute.
 for (dd,tm),a in accepted.items():
  if dd==d and minute(tm)<minute(entry_tm):assert not np.any(a[:,1]<=en),(d,tm,en)
 key='S38_200_1000' if level=='S38.2' else 'S61_100_ORIGINAL';old=next(r for r in m['recipes'][key] if r['date']==d);points=old['points'] if keep else 0
 opening_meta=next(r for r in audit if r['date']==d and r['minute']==opening_tm and r['accepted']);touch_meta=next(r for r in audit if r['date']==d and r['minute']==entry_tm and r['accepted'])
 r=dict(opening_source_column=opening_meta['source_column'],opening_excel_row=int(opening[0,3]),first_touch_source_column=touch_meta['source_column'],first_touch_excel_row=int(touches[0,3]),first_touch_quantity=int(touches[0,2]),date=d,sheet_label=next(r['sheet'] for r in b['metadata'] if r['date']==d),contract=req[0]['contract'],level=level,entry_level=en,opening_time=fmt(openingms),opening_price=int(opening[0,1]),opening_reference_price=int(data['bars'][d][0][1]),activation_time=fmt(release),first_touch_time=fmt(touch),first_touch_price=int(touches[0,1]),touch_minus_activation_ms=touch-release,retained=keep,decision='ORDER_ALLOWED_TOUCH_AFTER_RELEASE' if keep else 'OPPORTUNITY_CONSUMED_NO_ORDER',points_if_retained=old['points'],points_in_filtered_case=points,opening_minute_verified=True,touch_minute_verified=True)
 resolution.append(r);print(d,level,r['opening_time'],r['activation_time'],r['first_touch_time'],'KEEP' if keep else 'CONSUMED',points,flush=True)
if resolution:
 with (P/'DECISAO_14_HORARIOS.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(resolution[0]),delimiter=';');w.writeheader();w.writerows(resolution)
(P/'MINUTOS_NAO_VALIDADOS.json').write_text(json.dumps(missing,ensure_ascii=False,indent=2)+'\n')
(C/'auditoria.pickle').write_bytes(pickle.dumps(dict(accepted=accepted,audit=audit,resolution=resolution,missing=missing,m=m)))
print('VALIDATED_MINUTES',len(accepted),'RESOLVED',len(resolution),'MISSING',json.dumps(missing),flush=True)
