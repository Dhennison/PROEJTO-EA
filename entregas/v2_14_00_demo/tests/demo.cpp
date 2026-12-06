#include <algorithm>
int checks213=0,failures213=0;
void Check213(bool ok,string text){checks213++;if(!ok)failures213++;Print(ok?"PASS_213;":"FAIL_213;",text);}
long Day213(){return MDCivilMidnight2026(20261104);}
long Begin213(){return Day213()+9*3600000;}
void WriteB3213(string text){std::ofstream out(full("ajuste_b3.txt"));out<<text;}
string B3213(){return "DataFonte=2026-11-03\nDataOperacional=2026-11-04\nFonte=BVBG.187.01\nStatus=OK\nQuantidadeContratos=1\nContrato.WINZ26.Ajuste=210000\nContrato.WINZ26.AjusteAnterior=210000\n";}
void EmptyBook213(){
 mock_book=MDOpSnapshot{};mock_book.book.complete=true;mock_book.book.connected=true;mock_book.book.hedge=true;
 mock_book.book.account_key=MDAccount213();mock_book.book.server_key=MDServer213();mock_book.execution_prices_known=true;
}
void Reset213(){
 if(lock615!=INVALID_HANDLE)OnDeinit(1);
 // A test fixture starts with a clean account journal; production code never removes these files.
 std::filesystem::remove_all("/tmp/md615k_host");std::filesystem::create_directories("/tmp/md615k_host");
 fatal=false;owns615=false;report_error=false;stream_started615=false;stream_failed615=false;stream_reported615=-1;last_status="";stream_retries615=0;
 mock_freeze21305=0;mock_terminal_state21305=-1;mock_profit21305.clear();mock_reason21305.clear();mock_cost_error21305=false;
 mock_tester210=false;mock_optimization210=false;mock_mode213=ACCOUNT_TRADE_MODE_DEMO;mock_login210=444;mock_server210="BROKER-DEMO";
 mock_hedge210=true;mock_currency211="BRL";mock_connected=true;mock_terminal_algo213=true;mock_ea_algo213=true;mock_account_trade213=true;mock_account_ea213=true;
 mock_unstable=false;mock_tick_error=false;mock_partial210=false;mock_stopped210=false;mock_price_error=false;mock_margin_ok=true;mock_free_margin=100000000;
 mock_custom213=false;mock_flip_on_symbol213=false;mock_description_failure213=false;mock_description213="IBOVESPA MINI(WINZ26)";
 mock_session_begin213=9*3600;mock_session_end213=18*3600+55*60;mock_session_available213=true;
 mock_calls=0;mock_send_calls210=0;mock_send210=nullptr;mock_requests210.clear();mock_expiration_modes211=SYMBOL_EXPIRATION_DAY;
 ExecutarNaDemo=true;Instancia=1;VolumePorNivel=1;IntervaloSegundos=2;
 demo_bound_account213=0;demo_bound_server213="";
 mock_utc=Begin213()+10800000+45000;mock_mono=10000;opening208.symbol="";mock_broker_fresh=true;
 mock_ticks={{Begin213()+1000,210000,8}};mock_all_ticks=mock_ticks;mock_rates.clear();
 long prior=MDCivilMidnight2026(20261103)/1000;
 mock_daily_rates210={{MDCivilMidnight2026(20261030)/1000,210000,211000,209000,210000},
  {prior,210000,211000,209000,210000},{Day213()/1000,210000,999999,1,888888}};
 for(int k=0;k<MDOP_LEVELS;k++)pending_trail_started[k]=false;
 for(int p=0;p<MDOP_POSITIONS;p++)position_trail_started[p]=false;
 EmptyBook213();WriteB3213(B3213());
}
void Timer213(){OnTimer();advance(2000);}
void Bootstrap213(){Timer213();Timer213();Timer213();}
bool Prepared213(const MqlTradeRequest &r){
 string text;MDOpState disk;
 if(!MDOpReadFile(ledger_path,text)||!MDOpReplay(text,operational.scope,Instancia,disk))return false;
 for(int k=0;k<disk.nlevels;k++){
  if(r.action==TRADE_ACTION_PENDING&&disk.levels[k].entry.phase==2&&MDOpComment(disk.levels[k])==r.comment)return true;
  if(r.action==TRADE_ACTION_REMOVE&&disk.levels[k].cancellation.phase==2&&disk.levels[k].order==(long)r.order)return true;
 }
 for(int p=0;p<disk.npositions;p++){
  if(r.action==TRADE_ACTION_SLTP&&disk.positions[p].protect.phase==2&&disk.positions[p].ticket==(long)r.position)return true;
  if(r.action==TRADE_ACTION_DEAL&&disk.positions[p].close.phase==2&&disk.positions[p].ticket==(long)r.position)return true;
 }
 return false;
}
void Accept213(bool &prepared){
 mock_send210=[&prepared](const MqlTradeRequest &r,MqlTradeResult &v){
  prepared=prepared&&Prepared213(r);int k=mock_book.book.orders++;long ticket=1000+k;
  MDRawOrder69 o;o.order.ticket=ticket;o.order.magic=r.magic;o.order.symbol=r.symbol;o.order.buy=r.type==ORDER_TYPE_BUY_LIMIT;
  o.order.state=0;o.order.initial_volume=r.volume;o.order.remaining=r.volume;o.setup_msc=(long)TimeCurrent()*1000;o.entry_limit=true;
  mock_book.book.o[k]=o;mock_book.orders[k].price=r.price;mock_book.orders[k].sl=r.sl;mock_book.orders[k].tp=r.tp;
  mock_book.orders[k].position_id=0;mock_book.orders[k].comment=r.comment;v.retcode=10008;v.order=ticket;return true;
 };
}
void Seed213(){
 MDOpState seed;MDOpFrame f;OPFilled(seed,mock_book,f);seed.scope=Scope615();
 mock_book.book.account_key=MDAccount213();mock_book.book.server_key=MDServer213();
 long shift=Begin213()-100000;
 for(int k=0;k<seed.nlevels;k++){
  seed.levels[k].date=20261104;seed.levels[k].key=202611040+k;seed.levels[k].cutoff_utc=Day213()+75600000;
  seed.levels[k].open_server+=shift;if(seed.levels[k].accepted_server>0)seed.levels[k].accepted_server+=shift;
  if(seed.levels[k].touch_server>0)seed.levels[k].touch_server+=shift;
  if(seed.levels[k].entry.started>0)seed.levels[k].entry.started+=shift+10800000;
  if(seed.levels[k].entry.completed>0)seed.levels[k].entry.completed+=shift+10800000;
 }
 for(int p=0;p<seed.npositions;p++)seed.positions[p].first_server+=shift;
 for(int o=0;o<mock_book.book.orders;o++)mock_book.book.o[o].setup_msc+=shift;
 mock_book.orders[0].comment=MDOpComment(seed.levels[0]);
 for(int d=0;d<mock_book.book.deals;d++){mock_book.book.d[d].msc+=shift;mock_book.deal_price[d]=seed.levels[0].prices.entry_tick;}
 for(int k=0;k<seed.nlevels;k++){
  seed.levels[k].deal_receipts="";
  for(int d=0;d<mock_book.book.deals;d++)if(mock_book.book.d[d].order==seed.levels[k].order)
   seed.levels[k].deal_receipts+=MDOpDealReceipt(mock_book.book.d[d],true,mock_book.deal_price[d]);
 }
 long now=Begin213()+62000;mock_mono+=now-(long)TimeCurrent()*1000;mock_utc=now+10800000;
 mock_book.server_msc=now;seed.watermark=now+10800000-1000;
 mock_ticks={{Begin213(),209500,8},{Begin213()+60000,207375,8},{Begin213()+61000,207400,8}};
 for(auto &q:mock_ticks){q.bid=q.last-5;q.ask=q.last;}
 mock_all_ticks=mock_ticks;
 Check213(Commit(seed,"SYNTHETIC_OWNED_POSITIONS"),"proven two-position fixture committed to demo ledger");
 mock_description_failure213=true;
 for(int i=0;i<3;i++){string why;MDOpClockRead(opclock,operational.watermark,why);advance(2000);}
}

