from pathlib import Path
import csv,pickle,json,hashlib,zipfile,shutil
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4,landscape
from reportlab.lib import colors
P=Path(__file__).parent;R=P.parents[1];E=R/'entregas';C=Path('/workspace/work/fechamento_14_horarios_20261201');x=pickle.load(open(C/'fechado.pickle','rb'));audit=pickle.load(open(C/'auditoria.pickle','rb'))
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig'),delimiter=';'))
main=next(r for r in x['summaries'] if r['scenario']=='CARTEIRA_4');three=next(r for r in x['summaries'] if r['scenario']=='TRES_COMPRAS');lv=[r for r in x['summaries'] if r['scenario'].startswith('NIVEL_')]
w=Workbook();w.remove(w.active)
for name,rows in [('Resumo',x['summaries']),('Anual',x['annual']),('Mensal',x['monthly']),('Diario',x['daily']),('14_Horarios',x['resolution']),('1109_Operacoes',x['selected']),('12_Consumidas',x['omitted']),('Frequencias',x['frequencies']),('Auditoria_Minutos',x['audit']),('Inventario_Blocos',read(P/'INVENTARIO_BLOCOS.csv')),('Limites_Anteriores',x['comparison']),('Custos_Hipoteticos',x['costs']),('Outros_Estudos',x['updated_models'])]:
 s=w.create_sheet(name);keys=list(dict.fromkeys(k for r in rows for k in r));s.append(keys)
 for r in rows:s.append([r.get(k) for k in keys])
 s.freeze_panes='A2';s.auto_filter.ref=s.dimensions
 for cell in s[1]:cell.font=Font(bold=True,color='FFFFFF');cell.fill=PatternFill('solid',fgColor='17354E')
 for col in s.columns:s.column_dimensions[col[0].column_letter].width=min(48,max(13,max(len(str(c.value or '')) for c in list(col)[:40])+2))
w.save(P/'Carteira_4_Niveis_Fechada_20261201.xlsx')
def n(v):return f'{float(v):,.0f}'.replace(',','.')
styles=getSampleStyleSheet();story=[]
def para(t):story.append(Paragraph(t,styles['BodyText']));story.append(Spacer(1,8))
def title(t):story.append(Paragraph(t,styles['Heading1']));story.append(Spacer(1,10))
def table(head,rows,widths=None):
 t=Table([[Paragraph(str(v),styles['BodyText']) for v in r] for r in [head]+rows],colWidths=widths,repeatRows=1);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#DDE7EF')),('GRID',(0,0),(-1,-1),.3,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),6)]));story.append(t);story.append(Spacer(1,12))
