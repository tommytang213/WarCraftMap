from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src" / "panel.j"


class StarterLedgerMenuTests(unittest.TestCase):
    def test_confirmation_survives_only_the_original_contract_generation(self):
        g,taken,buttons = {},[],[]
        for name in ("Version MenuVersion MenuActive Offer View WorldSite WorldPort").split():
            g["WC3PocLedger" + name] = defaultdict(int)
        for name in ("Button MenuHero WorldActor").split():
            g["WC3PocLedger" + name] = defaultdict(lambda:None)
        live={"hero":"captain","port":1}
        def button(*a):
            buttons.append(a)
            return len(buttons)
        def take(p,i,n):
            taken.append(("take",p,i,n))
            g["WC3PocActive"][i]=n
            g["WC3PocLedgerVersion"][i]+=1
            g["WC3PocVessel"][i]=live["hero"]
        g.update(GetPlayerId=int, GetOwningPlayer=lambda _:0, WC3PocWorldLive=True,
                 WC3PocWorldBoundSite={0:1,1:0}, WC3PocWorldPort={0:0,1:1,2:2}, WC3PocWorldRole={1:2,2:2},
                 WC3PocWorldWharf=2, WC3PocWorldBoundActor={0:"hull",1:None},
                 WC3PocWorldBoundVessel=defaultdict(lambda:None), WC3PocWorldBoundCompany=defaultdict(lambda:None),
                 WC3Poc_LocalPort=lambda _:live["port"], WC3PocLedgerMenu={0:"mine",1:"other"},WC3PocHarborPanel={0:"home",1:"other home"},
                 WC3PocTitle={n:str(n) for n in range(1,6)}, WC3PocBrief={n:"task" for n in range(1,6)},
                 WC3PocGoldPay={n:8 for n in range(1,6)},WC3PocLumberPay={n:3 for n in range(1,6)},
                 WC3PocActive=defaultdict(int), WC3PocVessel=defaultdict(lambda:None),
                 WC3PocLicense=defaultdict(int), WC3PocBonus=defaultdict(int),
                 WC3PocOriginX={0:1},WC3PocOriginY={0:2},
                 WC3Poc_Completed=lambda *_:False, WC3Poc_Remaining=lambda _:5,
                 WC3Poc_Hero=lambda _:live["hero"], WC3Poc_CrewAlive=lambda *_:True,
                 WC3Poc_Take=take, WC3Poc_State=lambda *_:True, I2S=str,
                 WC3Poc_LedgerCancel=lambda *a:taken.append(("cancel",*a)),
                 WC3Poc_Charter=lambda *a:taken.append(("permit",*a)),
                 WC3Poc_Claim=lambda *a:taken.append(("claim",*a)),
                 WC3Poc_Say=lambda *_:None, DialogClear=lambda *_:None,
                 DialogDisplay=lambda *_:None, DialogSetMessage=lambda *_:None,
                 DialogAddButton=button, GetUnitName=str,
                 PingMinimapForPlayer=lambda *a:taken.append(("pin",*a)))
        run_functions(g,[(SRC,"WC3Poc_Ledger"+n) for n in ("Add","VisitReady","Show","Action","Click")])
        show,click=g["WC3Poc_LedgerShow"],g["WC3Poc_LedgerClick"]
        b=g["WC3PocLedgerButton"]
        show(0,0,0,0)
        click(0,0,b[1])
        old=b[11]
        click(1,1,old)
        live["hero"]="different hero"
        click(0,0,old)
        self.assertEqual(taken,[])
        click(0,0,b[1])
        post=b[11]
        click(0,0,post)
        click(0,0,post)
        self.assertEqual(taken,[("take",0,0,1)])
        click(0,0,b[8])
        stale=b[11]
        g["WC3PocLedgerVersion"][0]+=2 # canceled and reaccepted same contract via shortcut
        click(0,0,stale)
        self.assertEqual(len(taken),1)
        click(0,0,b[7])
        self.assertEqual(taken[-1],("claim",0,0))
        click(0,0,b[9])
        click(0,0,b[12])
        self.assertEqual(len(taken),2)
        click(0,0,b[9])
        live["port"]=0 # Departed after the quote, no remote debit.
        click(0,0,b[11])
        self.assertEqual(len(taken),2)
        live["port"]=1
        show(0,0,0,0)
        click(0,0,b[9])
        g["WC3PocWorldBoundActor"][0]="other hull" # Rebinding same site is stale.
        click(0,0,b[11])
        self.assertEqual(len(taken),2)
        g["WC3PocWorldBoundActor"][0]="hull"
        show(0,0,0,0)
        click(0,0,b[9])
        click(0,0,b[11])
        self.assertEqual(taken[-1],("permit",0,0))
        # World-mode ledger cannot open remotely or use a non-wharf site.
        live["port"]=0
        show(0,0,0,0)
        self.assertIsNone(b[9])
        live["port"]=1
        g["WC3PocWorldRole"][1]=3
        show(0,0,0,0)
        self.assertIsNone(b[9])
