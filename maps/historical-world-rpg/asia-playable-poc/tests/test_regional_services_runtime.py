from collections import defaultdict
from pathlib import Path
from jass_subset import run_functions
class Mem:
 def read_text(self): return J
ROOT=Path(__file__).resolve().parents[1]
J=(ROOT/'src/regional_services.j').read_text()+'\n'+(ROOT/'src/regional_bridge.j').read_text()
mem=Mem()
g={}
def arr(x=0): return defaultdict(lambda:x)
for n in ['WC3PocMerchantScore','WC3PocMerchantProfit','WC3PocWarehouseGood','WC3PocWarehouseBasis','WC3PocWarehouseOrigin','WC3PocWarehouseCount','WC3PocRegionKind','WC3PocRegionProfile','WC3PocRegionStock','WC3PocRegionRestockRound','WC3PocRegionTreasury','WC3PocRegionQuoteSite','WC3PocRegionQuoteGood','WC3PocRegionQuotePrice','WC3PocRegionQuoteAction','WC3PocRegionQuoteLot','WC3PocRegionBusy','WC3PocRegionAuthorityCount']:g[n]=arr()
for n in ['WC3PocRegionQuoteActor','WC3PocSatchelHero','WC3PocRegionAuthority']:g[n]=arr(None)
for n in ['WC3PocRegionName','WC3PocGoodName']:g[n]=arr("name")
g.update(WC3PocMerchantRoutes={},IMinBJ=min,WC3PocRegionLots={},WC3PocCouncilRounds=0,ModuloInteger=lambda a,b:a%b,IMaxBJ=max,LoadInteger=lambda h,r,k:h.get((r,k),0),SaveInteger=lambda h,r,k,v:h.__setitem__((r,k),v),WC3Poc_RegionActorReady=lambda p,i,s,u,r: p==i and u[0]==p and s%8==r,I2S=str,WC3Poc_Say=lambda *a:None,GetPlayerId=int,GetUnitTypeId=lambda u:1,GetWidgetLife=lambda u:life[u],IsUnitEnemy=lambda u,p:owner[u]!=p,PLAYER_STATE_RESOURCE_GOLD=0,GetPlayerState=lambda p,k:gold[p],WC3Poc_StoryCost=lambda p,price,_:cost(p,price))
gold=arr(1000);owner={'seat':0};life={'seat':100}
g.update(WC3Poc_WorldSiteAt=lambda c:{'dep':1,'pick':2}.get(c,0),WC3PocBootComplete=True,WC3PocWorldLive=True,WC3PocNativeServiceEnabled={1:True,2:True},WC3PocWorldRole={1:4,2:4},WC3PocWorldWharf=4,WC3PocNativeMarketMode={1:2,2:-2},IsUnitType=lambda h,t:True,UNIT_TYPE_HERO=1,WC3Poc_UsesBerth=lambda h:False,GetOwningPlayer=lambda h:h[0],WC3PocWorldPort={1:1,2:1},GetPlayerController=lambda p:1,MAP_CONTROL_USER=1,GetPlayerSlotState=lambda p:1,PLAYER_SLOT_STATE_PLAYING=1,WC3PocRegionBootBatch=68,WC3PocRegionBatchCount=68,WC3PocCivicSelectionCount={0:1,1:1},WC3PocCivicWoodActor={0:(0,'h'),1:(1,'h')},WC3PocUiPage=arr(None),WC3Poc_WorldActorAllowed=lambda p,s,h:True,WC3Poc_WarehouseAccess=lambda p,i,r:True,WC3PocPortName=arr("Port"))
def cost(p,price):
 if gold[p]<price:return False
 gold[p]-=price
 return True
names=['RegionOfSite','RegionSiteRole','RegionTradeOpen','RegionLandRow','RegionWarehouseRow','RegionLotGood','RegionLotFind','RegionLotWrite','RegionLotMove','RegionProducer','RegionPrice','RegionRestock','RegionClearQuote','RegionTradeRecord','RegionMarket','RegionStorage','RegionCouncilDonate','RegionLegacyPort','RegionSeaOrigin','RegionLandOrigin','RegionBridge']
run_functions(g,[(mem,'WC3Poc_'+n) for n in names]+[((ROOT/'src/satchel_custody.j'),'WC3Poc_SatchelIndexForHero'),((ROOT/'src/warehouse.j'),'WC3Poc_WarehouseRow'),((ROOT/'src/warehouse.j'),'WC3Poc_WarehouseRemove')])
def f(n,*a):return g['WC3Poc_'+n](*a)
for r in range(1,97):
 for i in range(12):
  row=f('RegionWarehouseRow',i,r)
  for slot in range(8):
   f('RegionLotWrite',row,slot,1,100+r, r)