title('Carteira de quatro níveis — 14 horários resolvidos')
para('Fechamento em 01/12/2026, sob a metodologia de preços do estudo. Período: janeiro/2024 a outubro/2026. Um contrato por nível, oportunidades independentes e simultaneidade permitida; sem reentrada e sem novo stop financeiro conjunto.')
table(['Nível','Direção','Stop','Alvo','Espera'],[['S23,6%','Compra limitada','200','500','Sem espera'],['S38,2%','Compra limitada','200','1.000','5 minutos corridos'],['S61,8%','Compra limitada','100','S50% original','5 minutos corridos'],['R61,8%','Venda limitada','375','1.000','Sem espera']])
table(['Período','Operações','Resultado bruto','DD do período'],[[r['year'],r['operations'],n(r['points']),n(r['DD_year'])] for r in x['annual'] if r['scenario']=='CARTEIRA_4']+[['TOTAL / DD CONTÍNUO',1109,'+27.965','7.705']])
para('<b>Zero pendências de horário nesta carteira.</b> Das 14 oportunidades: 12 foram consumidas antes da liberação e não geram ordem; duas permanecem e deram stop (-100 em20/02/2024 e -200 em24/06/2026). A média dos34meses é822,5pontos/mês, antes dos custos.')
para('DD sobre a soma DIÁRIA dos quatro níveis, em709pregões cronológicos, pico inicialzero e sem reinício mensal/anual. Não é soma dosDDs individuais nem soma dosDDs anuais. Pontos brutos, execução teórica na grade5, sem custos, slippage, fila ou latência.')
story.append(PageBreak());title('Conferência dos 14 casos')
para('Cada abertura foi identificada no primeiro negócio efetivo. Liberação = abertura +300segundos. Toque até esse instante inclusive consome a oportunidade. Os28minutos solicitados conferem exatamente OHLC e quantidade; ao todo60minutos completos do arquivo puderam ser validados.')
table(['Data','Contrato','Nível','Abertura','Liberação','Primeiro toque','Decisão','Pontos'],[[r['date'],r['contract'],r['level'],r['opening_time'],r['activation_time'],r['first_touch_time'],'Opera' if r['retained'] else 'Consumida',n(r['points_in_filtered_case'])] for r in x['resolution']],[75,60,50,105,105,105,75,55])
para('20/02/2024: toque432milissegundos depois da liberação;24/06/2026: toque13,635segundos depois. O cálculo não inclui latência real de envio/aceitação de ordem. A aba02-04-25 foi associada a02/04/2026 por confirmação explícita do usuário e correspondência de preços/quantidades. O arquivo original não foi alterado.')
story.append(PageBreak());title('Contribuição dos níveis e comparação')
table(['Nível','Operações','2024','2025','2026 jan-out','Total','DD próprio'],[[r['scenario'].replace('NIVEL_',''),r['operations'],n(r['year2024']),n(r['year2025']),n(r['year2026']),n(r['points']),n(r['DD_daily_continuous'])] for r in lv])
table(['Composição fechada','Total bruto','DD contínuo'],[['Três compras, sem R61',n(three['points']),n(three['DD_daily_continuous'])],['Quatro níveis, com R61',n(main['points']),n(main['DD_daily_continuous'])]])
para('A venda acrescenta+5.725pontos e aumenta o DD em2.850pontos frente às três compras. Não presumir que adicionar venda reduz risco. O resultado de2026continua menor que os dois anos anteriores. Escolha de parâmetros histórica; o fechamento não equivale a validação futura independente.')
para('Método e rastreabilidade:14abas,20blocos,1.706.427negócios extraídos preservando quantidade, milissegundos, linhas idênticas e ordem original. Blocos decrescentes foram invertidos integralmente para ordem cronológica. Validada a integridade doXLSX porSHA256 igual ao registroGitHub. Nenhum valor das operações anteriores foi alterado: apenas seleção/exclusão pelo horário. Arquivos indicam aba, coluna e linhaExcel do primeiro negócio e primeiro toque.')
para('Fontes históricas permanecem M1MT5/Profit/Cedro auditado eReplaypontual onde validado. Não é auditoria integral tickatick dos34meses. OModeloDoriginal sem espera e os demais estudos foram preservados. Os15casos restantes do estudo doscinconíveis com espera e os16casos antigos R23/R50 não pertencem a esta carteira. Nenhuma variante promovida para operação real;50/250dos5emstand-by.')
SimpleDocTemplate(str(P/'Carteira_4_Niveis_Fechada_20261201.pdf'),pagesize=landscape(A4),leftMargin=25,rightMargin=25,topMargin=24,bottomMargin=24).build(story)
# Preserve the received original in the requested branch as well as its release.
raw=Path('/workspace/dados_brutos_modelo_d/replay_profit/14.pendencias_20261201.xlsx');dest=P/'originais/14.pendencias.xlsx';dest.parent.mkdir(exist_ok=True)
if dest.exists():assert hashlib.sha256(dest.read_bytes()).hexdigest()==hashlib.sha256(raw.read_bytes()).hexdigest()
else:shutil.copyfile(raw,dest)
cachefiles=[C/'blocos.pickle',C/'fechado.pickle'];meta=[]
with zipfile.ZipFile(P/'Cache_Fechamento_14_Horarios_20261201.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for f in cachefiles:
  arc='work/fechamento_14_horarios_20261201/'+f.name;z.write(f,arcname=arc);meta.append(dict(archive_path=arc,bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
 z.writestr('INVENTARIO_CACHE.json',json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
with zipfile.ZipFile(P/'Cache_Fechamento_14_Horarios_20261201.zip') as z:assert z.testzip() is None
assert (P/'Cache_Fechamento_14_Horarios_20261201.zip').stat().st_size<50*1024*1024
asset=dict(asset_id=817924543,name='14.pendencias.xlsx',release_url='https://github.com/Dhennison/PROEJTO-EA/releases/tag/dados-replay-2025-20261116',download_url='https://github.com/Dhennison/PROEJTO-EA/releases/download/dados-replay-2025-20261116/14.pendencias.xlsx',bytes=raw.stat().st_size,sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),release_digest='sha256:746fa46792749d2fe3f7c31f6cf56ec11292a582f50d1f7ffc966d774448e69f',repository_copy=str(dest.relative_to(R)))
assert asset['release_digest']=='sha256:'+asset['sha256'];(P/'ARQUIVO_RECEBIDO.json').write_text(json.dumps(asset,ensure_ascii=False,indent=2)+'\n')
manifest=dict(input=asset,user_confirmation='A aba02-04-25 corresponde a02/04/2026; nome da aba ficou com25.',configuration='CONFIGURACAO_4_NIVEIS_FECHADA.json',portfolio_summary=main,three_buys_summary=three,source_verification=json.loads((P/'VERIFICACAO.json').read_text()),raw_cache_members=meta,original_model_and_previous_results_unchanged=True,zero_pending_for_current_portfolio=True,prior_14_clock_cases_replaced_by_confirmed_decisions=True,no_retest_entry_allowed=True,research_only=True,sources=[dict(path=str(f.relative_to(R)),sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in [E/'combinacao_4_niveis_r61_venda_20261122/BASE_POTENCIAL_1121_OPERACOES.csv',E/'combinacao_4_niveis_r61_venda_20261122/RESUMO_EXTREMOS.csv',E/'modelod_espera_5min_20261122/DIAGNOSTICO_1485_ENTRADAS.csv']])
(P/'MANIFESTO.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n');print('PDF/XLSX/original/cache saved; cache bytes',(P/'Cache_Fechamento_14_Horarios_20261201.zip').stat().st_size)
