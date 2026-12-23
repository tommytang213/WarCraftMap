"""Exact native stock icon catalogue; original vector artwork is generated as BLP."""
import io
import json
from pathlib import Path
import re
from PIL import Image, ImageDraw
from art.inventory.satchel_icons import blp

ROOT=Path(__file__).resolve().parent
STD='ReplaceableTextures\\CommandButtons\\'
PRIVATE='war3mapImported\\HarborTrials\\'
BASE={
"ZQTK":"BTNSelectUnit","ZQFR":"BTNTome","ZQBU":"BTNChestOfGold","ZQSE":"BTNSell",
"ZQWH":"BTNBox","ZQFD":"BTNReturnGoods","ZQFB":"BTNChestOfGold","ZQCH":"BTNFarSight","ZQIR":"BTNBox","ZQST":"BTNTomeBrown",
"ZQHD":"BTNRepairOn","ZQYD":"BTNHumanBuild","ZQRP":"BTNRepairOn","ZQSD":"BTNCommand",
"ZQCO":"BTNTownHall","ZQDI":"BTNCommand","ZQRE":"BTNDefend","ZQOR":"BTNSteelMelee",
"ZQFA":"BTNfojiao","ZQCM":"BTNMedallionOfCourage","ZQRS":"BTNTome","ZQCP":"BTNSelectHeroOn",
"ZQMU":"BTNHire","ZQOF":"BTNBox","ZQSC":"BTNTomeBrown",
"ZQS1":"BTNDefend","ZQS2":"BTNFlare","ZQS3":"BTNAnimalWarTraining","ZQS4":"BTNRobeOfTheMagi",
"ZQS5":"BTNBox","ZQS6":"BTNHammer","ZQS7":"BTNFarSight","ZQS8":"BTNBootsOfSpeed",
"ZQS9":"BTNTome","ZQSA":"BTNReturnGoods",
"ZQM1":"BTNHumanArmorUpOne","ZQM2":"BTNHighElvenArcher","ZQM3":"BTNAnimalWarTraining",
"ZQM4":"BTNDefend","ZQM5":"BTNTrueShot","ZQM6":"BTNBootsOfSpeed","ZQM7":"BTNHammer",
"ZQM8":"BTNSpy","ZQM9":"BTNSteelMelee",
"ZQC1":"BTNTheCaptain","ZQC2":"BTNFarSight","ZQC3":"BTNHelmutPurple","ZQC4":"BTNSelectHeroOn",
"ZQF1":"BTNHumanArmorUpOne","ZQF2":"BTNBootsOfSpeed","ZQF3":"BTNHumanMissileUpOne",
"ZQF5":"BTNBox","ZQF6":"BTNScrollOfHaste",
"ZQL1":"BTNReturnGoods","ZQL2":"BTNDisenchant","ZQL3":"BTNFarSight",
"ZQL4":"BTNTome","ZQL5":"BTNTomeBrown",
"ZQL6":"BTNChestOfGold","ZQL7":"BTNFlare","ZQL8":"BTNSelectHeroOn",
"ZQV1":"BTNTownHall","ZQV2":"BTNHumanBuild","ZQV3":"BTNChestOfGold",
"ZQV4":"BTNRepairOn","ZQV5":"BTNHammer","ZQV6":"BTNBox",
"ZVU1":"BTNSelectHeroOn","ZVU2":"BTNSpiritLink","ZVU3":"BTNSelectHeroOff","ZVU4":"BTNChestOfGold",
"ZVU5":"BTNfojiao","ZVU6":"BTNDisenchant","ZVU7":"BTNBrilliance","ZVU8":"BTNCurseOff",
"ZVU9":"BTNChestOfGold","ZVUA":"BTNReturnGoods",
"ZYS1":"BTNFarSight","ZYS2":"BTNFlare","ZYS3":"BTNCrystalBall",
"ZRR1":"BTNBundleOfLumber","ZRR2":"BTNBox","ZRR3":"BTNHealingSalve","ZRR4":"BTNDefend",
}
# use a witnessed real icon rather than inventing an asset path
BASE["ZQCM"]="BTNchuanguoyuxi"
for n in range(1,9): BASE[f"ZEV{n}"]="BTNDefend"

