from pathlib import Path
import csv,json,pickle,hashlib,collections,copy
import numpy as np
P=Path(__file__).parent;R=P.parents[1];E=R/'entregas';C=Path('/workspace/work/fechamento_14_horarios_20261201')
audit=pickle.load(open(C/'auditoria.pickle','rb'));assert not audit['missing'] and len(audit['resolution'])==14
m=audit['m'];days=m['base']['data']['days'];di={d:i for i,d in enumerate(days)}
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig'),delimiter=';'))
def write(name,rows):
 if not rows:return
 with (P/name).open('w',encoding='utf-8-sig',newline='') as f:
  keys=list(dict.fromkeys(k for r in rows for k in r));w=csv.DictWriter(f,fieldnames=keys,delimiter=';');w.writeheader();w.writerows(rows)
def dd(a):
 c=np.cumsum(a);return float(np.max(np.maximum.accumulate(np.r_[0,c])[1:]-c))
base=read(E/'combinacao_4_niveis_r61_venda_20261122/BASE_POTENCIAL_1121_OPERACOES.csv');assert len(base)==1121
res={(r['date'],r['level']):r for r in audit['resolution']};selected=[];omitted=[];patch=[]
for r in base:
 r=r.copy();r['points']=float(r['points']);r['entry']=float(r['entry']);r['waiting_ms']=int(r['waiting_ms']);was_pending=r['clock_pending']=='True';r['was_clock_pending']=was_pending;r['clock_pending']=False;r['previous_gate_status']=r.get('status','')
 if was_pending:
  q=res[r['date'],r['level']];assert q['points_if_retained']==r['points'] and q['entry_level']==r['entry'];r.update(opening_time_confirmed=q['opening_time'],activation_time_confirmed=q['activation_time'],first_touch_time_confirmed=q['first_touch_time'],first_touch_offset_ms=q['touch_minus_activation_ms'],gate_decision=q['decision'],status='RETAINED' if q['retained'] else 'CONSUMED_DURING_WAIT')
  if q['retained']:selected.append(r)
  else:omitted.append(r)
 else:r['status']='RETAINED_NO_WAIT' if r['waiting_ms']==0 else 'RETAINED';selected.append(r)
assert len(selected)==1109 and len(omitted)==12
for q in audit['resolution']:
 g=m['gates'][q['date'],q['level']]
 def ms(s):
  h,mi,se=s.split(':');se,f=se.split('.');return int(h)*3600000+int(mi)*60000+int(se)*1000+int(f)
 op=ms(q['opening_time']);touch=ms(q['first_touch_time']);assert g['olo']<=op<=g['ohi'] and g['tlo']<=touch<=g['thi']
 patch.append(dict(date=q['date'],level=q['level'],contract=q['contract'],opening_ms=op,opening_time=q['opening_time'],activation_ms=op+300000,activation_time=q['activation_time'],first_touch_ms=touch,first_touch_time=q['first_touch_time'],status='RETAINED' if q['retained'] else 'CONSUMED_DURING_WAIT',verified_with='14.pendencias.xlsx OHLC+quantity exact',sheet=q['sheet_label']))
(P/'HORARIOS_CONFIRMADOS_PATCH.json').write_text(json.dumps(patch,ensure_ascii=False,indent=2)+'\n')
# Compute every financial result from the frozen per-operation CSV, not a new exit engine.
annual=[];monthly=[];daily=[];summaries=[];level_daily=[];closed_curves={};frequencies=[]
groups={'CARTEIRA_4':selected,'TRES_COMPRAS':[r for r in selected if r['level']!='R61.8']}
for l in ['S23.6','S38.2','S61.8','R61.8']:groups['NIVEL_'+l]=[r for r in selected if r['level']==l]
for name,rows in groups.items():
 a=np.zeros(709);n=np.zeros(709,dtype=int)
 for r in rows:a[di[r['date']]]+=r['points'];n[di[r['date']]]+=1
 s=dict(scenario=name,operations=len(rows),points=float(a.sum()),DD_daily_continuous=dd(a),pending=0,monthly_average=float(a.sum())/34)
 for year in [2024,2025,2026]:
  mask=np.array([d.startswith(str(year)) for d in days]);s[f'year{year}']=float(a[mask].sum());annual.append(dict(scenario=name,year=year,scope='JanOut' if year==2026 else 'AnoCompleto',operations=int(n[mask].sum()),points=float(a[mask].sum()),DD_year=dd(a[mask])))
 for month in sorted({d[:7] for d in days}):
  mask=np.array([d.startswith(month) for d in days]);monthly.append(dict(scenario=name,month=month,operations=int(n[mask].sum()),points=float(a[mask].sum()),DD_month=dd(a[mask])))
 cumulative=np.cumsum(a);peak=np.maximum.accumulate(np.r_[0,cumulative])[1:]
 for i,d in enumerate(days):daily.append(dict(scenario=name,date=d,operations=int(n[i]),points=a[i],cumulative=cumulative[i],peak=peak[i],drawdown=peak[i]-cumulative[i]))
 f=dict(scenario=name,operations=len(rows),TP=sum(r['reason']=='TP' for r in rows),SL=sum(r['reason']=='SL' for r in rows),CUT=sum(r['reason']=='CUT' for r in rows))
 for reason in ['TP','SL','CUT']:f['entries_per_'+reason]=len(rows)/f[reason] if f[reason] else '';f[reason+'_pct']=100*f[reason]/len(rows)
 frequencies.append(f);summaries.append(s);closed_curves[name]=(a,n)
