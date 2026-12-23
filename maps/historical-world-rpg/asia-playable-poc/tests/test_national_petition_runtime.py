from collections import defaultdict
from jass_subset import run_functions
class Mem:
 def read_text(self):return J
ROOT=__import__('pathlib').Path(__file__).resolve().parents[1]
J=(ROOT/'src/nation_identity.j').read_text()+'\n'+(ROOT/'src/nation_petition.j').read_text()
m=Mem();a=lambda d=0:defaultdict(lambda:d)
g={}
for k in ('WC3PocNationCurrent','WC3PocNationImperial','WC3PocNationBusy','WC3PocNationPendingSite','WC3PocNationPendingOld','WC3PocNationPendingTarget','WC3PocOriginalDeclaredWar','WC3PocRegionKind','WC3PocRegionAuthorityCount','WC3PocRegionAuthority','WC3PocRegionSite','WC3PocNativeMarketMode','WC3PocWorldRole','WC3PocWorldPort','WC3PocCivicSelectionCount','WC3PocCivicWoodActor','WC3PocPortVisitor'):
 g[k]=a()
for k in ('WC3PocNationPendingHero','WC3PocNationPendingSeat','WC3PocRegionSite','WC3PocRegionAuthority','WC3PocWorldSite','WC3PocPortVisitor'):
 g[k]=a(None)
kaifeng=1024+36*8+4;thanglong=1024+79*8+4;port=1
u={'hero':{'owner':0,'raw':'H00U','hero':True,'x':0,'y':0,'life':100},'other':{'owner':0,'raw':'H001','hero':True,'x':0,'y':0,'life':100},'ming':{'owner':7,'raw':'h00T','x':10,'y':0,'life':100},'ming2':{'owner':7,'raw':'h00T','x':10,'y':0,'life':100},'annam':{'owner':11,'raw':'h00T','x':1000,'y':0,'life':100},'portuguese':{'owner':10,'raw':'h00T','x':2000,'y':0,'life':100},'k':{'owner':15,'raw':'nvil','x':160,'y':0,'life':100},'a':{'owner':15,'raw':'nvil','x':1000,'y':0,'life':100},'p':{'owner':15,'raw':'nvil','x':2000,'y':0,'life':100}}
def read(unit,k,default=None):return u[unit].get(k,default)
g['WC3PocRegionKind'][36]=2;g['WC3PocRegionKind'][79]=2
g['WC3PocRegionAuthorityCount'][36]=1;g['WC3PocRegionAuthorityCount'][79]=1
g['WC3PocRegionAuthority'][36*4+1]='ming';g['WC3PocRegionAuthority'][79*4+1]='annam'
g['WC3PocRegionSite'][kaifeng]='k';g['WC3PocRegionSite'][thanglong]='a'
g['WC3PocWorldCount']=1;g['WC3PocWorldRole'][port]=4;g['WC3PocWorldSite'][port]='p';g['WC3PocWorldPort'][port]=9
g['WC3PocCivicSelectionCount'][0]=1;g['WC3PocCivicWoodActor'][0]='hero'
g['WC3PocPortVisitor'][0]='oldShip'
calls=[]
alliances=defaultdict(lambda:True)
def worldactor(p,site,h):
 g['WC3PocPortVisitor'][p]=h
 return abs(read(h,'x')-read(g['WC3PocWorldSite'][site],'x'))<=160