def icon_catalog(labels, dispatches):
    result={k.encode():STD+v+".blp" for k,v in BASE.items()}
    def own(name):return PRIVATE+"native_"+name+".blp"
    for n in range(1,7):
        result[f"ZQB{n}".encode()]=own(f"bag{n}")
        result[f"ZQN{n}".encode()]=own(f"ship{n}")
        for mode in "GTWX":result[f"ZQ{mode}{n}".encode()]=own(f"good{n}")
    for entry in dispatches:
        n=entry["id"]; key="ZQK"+(str(n) if n<10 else chr(65+n-10))
        result[key.encode()]=own(f"order{n}")
    from regional_services import region_icon_entries
    result.update(region_icon_entries(PRIVATE,result))
    if set(result)!=set(labels):
        raise ValueError(f"native stock icon coverage: {set(labels)^set(result)}")
    return result

def verify_catalog(catalog, ability_profile, assets):
    for icon in catalog.values():
        if icon.startswith(STD):
            if icon.encode() not in ability_profile:raise ValueError("unwitnessed native stock icon: "+icon)
        elif icon not in assets:raise ValueError("unpacked stock icon: "+icon)

# These are new original vector drawings; supersampled for a legible native
# 64px command card. No reused proprietary bitmap or AI-invented path.
FONT={
"0":("111","101","101","101","111"),"1":("010","110","010","010","111"),
"2":("111","001","111","100","111"),"3":("111","001","111","001","111"),
"4":("101","101","111","001","001"),"5":("111","100","111","001","111"),
"6":("111","100","111","101","111"),"7":("111","001","010","010","010"),
"8":("111","101","111","101","111"),"9":("111","101","111","001","111")
}
def draw(kind,n,badge=None):
    im=Image.new("RGB",(512,512),(19,29,30)); d=ImageDraw.Draw(im)
    def rect(box,color):d.rectangle(tuple(v*4 for v in box),fill=color)
    def rounded(box,color,r=8):d.rounded_rectangle(tuple(v*4 for v in box),radius=r*4,fill=color)
    def poly(points,color):d.polygon([(x*4,y*4) for x,y in points],fill=color)
    def line(points,color,w=3):d.line([(x*4,y*4) for x,y in points],fill=color,width=w*4,joint="curve")
    def oval(box,color):d.ellipse(tuple(v*4 for v in box),fill=color)
    rounded((3,3,124,124),(145,119,73),14);rounded((6,6,121,121),(23,37,39),11);rounded((10,10,117,117),(40,64,64),9)
    oval((19,98,109,116),(22,38,39))
    if kind=="bag":
        poly([(33,24),(88,24),(79,40),(97,53),(108,103),(94,111),(31,111),(20,99),(30,54),(47,38)],(35,26,22))
        poly([(37,27),(84,27),(76,41),(94,55),(102,98),(90,106),(34,106),(25,96),(35,55),(51,41)],(154,102,61))
        poly([(38,55),(61,48),(86,56),(93,97),(81,101),(39,101),(32,91)],(190,137,79))
        line([(43,40),(77,42)],(243,206,142),5);line([(39,50),(35,92)],(102,62,39),3)
        rounded((50,62,78,86),(110,70,39),5);line([(54,69),(73,69)],(242,202,130),3)
        badge=n
    elif kind=="ship":
        hull=(145,89,48) if n in (1,3,4) else (95,78,57)
        poly([(15,80),(112,77),(99,98),(29,105)],(31,27,24))
        poly([(17,78),(109,75),(97,94),(32,100)],hull);line([(20,80),(103,77)],(226,174,97),3)
        masts=1 if n==5 else (2 if n in (1,2,4) else 3)
        for j in range(masts):
            x=(63 if masts==1 else 39+int(j*49/(masts-1)))
            top=18+abs(63-x)//6
            line([(x,top),(x,83)],(57,41,29),4)
            poly([(x-3,top+4),(x-28,top+19),(x-5,70)],(230,214,164) if n in (1,3,4) else (167,198,190))
            poly([(x+2,top+7),(x+21,top+30),(x+2,71)],(178,147,97))
        if n in (2,6):
            for x in ((40,56,72,88) if n==6 else (42,60,78)):oval((x,82,x+8,89),(20,23,24))
        if n==4:
            for x in (31,53,75):rounded((x,73,x+14,85),(121,79,42),1)
            poly([(39,27),(57,31),(39,38)],(193,72,48))
        if n==5:
            poly([(63,19),(83,25),(63,30)],(223,184,80))
        line([(16,106),(49,110),(84,106),(113,111)],(98,160,162),2)
        badge=n
    else:
        if n==1:
            poly([(38,32),(85,30),(91,50),(102,99),(85,108),(31,108),(25,95),(38,50)],(157,123,77))
            oval((42,24,86,52),(236,219,161));line([(40,48),(86,48)],(95,65,41),4)
            for x,y in [(48,34),(57,41),(68,33),(75,40),(82,34),(53,29),(66,43)]:
                oval((x,y,x+6,y+3),(255,242,196))
        elif n==2:
            oval((28,34,103,106),(82,135,160));oval((35,38,96,88),(225,237,221));oval((43,46,89,79),(63,110,149));oval((49,50,84,74),(232,238,218));line([(31,62),(40,92),(63,98),(90,91),(99,62)],(253,249,222),3)
        elif n==3:
            poly([(23,40),(84,26),(109,49),(49,101),(21,87)],(128,44,68))
            poly([(26,43),(84,30),(103,49),(45,84)],(212,93,108));line([(30,48),(49,66),(90,37)],(245,181,108),4);line([(30,58),(49,76),(97,46)],(245,181,108),3)
        elif n==4:
            poly([(20,37),(87,24),(106,38),(103,90),(43,106),(20,94)],(136,105,65))
            poly([(23,38),(85,27),(101,39),(40,57)],(223,204,150));poly([(41,57),(101,39),(101,87),(42,101)],(190,171,116))
            line([(29,48),(33,93)],(83,64,43),4);line([(83,42),(87,90)],(83,64,43),4)
        elif n==5:
            oval((25,42,104,104),(148,100,63));oval((31,35,99,70),(106,51,32))
            for k,(x,y) in enumerate([(39,50),(54,45),(67,55),(82,47),(48,62),(78,61)]):
                line([(x,y),(x+9,y-15)],(185,115,62),5);oval((x+5,y-21,x+14,y-12),(233,177,103))
            line([(31,75),(95,75)],(230,172,108),3)
        else:
            for x,y in [(20,73),(35,55),(47,38)]:
                poly([(x,y),(x+46,y-19),(x+72,y+5),(x+29,y+24)],(151,95,45))
                poly([(x+2,y),(x+46,y-17),(x+68,y+4),(x+28,y+20)],(189,128,63))
                oval((x+8,y-1,x+28,y+18),(224,175,98));oval((x+13,y+3,x+24,y+14),(134,83,45))
    if badge is not None:
        digits=str(badge);rounded((67,84,116,116),(13,21,20),5);rounded((70,87,113,113),(104,83,42),3)
        size=4 if len(digits)==2 else 5
        start=91-(len(digits)*4-1)*size//2
        for j,ch in enumerate(digits):
            for yy,row in enumerate(FONT[ch]):
                for xx,bit in enumerate(row):
                    if bit=="1":rect((start+(j*4+xx)*size,91+yy*size,start+(j*4+xx+1)*size-1,91+(yy+1)*size-1),(255,240,190))
    return im.resize((128,128),Image.Resampling.LANCZOS)

def assets_for(dispatches):
    result={}
    def put(key,im):
        data=blp(im)
        with Image.open(io.BytesIO(data)) as readback:
            if readback.size!=(128,128):raise ValueError("icon size")
            readback.load()
        result[PRIVATE+"native_"+key+".blp"]=data
    for n in range(1,7):
        put(f"bag{n}",draw("bag",n))
        put(f"ship{n}",draw("ship",n))
        put(f"good{n}",draw("good",n))
    for entry in dispatches:put(f"order{entry['id']}",draw("good",entry["good"],entry["id"]))
    from regional_services import region_icon_assets
    result.update(region_icon_assets(PRIVATE,draw,blp))
    if len(set(result.values()))!=len(result):raise ValueError("duplicate generated icon")
    return result

def dispatch_catalog():
    data=json.loads((ROOT/"scenario/dispatches.json").read_text())
    return data["dispatches"]+data["licensed"]+data["opening"]
