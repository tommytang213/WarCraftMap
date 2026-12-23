from collections import defaultdict
from jass_subset import run_functions
class Mem:
 def read_text(self):return J
ROOT=__import__('pathlib').Path(__file__).resolve().parents[1]
J=(ROOT/'src/nation_identity.j').read_text()+'\n'+(ROOT/'src/nation_petition.j').read_text()
m=Mem();a=lambda:defaultdict(int);g={}
for n in ('WC3PocNationCurrent','WC3PocNationTax','WC3PocNationTaxRecorded','WC3PocNationService','WC3PocNationServiceStart','WC3PocNationScoreWatermark','WC3PocNationBusy','WC3PocNationImperial','WC3PocOriginalRank','WC3PocOriginalDeclaredWar'):
 g[n]=a()
tax={};alliance=defaultdict(lambda:True);score=a();disabled=[]
g.update(GetPlayerId=int,Player=int,IMaxBJ=max,IMinBJ=min,I2S=str,GetPlayerScore=lambda p,k:score[p],PLAYER_SCORE_TOTAL=1,PLAYER_STATE_RESOURCE_GOLD=1,PLAYER_STATE_RESOURCE_LUMBER=2,SetPlayerTaxRateBJ=lambda v,r,p,n:tax.__setitem__((p,n,r),v),GetPlayerController=lambda p:1,MAP_CONTROL_USER=1,GetPlayerSlotState=lambda p:1,PLAYER_SLOT_STATE_PLAYING=1,bj_ALLIANCE_NEUTRAL=2,bj_ALLIANCE_ALLIED_VISION=3,bj_ALLIANCE_UNALLIED=0,IsPlayerAlly=lambda p,n:alliance[(p,n)],PLAYER_NEUTRAL_PASSIVE=15,DisplayTimedTextToPlayer=lambda *args:None,DisableTrigger=disabled.append)
for i in range(1,7):
 for rank in ('NANJUE','ZIJUE','BOJUE','HOUJUE','GONGJUE'):
  k=f'gg_trg_WANJIA{i}_{rank}';g[k]=k
def rel(p,n,r):
 alliance[p,n]=r==3
 if p<6:g['WC3Poc_NationManagedAlliance'](p)
g['SetPlayerAllianceStateBJ']=rel
names=['HomeSponsor','NationSponsor','NationValid','NationName','NationMemberSlot','NationTaxBase','NationRate','NationClearTax','NationTaxReduce','NationScore','NationRank','NationRememberExit','NationConflict','NationRelations','NationChange','NationDisableLegacyRank','NationAllianceIntact','NationLegacyEligible','NationManagedAlliance','NationMonitor','NationLegacyBetrayal','NationSealStart','NationSealEnd']
run_functions(g,[(m,'WC3Poc_'+n) for n in names])
def f(n,*args):return g['WC3Poc_'+n](*args)
assert [f('NationSponsor',i) for i in range(6)]==[7,7,10,10,11,11]
assert f('NationSponsor',6)==-1
g['WC3PocOriginalRank'][0]=5;score[0]=2000000
tax[0,7,1]=40
assert not f('NationChange',0,10)
assert f('NationChange',0,-1) and f('NationSponsor',0)==-1 and tax[0,7,1]==0
assert f('NationRank',0,7)==5
g['WC3PocOriginalDeclaredWar'][0*16+9]=True;assert not f('NationChange',0,10)
g['WC3PocOriginalDeclaredWar'][0*16+9]=False
assert f('NationChange',0,10) and tax[0,10,1]==30 and tax[0,9,1]==0 and alliance[0,9] and alliance[9,0] and alliance[0,10] and alliance[10,0]
assert f('NationRank',0,10)==0 and f('NationRank',0,7)==5
score[0]+=320000;assert f('NationRank',0,10)==2
assert f('NationChange',0,-1)
score[0]+=640000;assert f('NationChange',0,11) and f('NationRank',0,11)==0 and tax[0,11,1]==20
score[0]+=160000;assert f('NationRank',0,11)==1
assert f('NationChange',0,-1)
assert f('NationChange',0,10) and f('NationRank',0,10)==2
# Cannot replay score by dropping and regaining it after repeated transfer.
score[0]=2000000;assert f('NationRank',0,10)==2
assert f('NationChange',0,-1)
assert f('NationChange',0,10)
score[0]=3100000;assert f('NationRank',0,10)==2
# Actual hostile alliance change is processed after transfer, tax cleared.
rel(0,9,0);assert f('NationSponsor',0)==-1 and tax[0,10,1]==0
assert f('NationChange',0,7) and f('NationRank',0,7)==5
rel(0,7,0);assert f('NationSponsor',0)==-1 and len(disabled)==5
# Portuguese tutorial normalization: prior 30% to P10, stray P9 must close.
tax[2,10,1]=30;tax[2,9,1]=20
f('NationTaxReduce',2,10,20);assert tax[2,9,1]==0 and tax[2,10,1]==20
assert f('NationRate',2,10)==20
assert f('NationChange',2,-1);assert f('NationChange',2,10);assert tax[2,10,1]==20
assert f('NationChange',2,-1);assert f('NationChange',2,7)
rel(8,2,0);assert f('NationSponsor',2)==7
f('NationMonitor');assert f('NationSponsor',2)==-1 and tax[2,7,1]==0
assert f('NationChange',2,10)
# Seal closes current foreign affiliation, no return after sovereignty.
assert f('NationChange',2,-1);assert f('NationChange',2,7)
score[2]=640000;f('NationSealStart',2);f('NationSealEnd',2)
assert f('NationSponsor',2)==-1 and g['WC3PocNationImperial'][2] and tax[2,7,1]==0 and not f('NationChange',2,11)
print('Actual authored JASS national transitions: defaults, real tax recipients, reciprocal alliances, no false direct join, foreign career score and old history, repeat/watermark, explicit conflict, alliance watcher, legacy rank forfeiture, Portuguese normalize and imperial block PASS')