// API mocks only: no broker login, no native MetaEditor compilation.
void Market214(long elapsed,long opening_offset=1000,long touch_at=-1,int touch_level=0,double opening_price=210000) {
 long opening=Begin213()+opening_offset;
 mock_daily_rates210.back().open=opening_price;
 mock_ticks.clear();mock_rates.clear();
 long end=opening+elapsed;
 for(long t=opening;t<=end;t+=1000)mock_ticks.push_back({t,opening_price,8});
 if(touch_at>=0) {
  MDInputs v;v.high_prev=211000;v.low_prev=209000;v.close_prev=210000;v.open_today=opening_price;v.adjustment=210000;MDDay d;MDCalculate(v,d);
  mock_ticks.push_back({opening+touch_at,(d.levels[touch_level].buy?5*MathFloor(d.levels[touch_level].entry/5):5*MathFloor(d.levels[touch_level].entry/5+1)),8});
  std::stable_sort(mock_ticks.begin(),mock_ticks.end(),[](const MqlTick&a,const MqlTick&b){return a.time_msc<b.time_msc;});
 }
 mock_all_ticks=mock_ticks;
 for(auto t:mock_ticks) {
  long minute=t.time_msc/60000*60;
  if(mock_rates.empty()||mock_rates.back().time!=minute)mock_rates.push_back({minute,t.last,t.last,t.last,t.last});
  else {auto &b=mock_rates.back();b.high=std::max(b.high,t.last);b.low=std::min(b.low,t.last);b.close=t.last;}
 }
 long new_utc=end+10800000;
 mock_mono+=new_utc-mock_utc;mock_utc=new_utc;
}
int Entries214(){int n=0;for(auto r:mock_requests210)if(r.action==TRADE_ACTION_PENDING)n++;return n;}
int EntriesLevel214(int id){int n=0;for(auto r:mock_requests210)if(r.action==TRADE_ACTION_PENDING&&r.magic==(ulong)MDMagic67(1,id))n++;return n;}
void Pump214(int n=6){for(int i=0;i<n;i++)Timer213();}
bool Replay214(){MDOpState s;return MDOpReplay(ledger,Scope615(),1,s)&&MDOpEncode(s)==MDOpEncode(operational);}
int main(){
 std::cout.setf(std::ios::unitbuf);
 MDInputs v;v.high_prev=211000;v.low_prev=209000;v.close_prev=210000;v.open_today=210000;v.adjustment=210000;
 MDDay day;Check213(MDCalculate(v,day),"214 calculation accepts original OHLC adjustment and opening");
 Check213(day.pp==210000&&day.s200==208000&&day.r200==212000,"214 original pivot and extremes preserved");
 Check213(day.levels[MD_S236].entry==209528&&day.levels[MD_S236].sl==209328&&day.levels[MD_S236].tp==210028,"214 S23 exact mathematical entry200stop500target");
 Check213(day.levels[MD_S382].sl==209036&&day.levels[MD_S382].tp==210236,"214 S38 stop200 target1000");
 Check213(day.levels[MD_S618].sl==208664&&day.levels[MD_S618].tp==day.s50,"214 S61 stop100 target original S50");
 Check213(day.levels[MD_R618].sl==211611&&day.levels[MD_R618].tp==210236,"214 R61 sell stop375 target1000");
 Check213(day.levels[MD_S236].entry_tick==209530&&day.levels[MD_S382].entry_tick==209235&&day.levels[MD_S618].entry_tick==208765,"214 each price independently rounds to5 points");
 Check213(!day.levels[MD_S50].valid_open&&!day.levels[MD_R382].valid_open,"214 legacy S50 R38 disabled as entries");
 MDVisualPlan plan;MDVisualBuild(day,plan);
 Check213(plan.lines[6].visible&&!plan.lines[3].visible&&plan.lines[8].visible&&plan.lines[8].reference,"214 S23 drawn R38 hidden S50 drawn as reference");
 v.adjustment=day.s200;MDCalculate(v,day);Check213(day.block_buy&&day.levels[5].geometry_blocked,"214 equality at S200 still blocks every buy");
 v.adjustment=day.r200;MDCalculate(v,day);Check213(day.block_sell&&day.levels[4].geometry_blocked,"214 equality at R200 still blocks sale");
 v.adjustment=210000;v.open_today=207000;MDCalculate(v,day);Check213(!day.levels[5].valid_open,"214 opening below S23 still invalidates buy");
 v.open_today=210000;MDCalculate(v,day);
 long open=Begin213()+198148;
 Check213(!MDRelease214(0,open,open+299999)&&!MDRelease214(0,open,open+300000)&&MDRelease214(0,open,open+300001),"214 activation boundary scanned inclusively before order");
 Check213(MDRelease214(5,open,open+1)&&MDRelease214(4,open,open+1)&&!MDRelease214(1,open,open+999999),"214 S23 R61 immediate while old entry remains disabled");
 for(int id=0;id<MD_LEVEL_SLOTS;id++)Check213(MDLevelMagic67(MDMagic67(1,id),1)==id,"214 six distinct persistent magic IDs roundtrip id"+IntegerToString(id));
 for(long delta: {299999L,300000L}){
  MDLifecycle life;MDLifeStart(life,day.levels[0],210000,open);MDLifeTick(life,209235,open+delta);
  Check213(life.tape.touched&&life.opportunity.consumed&&!MDLifeCanSubmit(life,true),"214 touch before or exactly release consumes without retest");
 }
 Reset213();mock_mode213=ACCOUNT_TRADE_MODE_REAL;Check213(OnInit()==INIT_PARAMETERS_INCORRECT&&mock_send_calls210==0,"214 real account blocked");
 Reset213();mock_hedge210=false;Check213(OnInit()==INIT_PARAMETERS_INCORRECT,"214 netting blocked");
 Reset213();mock_currency211="USD";Check213(OnInit()==INIT_PARAMETERS_INCORRECT,"214 nonBRL blocked");
 Reset213();mock_tester210=true;Check213(OnInit()==INIT_PARAMETERS_INCORRECT,"214 tester context not demo broker");
 Reset213();bool prepared=true;Accept213(prepared);Check213(OnInit()==INIT_SUCCEEDED,"214 new demo initializes");Bootstrap213();
 Check213(Entries214()==2&&EntriesLevel214(5)==1&&EntriesLevel214(4)==1&&prepared,"214 before5min only S23 and R61 send limit orders after durable prepare");
 Check213(EntriesLevel214(0)==0&&EntriesLevel214(2)==0&&EntriesLevel214(1)==0&&EntriesLevel214(3)==0,"214 delayed and disabled levels send nothing early");
 Check213(operational.nlevels==6&&Replay214(),"214 six durable slots with four active levels roundtrip ledger");
 int sends=Entries214();string persisted=ledger_path;OnDeinit(1);Check213(OnInit()==INIT_SUCCEEDED&&ledger_path==persisted,"214 restart keeps original context lock and ledger path");Bootstrap213();
 Check213(Entries214()==sends&&EntriesLevel214(0)==0,"214 early restart neither duplicates nor releases delay");
 Market214(310000);Pump214();
 Check213(Entries214()==4&&EntriesLevel214(0)==1&&EntriesLevel214(2)==1,"214 after full five elapsed minutes both untouched delayed levels submit");
 bool fixed=true;for(auto r:mock_requests210)if(r.action==TRADE_ACTION_PENDING){int id=MDLevelMagic67(r.magic,1);fixed=fixed&&r.price==day.levels[id].entry_tick&&r.sl==day.levels[id].sl_tick&&r.tp==day.levels[id].tp_tick&&r.volume==1;}
 Check213(fixed,"214 all four broker requests carry approved fixed SLTP limit price and volume");
 Check213(Replay214(),"214 delayed acceptances persist in same journal");
 OnDeinit(1);Check213(OnInit()==INIT_SUCCEEDED,"214 late restart recovers current strategy");Pump214();Check213(Entries214()==4,"214 late restart cannot create reentry or duplicate");
 string body=MDReportBody21305(operational,mock_book,20261104);
 Check213(StringFind(body,";S23.6;")>=0&&StringFind(body,";S50;")<0&&StringFind(body,";R38.2;")<0,"214 current points CSV has four levels plus total excluding legacy entries");
 Check213(MDOpReadFile("MDD21400_PONTOS_"+Scope615()+"_20261104.csv",body),"214 new report prefix preserves original daily reports");
 OnDeinit(1);
 // Late opening03:18.148 with a touch at09:08:18.148: consumed, never released.
 Reset213();prepared=true;Accept213(prepared);Market214(310000,198148,300000,0);Check213(OnInit()==INIT_SUCCEEDED,"214 exact-boundary late-opening fixture starts");Pump214(10);
 int k=MDOpFindLevel(operational,20261104,0);
 Check213(k>=0&&operational.levels[k].consumed&&operational.levels[k].touch_server==Begin213()+498148,"214 actual opening milliseconds anchor inclusive touch consumption");
 Check213(EntriesLevel214(0)==0&&EntriesLevel214(2)==1,"214 one consumed buy does not block untouched S61");
 OnDeinit(1);OnInit();Pump214(6);Check213(EntriesLevel214(0)==0&&Replay214(),"214 consumed first touch survives restart with no retest");OnDeinit(1);
 // Same opening but first touch only after activation still means missed touch
 // if attaching late: EA must not create a retrospective fill.
 Reset213();prepared=true;Accept213(prepared);Market214(310000,198148,300432,2);OnInit();Pump214(10);
 Check213(EntriesLevel214(2)==0,"214 late attachment after first touch does not invent historical order");OnDeinit(1);
 Reset213();prepared=true;Accept213(prepared);Market214(299000,198148);OnInit();Pump214(6);
 // Timers progressed12seconds; this fixture crosses release. Test pure frame below for exact ms.
 MDOpLevel l=operational.levels[MDOpFindLevel(operational,20261104,0)];
 Check213(!MDOpEntryPolicy214(l,l.open_server+300000)&&MDOpEntryPolicy214(l,l.open_server+300001),"214 operational gate rechecks exact absolute release");
 MDOpState candidate=operational;candidate.levels[0].fingerprint="LEGACY";
 Check213(!MDOpEntryPolicy214(candidate.levels[0],l.open_server+999999),"214 old strategy journal can only be managed never resubmitted");OnDeinit(1);
 // Legacy groups coexist with new groups without remapping old S50 to S23.
 MDOpState history;MDOpInit(history,MDContext612(444,"BROKER-DEMO",1),1);string why;
 MDOpAddDay(history,20261103,"WINZ26","LEGACY",day,Begin213()-86400000,Begin213()+10800000,1,why);history.nlevels=5;
 MDOpState decoded;Check213(MDOpDecode(MDOpEncode(history),history.scope,1,decoded),"214 legacy five-slot snapshot remains readable");
 Check213(MDOpAddDay(history,20261104,"WINZ26",MD_STRATEGY214+string("CURRENT"),day,Begin213(),Begin213()+75600000,1,why)&&history.nlevels==11,"214 next day adds S23 ID5 without reusing S50 ID1");
 Check213(MDOpDecode(MDOpEncode(history),history.scope,1,decoded),"214 mixed5and6slot complete days roundtrip");
 history.nlevels=10;Check213(!MDOpDecode(MDOpEncode(history),history.scope,1,decoded),"214 incomplete new six-slot day rejected");
 Reset213();prepared=true;Accept213(prepared);OnInit();Bootstrap213();
 // Same-day legacy frozen identity produces conflict rather than price overwrite.
 MDOpState old=operational;for(int j=0;j<old.nlevels;j++)old.levels[j].fingerprint="LEGACY";string frozen=MDOpEncode(old);
 Check213(!MDOpAddDay(old,20261104,"WINZ26",DataIdentity(obs615.data),obs615.control.day,obs615.data.open_msc,operational.levels[0].cutoff_utc,1,why)&&why=="FROZEN_DATA_CHANGED"&&old.levels[0].prices.entry==operational.levels[0].prices.entry,"214 same-day strategy change refuses reinterpretation and preserves frozen prices");
 // Cutoff via timer still works while disconnected; no new order.
 int before=Entries214();Market214(9*3600000);mock_connected=false;Pump214(2);
 bool cut=true;for(int j=0;j<operational.nlevels;j++)cut=cut&&operational.levels[j].cutoff;
 Check213(cut&&Entries214()==before,"214 disconnected18h timer consumes all levels and blocks entry");OnDeinit(1);
 Reset213();ExecutarNaDemo=false;OnInit();Market214(310000);Pump214(6);Check213(mock_send_calls210==0,"214 observation mode remains send-free");OnDeinit(1);
 Reset213();mock_terminal_algo213=false;OnInit();Market214(310000);Pump214(6);Check213(mock_send_calls210==0,"214 AlgoTrading permission remains enforced");OnDeinit(1);

 // Filled S23 ID5: independent native ownership, partial6+4, SLTP and exits.
 Reset213();VolumePorNivel=10;prepared=true;Accept213(prepared);OnInit();Bootstrap213();
 int owner=MDOpFindLevel(operational,20261104,MD_S236);MDOpLevel filled=operational.levels[owner];
 int oi=-1;for(int j=0;j<mock_book.book.orders;j++)if(mock_book.book.o[j].order.ticket==filled.order)oi=j;
 Check213(owner>=0&&oi>=0&&filled.prices.buy,"214 S23 has independent owned buy order ID5");
 mock_book.book.o[oi].order.remaining=4;
 MDDeal68 deal;deal.ticket=9901;deal.order=filled.order;deal.position=9902;deal.magic=MDMagic67(1,5);deal.msc=filled.accepted_server+1000;deal.entry=0;deal.buy=true;deal.volume=6;deal.symbol=filled.symbol;
 mock_book.book.d[0]=deal;mock_book.book.deals=1;mock_book.deal_price[0]=filled.prices.entry_tick;
 MDPosition68 position;position.ticket=9903;position.identifier=9902;position.magic=deal.magic;position.symbol=filled.symbol;position.buy=true;position.volume=6;
 mock_book.book.p[0]=position;mock_book.book.positions=1;mock_book.sl[0]=0;mock_book.tp[0]=0;
 MDOpFrame frame;long server=filled.accepted_server+10000;mock_book.server_msc=server;
 MDOpFrameReset(frame,server+10800000,server,true,true);frame.stable=true;frame.pending_history[owner]=true;frame.position_history[0]=true;
 MDOpState partial;Check213(MDOpCycle(operational,mock_book,frame,partial,why)&&partial.npositions==1&&partial.positions[0].owner==owner&&partial.positions[0].volume==6,"214 S23 partial fill6 recognized with4remaining under same origin");
 Check213(partial.positions[0].protect.phase==1&&!partial.levels[owner].cancel,"214 partial preserves pending remainder and schedules protection");
 opclock.server=server;opclock.utc=server+10800000;MqlTradeRequest request;
 Check213(MDDemoRequest213(partial,owner,0,2,request,why)&&request.action==TRADE_ACTION_SLTP&&request.position==9903&&request.sl==filled.prices.sl_tick&&request.tp==filled.prices.tp_tick,"214 S23 position receives fixed200/500 protection by ticket");
 Check213(MDDemoRequest213(partial,owner,0,4,request,why)&&request.type==ORDER_TYPE_SELL&&request.volume==6&&request.position==9903,"214 S23 exit sells actual filled volume rather than wrong buy direction");
 frame.position_boundary[0]=true;MDOpState stop;
 Check213(MDOpCycle(partial,mock_book,frame,stop,why)&&stop.positions[0].closing&&stop.levels[owner].cancel&&stop.levels[owner].consumed&&stop.levels[owner].cancellation.phase==1,"214 S23 boundary cancels4remaining and closes6filled without reentry");
 Check213(MDOpDecode(MDOpEncode(stop),stop.scope,1,decoded),"214 S23 partial and protection state survives persistence roundtrip");
 MDOpFrameReset(frame,filled.cutoff_utc,filled.cutoff_utc-10800000,true,false);MDOpState cutposition;
 Check213(MDOpCycle(partial,mock_book,frame,cutposition,why)&&cutposition.positions[0].closing&&cutposition.levels[owner].cutoff&&cutposition.levels[owner].cancel,"214 cutoff while disconnected still schedules position exit and pending removal");
 MDOpState oldpositions=partial;for(int j=0;j<oldpositions.nlevels;j++)oldpositions.levels[j].fingerprint="LEGACY";
 MDOpFrameReset(frame,server+10800000,server,true,true);frame.stable=true;frame.pending_history[owner]=true;frame.position_history[0]=true;
 Check213(MDOpCycle(oldpositions,mock_book,frame,stop,why)&&stop.positions[0].protect.phase==1,"214 managing owned historical positions does not require new strategy entry permission");
 OnDeinit(1);

 MDOpState arch;MDOpInit(arch,MDContext612(444,"BROKER-DEMO",1),1);
 MDOpAddDay(arch,20261104,"WINZ26",MD_STRATEGY214+string("ARCHIVE"),day,Begin213(),Begin213()+75600000,1,why);
 for(int j=0;j<arch.nlevels;j++){arch.levels[j].cutoff=true;arch.levels[j].consumed=true;}
 arch.watermark=Begin213()+75600000;arch.revision=1;
 Check213(MDArchiveEligible21305(arch,20261104),"214 complete six-slot terminal session eligible to archive");
 string archive_ledger=MDOpRecord("",arch,"TEST_ARCHIVE_BASE");MDOpState archived=arch;
 MDArchiveClear21305(archived,20261104);archived.revision++;
 archive_ledger=MDOpRecord(archive_ledger,archived,"ARCHIVE21305_20261104");
 Check213(MDOpReplay(archive_ledger,arch.scope,1,decoded)&&decoded.nlevels==0,"214 six-slot archive replays with immutable previous revision intact");
 arch.levels[5].entry.phase=2;arch.levels[5].entry.serial=1;arch.levels[5].entry.started=arch.watermark;
 Check213(!MDArchiveEligible21305(arch,20261104),"214 uncertain S23 order prevents archival just like existing levels");
 Reset213();prepared=true;Accept213(prepared);OnInit();Bootstrap213();Market214(310000);mock_tick_error=true;Pump214(5);
 Check213(EntriesLevel214(0)==0&&EntriesLevel214(2)==0,"214 missing tick coverage never releases delayed orders merely because five minutes elapsed");OnDeinit(1);

 // User requested explicit checks: the opening is final for the entire day,
 // and a five-minute delay never turns an invalid opening into a valid one.
 struct OpeningCase214 {double opening;bool s23,s38,s61,r61;};
 OpeningCase214 cases[]={{209000,false,true,true,true},{208000,false,false,true,true},{206000,false,false,false,true},{214000,true,true,true,false}};
 for(auto c:cases){
  v.open_today=c.opening;MDCalculate(v,day);
  Check213(day.levels[5].valid_open==c.s23&&day.levels[0].valid_open==c.s38&&day.levels[2].valid_open==c.s61&&day.levels[4].valid_open==c.r61,"214 per-level opening validity at"+DoubleToString(c.opening,0));
  Reset213();prepared=true;Accept213(prepared);Market214(310000,1000,-1,0,c.opening);OnInit();Pump214(8);
  bool expected[]={c.s38,false,c.s61,false,c.r61,c.s23};
  for(int id: {0,2,4,5})if(!expected[id]){
   int owner=MDOpFindLevel(operational,20261104,id);
   Check213(owner>=0&&!operational.levels[owner].prices.valid_open&&EntriesLevel214(id)==0,"214 invalid opening forbids order after5min id"+IntegerToString(id)+" open"+DoubleToString(c.opening,0));
  }
  // Price subsequently returns above supports / below resistance. This must
  // not change the frozen opening and cannot rehabilitate an invalid level.
  long now=mock_ticks.back().time_msc+1000;mock_ticks.push_back({now,210000,8});mock_all_ticks=mock_ticks;
  OnDeinit(1);OnInit();Pump214(4);
  bool no_revival=true;for(int id: {0,2,4,5})if(!expected[id])no_revival=no_revival&&EntriesLevel214(id)==0;
  Check213(no_revival,"214 price return and restart never revive invalid opening"+DoubleToString(c.opening,0));OnDeinit(1);
 }
 Check213(MDOpenValid(true,100,100)&&MDOpenValid(false,100,100),"214 opening equality is not invalidation by strict side rule");
 MDTap equal;MDStartTape(equal,100,100,Begin213());Check213(equal.touched&&equal.first_msc==Begin213(),"214 opening exactly on level consumes as first touch despite side validity");

 Check213(MDWINExpiryCheck2026("WING27",20261217,20270217,why),"214 December rollover accepts registered WING27 with matching broker expiry");
 Check213(!MDWINExpiryCheck2026("WING27",20261217,20270218,why)&&why=="VENCIMENTO_BROKER_DIVERGENTE","214 WING27 expiry mismatch remains blocked");
 Check213(!MDWINExpiryCheck2026("WINZ26",20261217,20261216,why)&&why=="CONTRATO_VENCIDO","214 expired WINZ26 cannot continue after December16");
 Check213(!MDWINExpiryCheck2026("WING27",20270104,20270217,why),"214 registering next contract does not authorize uncatalogued2027 sessions");
 Print("DEMO_21400;Checks=",checks213,";Failures=",failures213,";API_MOCK_NOT_NATIVE_MT5");return failures213?1:0;
}