def rr(p,i,site,h,role):return abs(read(h,'x')-read(g['WC3PocRegionSite'][site],'x'))<=160
def mutate(p,s):calls.append((p,s));g['WC3PocNationCurrent'][p]=s;return True
g.update(WC3Poc_RegionSiteRole=lambda site:4 if site in (kaifeng,thanglong) else 0,WC3Poc_RegionSiteAt=lambda c:{'k':kaifeng,'a':thanglong}.get(c,0),WC3Poc_RegionOfSite=lambda s:(s-1024)//8,WC3PocWorldCouncil=4,WC3Poc_WorldSiteAt=lambda c:1 if c=='p' else 0,WC3Poc_OriginalResidence=lambda p:'portuguese' if p==9 else None,GetUnitTypeId=lambda u: read(u,'raw'),GetWidgetLife=lambda u:read(u,'life'),GetOwningPlayer=lambda u:read(u,'owner'),GetPlayerId=int,GetPlayerController=lambda p:1,MAP_CONTROL_USER=1,GetPlayerSlotState=lambda p:1,PLAYER_SLOT_STATE_PLAYING=1,IsUnitType=lambda u,k:read(u,k,False),UNIT_TYPE_HERO='hero',WC3Poc_PortVisitorValid=lambda u:read(u,'life')>0,WC3Poc_UsesBerth=lambda u:False,WC3Poc_RegionActorReady=rr,WC3Poc_WorldActorAllowed=worldactor,WC3PocBootComplete=True,WC3Poc_NationChange=mutate,IsPlayerAlly=lambda p,n:alliances[p,n],Player=int,PLAYER_NEUTRAL_PASSIVE=15,IsUnitEnemy=lambda seat,p:not alliances[read(seat,'owner'),p],IsPlayerEnemy=lambda p,owner:not alliances[p,owner])
names=['HomeSponsor','NationSponsor','NationValid','NationMemberSlot','NationConflict','NationAllianceIntact','NationOfficeOwner','NationOfficeReady','NationNearbyOffice','NationPetitionReady','NationPetitionClear','NationPetitionPreview','NationPetitionCommit']
run_functions(g,[(m,'WC3Poc_'+n) for n in names])
def f(n,*args):return g['WC3Poc_'+n](*args)
assert f('NationOfficeOwner',kaifeng,7)=='ming'
assert not f('NationOfficeOwner',kaifeng,10)
assert f('NationOfficeReady',0,0,kaifeng,'hero',7)
g['WC3PocCivicSelectionCount'][0]=2;assert not f('NationPetitionPreview',0,0,7);g['WC3PocCivicSelectionCount'][0]=1
assert f('NationPetitionPreview',0,0,7)
# Different hero, same coordinate and owner is a stale snapshot.
g['WC3PocCivicWoodActor'][0]='other';assert not f('NationPetitionCommit',0,0);g['WC3PocCivicWoodActor'][0]='hero';assert calls==[]
assert f('NationPetitionPreview',0,0,7)
g['WC3PocRegionAuthority'][36*4+1]='ming2';assert not f('NationPetitionCommit',0,0);g['WC3PocRegionAuthority'][36*4+1]='ming';assert calls==[]
assert f('NationPetitionPreview',0,0,7)
u['ming']['owner']=10;assert not f('NationPetitionCommit',0,0);u['ming']['owner']=7;assert calls==[]
assert f('NationPetitionPreview',0,0,7)
u['hero']['x']=-1;assert not f('NationPetitionCommit',0,0);u['hero']['x']=0;assert calls==[]
assert f('NationPetitionPreview',0,0,7)
g['WC3PocOriginalDeclaredWar'][7]=True;assert not f('NationPetitionCommit',0,0);g['WC3PocOriginalDeclaredWar'][7]=False
assert f('NationPetitionPreview',0,0,7)
u['ming']['life']=0;assert not f('NationPetitionCommit',0,0);u['ming']['life']=100
assert f('NationPetitionPreview',0,0,7)
g['WC3PocNationCurrent'][0]=10;assert not f('NationPetitionCommit',0,0);g['WC3PocNationCurrent'][0]=0
assert f('NationPetitionPreview',0,0,7)
alliances[7,0]=False;assert not f('NationPetitionCommit',0,0);alliances[7,0]=True
assert f('NationPetitionPreview',0,0,7)
alliances[0,7]=False;assert not f('NationPetitionCommit',0,0);alliances[0,7]=True
assert f('NationPetitionPreview',0,0,7);assert f('NationPetitionCommit',0,0);assert calls==[(0,-1)]
assert not f('NationPetitionCommit',0,0)
u['hero']['x']=2000;assert f('NationPetitionPreview',0,0,10)
assert g['WC3PocPortVisitor'][0]=='oldShip'
assert f('NationPetitionCommit',0,0) and calls[-1]==(0,10)
assert g['WC3PocPortVisitor'][0]=='oldShip'
assert not f('NationPetitionPreview',0,0,7)
# Prevent false foreign join despite another sovereign office at same position.
u['hero']['x']=1000;assert not f('NationPetitionPreview',0,0,11)
print('Actual transformed JASS office/quote: true owner/registered offices, exact selected hero, multiple actors denied; replacement/captured seat, moved hero, war race reject before nationality change; one-shot commit and actual port visitor state restored')