assert closed_curves['CARTEIRA_4'][0].sum()==27965 and dd(closed_curves['CARTEIRA_4'][0])==7705
costs=[]
for name in ['CARTEIRA_4','TRES_COMPRAS']:
 a,n=closed_curves[name]
 for fee in [0,5,10]:
  net=a-fee*n;row=dict(scenario=name,hypothetical_cost_per_operation=fee,points=float(net.sum()),DD_continuous=dd(net))
  for year in [2024,2025,2026]:row[f'year{year}']=float(net[np.array([d.startswith(str(year)) for d in days])].sum())
  costs.append(row)
# Reference earlier extremes without rewriting historical outputs.
previous=read(E/'combinacao_4_niveis_r61_venda_20261122/RESUMO_EXTREMOS.csv');comparison=[dict(scenario=r['case'],operations=int(r['operations']),points=float(r['points']),DD=float(r['DD_continuous']),status='HISTORICAL_BOUND_BEFORE_UPLOAD') for r in previous]+[dict(scenario='FINAL_VERIFICADO',operations=1109,points=27965,DD=7705,status='CLOSED_UNDER_SAVED_METHODOLOGY')]
write('RESULTADOS_FECHADOS.csv',summaries);write('ANUAL_FECHADO.csv',annual);write('MENSAL_FECHADO.csv',monthly);write('DIARIO_FECHADO.csv',daily);write('OPERACOES_RETIDAS_1109.csv',selected);write('OPORTUNIDADES_CONSUMIDAS_12.csv',omitted);write('FREQUENCIAS_FECHADAS.csv',frequencies);write('COMPARACAO_COM_LIMITES_ANTERIORES.csv',comparison);write('CUSTOS_HIPOTETICOS.csv',costs)
# Reconcile previously provisional models using the same 14 decisions; no new optimization.
updated_models=[]
for scenario in m['scenarios']:
 orig=np.zeros(709);lo=np.zeros(709);hi=np.zeros(709);remaining=0
 for key in scenario['recipes']:
  for r in m['recipes'][key]:
   original_status=m['gates'][r['date'],r['level']]['row']['status'];q=res.get((r['date'],r['level']));status=('RETAINED' if q['retained'] else 'CONSUMED_DURING_WAIT') if q else original_status;i=di[r['date']];orig[i]+=r['points']
   if status=='RETAINED':lo[i]+=r['points'];hi[i]+=r['points']
   elif status=='CLOCK_BOUNDARY_PENDING':remaining+=1;lo[i]+=min(0,r['points']);hi[i]+=max(0,r['points'])

 row=dict(scenario=scenario['id'],original_points=float(orig.sum()),lower=float(lo.sum()),upper=float(hi.sum()),DD_lower=dd(hi),DD_upper=dd(lo),clock_pending=remaining)
 for year in [2024,2025,2026]:
  mask=np.array([d.startswith(str(year)) for d in days]);row[f'year{year}_lower']=float(lo[mask].sum());row[f'year{year}_upper']=float(hi[mask].sum())
 updated_models.append(row)
write('RECONCILIACAO_ESTUDOS_ANTERIORES.csv',updated_models)
# Exact configuration remains a research reservation, not a deployment change.
config=json.loads((E/'combinacao_4_niveis_r61_venda_20261122/CONFIGURACAO_RESERVADA_4_NIVEIS.json').read_text());config.update(clock_pending=0,closed_as_of='2026-12-01',source='14.pendencias.xlsx',research_only=True)
(P/'CONFIGURACAO_4_NIVEIS_FECHADA.json').write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n')
(C/'fechado.pickle').write_bytes(pickle.dumps(dict(summaries=summaries,annual=annual,monthly=monthly,daily=daily,selected=selected,omitted=omitted,resolution=audit['resolution'],audit=audit['audit'],patch=patch,frequencies=frequencies,costs=costs,updated_models=updated_models,comparison=comparison)))
print(json.dumps(dict(summary=summaries[0],levels=summaries[2:],annual=[r for r in annual if r['scenario']=='CARTEIRA_4']),ensure_ascii=False,indent=2))