assert len(g['WC3PocRegionLots'])==12*96*8*3
assert len({f('RegionWarehouseRow',i,r) for r in range(1,97) for i in range(12)})==1152
assert not ({f('RegionWarehouseRow',i,r) for r in range(1,97) for i in range(12)}&{f('RegionLandRow',r) for r in range(1,337)})
for r in range(1,97):
 for i in range(12):
  assert f('RegionLotGood',f('RegionWarehouseRow',i,r),7)==1
g['WC3PocRegionLots'].clear()
r=96;hero=(0,'h'); other=(1,'h');market=1024+r*8+2;warehouse=market+1;council=market+2;stock=r*8+1
g['WC3PocRegionKind'][r]=2;g['WC3PocRegionProfile'][r]=1;g['WC3PocRegionStock'][stock]=8
assert not f('RegionStorage',0,0,warehouse,hero,1,False)
assert f('SatchelIndexForHero',0,hero,False)==0
assert f('RegionMarket',0,0,market,hero,1,True)
assert gold[0]==1000 and g['WC3PocRegionStock'][stock]==8
assert f('RegionMarket',0,0,market,hero,1,True)
after=gold[0];assert after<1000 and g['WC3PocRegionStock'][stock]==7
assert f('RegionStorage',0,0,warehouse,hero,1,True)
assert not f('RegionStorage',1,1,warehouse,other,1,False)
assert f('RegionStorage',0,0,warehouse,hero,1,False)
assert f('RegionMarket',0,0,market,hero,1,False)
assert gold[0]==after
assert f('RegionMarket',0,0,market,hero,1,False)
assert after<gold[0]<1000 and g['WC3PocRegionStock'][stock]==8
assert not f('RegionMarket',0,0,market,hero,1,False)
assert f('RegionCouncilDonate',0,0,council,hero)
prev=gold[0];assert f('RegionCouncilDonate',0,0,council,hero)
assert gold[0]==prev-10 and g['WC3PocRegionTreasury'][r]==10
g['WC3PocCouncilRounds']=4;g['WC3PocRegionStock'][stock]=5
f('RegionRestock',r);assert g['WC3PocRegionStock'][stock]==6
f('RegionRestock',r);assert g['WC3PocRegionStock'][stock]==6
g['WC3PocRegionAuthorityCount'][r]=1;g['WC3PocRegionAuthority'][r*4+1]='seat'
assert f('RegionTradeOpen',0,r) and not f('RegionTradeOpen',1,r)
owner['seat']=1;assert not f('RegionTradeOpen',0,r) and f('RegionTradeOpen',1,r)
life['seat']=0;assert not f('RegionTradeOpen',1,r)
print('actual JASS subset: 9216 populated warehouse lot slots, separate hero rows, ownership, quote/stock/payout, private transfers, treasury/restock and seat changes PASS')
# Shared coastal ledger transfer: exact original basis+origin to a real warehouse.
r=96
g['WC3PocRegionKind'][r]=2
assert f('RegionSeaOrigin',r)==196 and f('RegionLandOrigin',196)==r
assert f('RegionSeaOrigin',34)==1 and f('RegionLandOrigin',1)==34
lr=f('RegionLandRow',f('SatchelIndexForHero',0,hero,False))
f('RegionLotWrite',lr,0,2,40,r)
assert f('RegionBridge','dep',hero,2,True)
assert f('RegionLotGood',lr,0)==0
sr=f('WarehouseRow',0,1)
assert g['WC3PocWarehouseCount'][sr]==1
assert g['WC3PocWarehouseOrigin'][sr*8]==196 and g['WC3PocWarehouseBasis'][sr*8]==40
assert not f('RegionBridge','dep',hero,2,True)
assert not f('RegionBridge','pick',other,2,False)
assert not f('RegionBridge','dep',hero,2,False)
assert f('RegionBridge','pick',hero,2,False)
assert g['WC3PocWarehouseCount'][sr]==0 and f('RegionLotGood',lr,0)==2
assert g['WC3PocRegionLots'][(lr,1)]==40 and g['WC3PocRegionLots'][(lr,2)]==r
assert not f('RegionBridge','pick',hero,2,False)
prev=g['WC3PocMerchantScore'][0]
f('RegionTradeRecord',0,0,95,2,10,96,30)
assert g['WC3PocMerchantScore'][0]>prev
assert g['WC3PocMerchantRoutes'][(0,-(96*1024+95*8+2))]==1
assert not any(k[1]>=0 for k in g['WC3PocMerchantRoutes'])
print('actual source intermodal shared warehouse roundtrip + cross-owner and wrong-role rejection, exact basis+origin, no duplication, same standing PASS')

