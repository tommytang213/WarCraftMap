    constant integer WC3PocWorldQuest = 1
    constant integer WC3PocWorldWharf = 2
    constant integer WC3PocWorldYard = 3
    constant integer WC3PocWorldCouncil = 4
    constant integer WC3PocWorldSchool = 5
    constant integer WC3PocWorldMuster = 6
    integer WC3PocWorldExpected = 0
    integer WC3PocWorldCount = 0
    integer WC3PocWorldFallbackSites = 0
    hashtable WC3PocWorldObject = null
    boolean WC3PocWorldLive = false
    integer array WC3PocWorldSkin
    integer array WC3PocWorldNpcSkin
    unit array WC3PocWorldSite
    integer array WC3PocWorldPort
    integer array WC3PocWorldRole
    string array WC3PocWorldName
    unit array WC3PocWorldBoundCompany
    unit array WC3PocWorldBoundVessel
    unit array WC3PocWorldSelectedShip
    unit array WC3PocWorldSelectedHero
    dialog array WC3PocWorldContextPage
    integer array WC3PocWorldContextSite
    unit array WC3PocWorldContextActor
    unit array WC3PocWorldContextYardHull
    integer array WC3PocWorldContextYardSite
    button array WC3PocWorldContextAction
    framehandle WC3PocWorldPrompt = null
    unit array WC3PocWorldPromptActor
    unit array WC3PocWorldPromptBankVisitor
    unit array WC3PocWorldPromptMarketVisitor
    unit array WC3PocWorldSelectedMarketVisitor
    boolean WC3PocWorldMarketInspect = false
    integer array WC3PocWorldPromptKind
    integer array WC3PocWorldBoundSite
    unit array WC3PocWorldBoundActor
    integer array WC3PocWorldLastLocation
    integer array WC3PocWorldLastRole
    string array WC3PocWorldLastContact
    trigger WC3PocWorldRouteHook = null
    player WC3PocWorldDispatchPlayer = null
    button WC3PocWorldDispatchButton = null
    boolean WC3PocWorldLandmarkArt = false
    effect array WC3PocWorldLandmark
    unit array WC3PocOriginalYard
    constant integer WC3PocWorldOutfitter = 7
    unit array WC3PocStarterHull
    boolean array WC3PocStarterLeadSeen
    unit array WC3PocStarterCaptain
    boolean array WC3PocStarterCaptainLeadSeen
