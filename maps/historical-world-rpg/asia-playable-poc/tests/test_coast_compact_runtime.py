from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src"


class CoastalCompact(unittest.TestCase):
    def setUp(self):
        self.port = [1]
        self.wallet = [120]
        self.open_ports = {1, 6, 7, 11}
        self.payments = []
        g = dict(Player=int, GetPlayerId=int, WC3Poc_LocalPort=lambda _: self.port[0],
                 WC3Poc_PoliticalTradeOpen=lambda p,port: port in self.open_ports,
                 WC3Poc_Say=lambda *_:None, WC3Poc_StoryCost=self.pay, WC3PocCouncilRounds=4)
        for name, values in dict(FactionSeat={1:1,3:6,5:7}, PoliticalOwner={1:1,6:3,7:5,11:3},
             CoastalWar={}, PoliticalPressure={}, PortRepairUntil={}, FactionRival={1:2,3:4},
             CoastSeat={}, CoastEpisode={}, CoastTurnover={}, CoastSovereignSeal={},
             OriginalSeatEpoch={}, WarEpisode={}, OfficeTurnover={},
             Allegiance={0:1,1:3,2:2}, CoastSigned={}, PortRespect={1:8,6:7,7:7},
             MarketOffer={97:2,113:3}).items():
            g["WC3Poc"+name]=defaultdict(int,values)
        for name in ("Serial","Envoy","Origin","Until","Active","Count"):
            g["WC3PocCoast"+name]=0
        run_functions(g, [(SRC/"accords.j","WC3Poc_"+name) for name in (
            "CoastMember","CoastSeatsValid","CoastLive","CoastPending","CoastOffer","CoastCommit","CoastTariff")])
        self.g=g

    def pay(self, p, gold, wood):
        if self.wallet[0] < gold:
            return False
        self.wallet[0]-=gold
        self.payments.append((p,gold,wood))
        return True

    def commit(self, port, action, serial=None):
        g=self.g
        return g["WC3Poc_CoastCommit"](0,0,port,action,g["WC3PocCoastSerial"] if serial is None else serial)

    def test_three_independent_assents_and_one_payment_only(self):
        g=self.g
        self.assertTrue(self.commit(1,1))
        self.assertFalse(self.commit(6,2))  # not there
        self.port[0]=6
        g["WC3PocMarketOffer"][97]=1
        self.assertFalse(self.commit(6,2))  # independent council refuses
        g["WC3PocMarketOffer"][97]=2
        self.assertTrue(self.commit(6,2))
        self.assertFalse(self.commit(6,2))
        self.assertFalse(g["WC3Poc_CoastLive"]())
        self.assertEqual(g["WC3Poc_CoastTariff"](0,11),0)
        self.port[0]=7
        self.wallet[0]=89
        self.assertFalse(self.commit(7,2))
        self.assertFalse(g["WC3PocCoastSigned"][5])
        self.assertEqual(self.payments,[])
        self.wallet[0]=90
        old=g["WC3PocCoastSerial"]
        self.assertTrue(self.commit(7,2))
        self.assertFalse(self.commit(7,2,old))
        self.assertTrue(g["WC3Poc_CoastLive"]())
        self.assertEqual(self.payments,[(0,90,12)])
        self.assertEqual(g["WC3Poc_CoastTariff"](0,11),1)
        self.assertEqual(g["WC3Poc_CoastTariff"](1,1),1)
        self.assertEqual(g["WC3Poc_CoastTariff"](2,11),0)
        self.open_ports.remove(11)
        self.assertEqual(g["WC3Poc_CoastTariff"](0,11),0)
        g["WC3PocCouncilRounds"]=22
        self.assertFalse(g["WC3Poc_CoastLive"]())

    def test_wrong_faction_refused_and_war_episode_or_seat_cutover_invalidates(self):
        g=self.g
        g["WC3PocAllegiance"][0]=2
        self.assertFalse(self.commit(1,1))
        g["WC3PocAllegiance"][0]=1
        self.assertTrue(self.commit(1,1))
        self.port[0]=6
        g["WC3PocWarEpisode"][5]=2
        self.assertFalse(self.commit(6,2))
        self.port[0]=1
        self.assertTrue(self.commit(1,1))
        self.port[0]=6
        self.assertTrue(self.commit(6,2))
        g["WC3PocOriginalSeatEpoch"][6]=1
        self.port[0]=7
        self.assertFalse(self.commit(7,2))
        self.assertEqual(self.payments,[])
        self.assertFalse(g["WC3Poc_CoastLive"]())
