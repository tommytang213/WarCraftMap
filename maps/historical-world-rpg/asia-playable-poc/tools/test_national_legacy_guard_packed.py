from pathlib import Path
import sys
from build import MpqReader
PACKED=MpqReader(Path(sys.argv[1])).read('war3map.j').decode()
from collections import defaultdict
from jass_subset import run_functions
class Mem:
 def read_text(self):return PACKED
m=Mem();a=lambda:defaultdict(int)
g={}
for k in ('WC3PocNationCurrent','WC3PocNationBusy','WC3PocNationTax','WC3PocNationTaxRecorded'):g[k]=a()
allies=defaultdict(lambda:True);taxcalls=[]
g.update(GetPlayerId=int,Player=int,PLAYER_NEUTRAL_PASSIVE=15,IsPlayerAlly=lambda p,n:allies[p,n],IsPlayerEnemy=lambda p,n:False,SetPlayerTaxRateBJ=lambda *args:taxcalls.append(args),PLAYER_STATE_RESOURCE_GOLD=1,PLAYER_STATE_RESOURCE_LUMBER=2,GetTriggerUnit=lambda:'hero',GetOwningPlayer=lambda h:0,GetUnitTypeId=lambda h:'H00U',YDWEGetItemOfTypeFromUnitBJNull=lambda u,k:k,GetItemTypeId=lambda i:i)
names=['HomeSponsor','NationSponsor','NationValid','NationMemberSlot','NationTaxBase','NationClearTax','NationAllianceIntact','NationLegacyEligible','NationTaxReduce']
run_functions(g,[(m,'WC3Poc_'+n) for n in names]+[(m,'Trig_WANJIA1_NANJUEConditions'),(m,'Trig_C_XINSHOURENWU1SConditions')])
rank=g['Trig_WANJIA1_NANJUEConditions'];tutorial=g['Trig_C_XINSHOURENWU1SConditions'];tax=g['WC3Poc_NationTaxReduce']
# Simulate inbound break from original Ming's allied component. Outbound
# remains live; no managed monitor has fired yet.
allies[8,0]=False
assert rank() and tutorial()
tax(0,7,30)
assert taxcalls[-1]==(30,1,0,7)
taxcalls.clear();g['WC3PocNationTaxRecorded'][7]=False;g['WC3PocNationTax'][7]=0
g['WC3PocNationCurrent'][0]=7
assert not rank() and not tutorial()
tax(0,7,30)
assert not taxcalls and not g['WC3PocNationTaxRecorded'][7] and g['WC3PocNationTax'][7]==0
# Initial membership and rank guards untouched; returned-home can lawfully
# resume only after reciprocal component is restored, no timer delay.
allies[8,0]=True
assert rank() and tutorial()
g['WC3PocNationBusy'][0]=True
assert not rank() and not tutorial();tax(0,7,30);assert not taxcalls
g['WC3PocNationBusy'][0]=False
tax(0,7,30);assert taxcalls[-1]==(30,1,0,7)
g['WC3PocNationCurrent'][0]=10;taxcalls.clear()
assert not rank() and not tutorial();tax(0,7,30);assert not taxcalls
print('Exact actual integrated JASS legacy rank + tutorial condition + tax mutation: inbound break before monitor denied, initial untouched, restored alliance eligible, busy/foreign denied')
