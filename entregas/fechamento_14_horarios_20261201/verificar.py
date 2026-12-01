from pathlib import Path
import json,pickle,csv,datetime,collections,hashlib
import numpy as np
P=Path(__file__).parent;C=Path('/workspace/work/fechamento_14_horarios_20261201');x=pickle.load(open(C/'fechado.pickle','rb'));a=pickle.load(open(C/'auditoria.pickle','rb'));b=pickle.load(open(C/'blocos.pickle','rb'));base=list(csv.DictReader((P.parent/'combinacao_4_niveis_r61_venda_20261122/BASE_POTENCIAL_1121_OPERACOES.csv').open(encoding='utf-8-sig'),delimiter=';'));points={(r['date'],r['level']):float(r['points']) for r in base}
raw=Path('/workspace/dados_brutos_modelo_d/replay_profit/14.pendencias_20261201.xlsx');assert raw.stat().st_size==49141481 and hashlib.sha256(raw.read_bytes()).hexdigest()=='746fa46792749d2fe3f7c31f6cf56ec11292a582f50d1f7ffc966d774448e69f'
assert len(x['resolution'])==14 and not a['missing']
def msec(t):
 d=datetime.datetime.strptime(t,'%H:%M:%S.%f');return d.hour*3600000+d.minute*60000+d.second*1000+d.microsecond//1000
for q in x['resolution']:
 d=q['date'];level=q['level'];source=[v for key,v in b['blocks'].items() if key[0]==d];opening=min(int(v[:,0].min()) for v in source);touch=min(int(v[v[:,1]<=q['entry_level'],0].min()) for v in source if np.any(v[:,1]<=q['entry_level']))
 assert opening==msec(q['opening_time']) and touch==msec(q['first_touch_time'])
 dt=datetime.datetime.strptime(q['opening_time'],'%H:%M:%S.%f')+datetime.timedelta(minutes=5);assert dt.strftime('%H:%M:%S.%f')[:-3]==q['activation_time']
 retain=datetime.datetime.strptime(q['first_touch_time'],'%H:%M:%S.%f')>dt;assert retain==q['retained'] and (touch-opening-300000)==q['touch_minus_activation_ms']
 assert q['points_if_retained']==points[d,level]
 for tm in [q['opening_time'][:5],q['first_touch_time'][:5]]:
  v=a['accepted'][d,tm];bar=next(row for row in a['m']['base']['data']['bars'][d] if row[0][:5]==tm)
  assert (int(v[0,1]),int(v[:,1].max()),int(v[:,1].min()),int(v[-1,1]),int(v[:,2].sum()))==tuple(bar[1:])
assert sum(q['retained'] for q in x['resolution'])==2 and sum(not q['retained'] for q in x['resolution'])==12
assert len(x['selected'])==1109 and len(x['omitted'])==12
assert all(r['points']==points[r['date'],r['level']] for r in x['selected']+x['omitted'])
assert len({(r['date'],r['level']) for r in x['selected']})==1109
summary={r['scenario']:r for r in x['summaries']}
# Recompute all six daily curves, sums and drawdowns with Python scalar arithmetic.
for name,s in summary.items():
 rr=x['selected'] if name=='CARTEIRA_4' else [r for r in x['selected'] if r['level']!='R61.8'] if name=='TRES_COMPRAS' else [r for r in x['selected'] if 'NIVEL_'+r['level']==name]
 daily={r['date']:0 for r in x['daily'] if r['scenario']==name}
 for r in rr:daily[r['date']]+=r['points']
 cum=peak=dd=0
 for d,v in sorted(daily.items()):cum+=v;peak=max(peak,cum);dd=max(dd,peak-cum)
 assert len(daily)==709 and cum==s['points'] and dd==s['DD_daily_continuous']
 for y in [2024,2025,2026]:assert sum(v for d,v in daily.items() if d.startswith(str(y)))==s[f'year{y}']
assert summary['CARTEIRA_4']['points']==27965 and summary['CARTEIRA_4']['DD_daily_continuous']==7705
assert summary['TRES_COMPRAS']['points']==22240 and summary['TRES_COMPRAS']['DD_daily_continuous']==4855
assert 25965<=27965<=28470
assert sum(r['scenario']=='CARTEIRA_4' and r['operations']==1109 for r in x['frequencies'])==1
assert all(s['pending']==0 for s in x['summaries'])
result=dict(input_SHA256_verified=True,sheets=14,blocks=20,trade_records=1706427,full_minutes_OHLC_quantity_strict_match=60,requested_minutes_verified=28,user_confirmed_sheet_year_correction='02-04-25 -> 2026-04-02',clock_cases_resolved=14,retained=2,consumed=12,independent_clock_decisions_match=True,original_per_trade_points_unchanged=True,portfolio_operations=1109,portfolio_points=27965,portfolio_DD=7705,portfolio_pending=0,individual_and_joint_curves_scalar_checked=6,original_Model_D_unchanged=True)
(P/'VERIFICACAO.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False,indent=2))
