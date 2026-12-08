-- Server configuration. Restart the server after editing; do not reload Lua during a round.
local config = {
    enabled = true,
    -- Language of player messages (chat, ae_report): "auto" follows the game language, or force one of
    -- en ru de fr pl es pt zh zht ja ko tr. Can also be switched in game with the console command ae_language.
    language = "auto",
    -- Send Adaptive Europa Lua errors (and the in-game status report) to the author's Discord.
    -- The URL lives in Lua/ae_webhook.lua and is published with the mod. Set false to keep errors local.
    errorReports = true,
    -- Difficulty preset: "soft", "normal" or "hard". "normal" uses the numbers below as written;
    -- the other two override a few of them (see the table at the end of this file).
    preset = "normal",
    killThreshold = 5,           -- Re-evaluate after every N credited kills (minimum 1).
    resistancePerLevel = 0.10,  -- Fraction, not percent. Clamped to 0..0.15.
    maxLevels = 1,              -- Clamped to 1..3; total resistance can NEVER exceed 0.15.
    includeCrewBots = false,   -- Optional Team1 human bots; station NPCs never count.
    adaptations = {
        gunshot = true,
        explosion = true,
        burn = true,
        trauma = true
    },
    -- Species families that adapt their resistance. Vanilla variants count as their base species;
    -- husk = all husks; other = creatures added by other mods. Bosses, pets and human NPCs never count.
    species = {
        crawler = true,
        mudraptor = true,
        tigerthresher = true,
        spineling = true,
        husk = true,
        other = true
    },
    -- Behaviour is independent from the kill threshold/resistance evolution.
    crewAwareness = {
        enabled = true,
        detectionRange = 1200, -- Display units; species-specific ranges also apply.
        huntTimeout = 12,      -- Species caps 3..12s, never extends group deadline.
        huntCooldown = 20,
        targetSwitchCooldown = 8,
        minimumCommitment = 2,
        maxHuntersPerGroup = 1, -- Hard cap is always one, including nearby native packs.
        memoryEnabled = true,
        threatDecayRate = 0.12,
        debug = false
    },
    weaponAwareness = {
        enabled = true,
        threatDecayRate = 0.10,      -- Linear decay per second; threat is never persisted.
        threatMediumThreshold = 0.25,
        threatHighThreshold = 0.60,
        sectorChangeCooldown = 7,   -- Seconds; also bound by original retry/deadline limits.
        maxThreatWeight = 1.5,
        debug = false
    },
    -- Crew bots remember which rooms get breached most often (per submarine, between rounds)
    -- and keep one free bot on leak duty for the worst room. Bots with orders are never touched.
    crewBots = {
        enabled = true,
        duty = true,        -- false: only remember breaches, never give an order.
        minBreaches = 3,    -- Remembered breaches before a room gets a bot on duty.
        gunner = true,      -- A free bot mans a turret on the side that keeps getting hit.
        minAttacks = 3,     -- Remembered hits on one side before a gunner is posted.
        guard = true,       -- A free bot is ordered to fight intruders once monsters keep getting inside.
        minIntrusions = 2,  -- Remembered intrusions in one room before a guard is posted.
        callouts = true,    -- Bots call out incoming packs over the radio (with the side they come from).
        debug = false
    },
    -- Enemy submarines (pirate missions) remember on which side of your submarine their crews
    -- died and approach from a safer side; they may also wait in ambush instead of patrolling.
    -- The vanilla autopilot still does all the steering. Set enabled = false to turn it off.
    enemySubmarine = {
        enabled = true,
        approach = true,
        ambush = true,
        approachOffset = 3000,
        ambushChance = 0.5, -- Chance that an experienced enemy sub lies in wait instead of patrolling.
        debug = false
    },
    -- The director: an AI "game master" on top of the creature memory. Every part can be switched off.
    -- Cunning: behaviours the creatures learn from how your crew fights.
    -- Wits (ae_wits.lua): waiting for the moment, feigned retreat, going for the engine/reactor, species alliances.
    wits = {enabled = true, patience = true, feint = true, sabotage = true, alliance = true, sonarHold = true,
        patienceChance = 0.45, feintChance = 0.4, sabotageChance = 0.5, allianceChance = 0.5, debug = false},
    cunning = {
        enabled = true,
        turretHunt = true,     -- Creatures remember the turret that kills them most and breach the hull right next to it.
        turretKills = 3,       -- Remembered kills by one turret before they go for it.
        turretChance = 0.5,    -- Chance per creature (near the submarine) to go for that turret.
        dodge = true,          -- Species that keep dying to turret fire zigzag while under fire.
        dodgeKills = 6,        -- Turret kills of a species for full dodging (from about a third of this it starts).
        airlockAmbush = true,  -- Species that caught divers wait outside the airlock for the next one.
        diverKills = 2,        -- Divers killed by a species before it starts waiting at the airlock.
        airlockChance = 0.5,   -- Chance per creature of a learned species to take up the ambush.
        maxAmbushers = 2,      -- Creatures waiting at the airlock per round at most.
        minStage = 2,          -- Evolution stage (1..4) a species needs before it uses any of this.
        woundedReturn = true,  -- A badly wounded creature swims off, heals and comes back from the other side.
        woundedChance = 0.6,
        healSeconds = 45,
        pathAmbush = true,     -- Seasoned species (stage pathStage+) wait ahead of a moving submarine.
        pathChance = 0.4,
        pathStage = 3,
        maxPathAmbushers = 2,
        huskHunters = true,    -- Husks inside the submarine go after whoever is alone.
        hideInDark = true,     -- A dark, quiet submarine (lights off, engine idle) is hard to find: creatures lose the trail.
        hideChance = 0.75,     -- Chance a young species loses the trail (seasoned species are fooled less often).
        lostSeconds = 25,
        decoy = true,          -- In a pack, one creature draws the turrets' fire while the rest strike the other side.
        decoyChance = 0.5,
        decoyStage = 2,
        decoyPack = 3,         -- Creatures of one species near the submarine needed for a decoy.
        packRetreat = true,    -- When half the pack is dead the survivors fall back and return with reinforcements.
        regroupSeconds = 50,
        reinforcements = 2,
        smellWeakness = true,  -- A badly breached submarine or a hurt crew draws every creature nearby at once.
        weakBreaches = 5,      -- Open hull breach gaps that count as "weak" (one hole is often 1-3 gaps).
        weakHealth = 0.55,     -- Average crew health below which the crew counts as "weak".
        weakCooldown = 90,
        hotHole = true,        -- After two deaths at one breach, the pack takes another hole.
        scout = true,          -- One creature probes the hull; the pack commits only if it lives.
        rhythm = true,         -- Pull back while you weld; rush when turrets go quiet.
        focus = true,          -- The pack picks one crew member and keeps that prey.
        doors = true,          -- Boarders tear doors to flood rooms or seal exits.
        debug = false
    },
    -- Instincts: a second layer of learned behaviour (see ae_instinct.lua). Every group can be switched off.
    instinct = {
        enabled = true,
        memory = true,         -- Shared habits between species, remembered routes / outposts / repair timing, the turret that killed an alpha.
        senses = true,         -- Blood in the water, noisy work inside, searchlights, husk infection, an open airlock.
        pack = true,           -- Scouts, alpha guards, heirs, rivalry between species, scavengers, young from surviving nests.
        husks = true,          -- Husks inside: wait in dark rooms, open doors, smash lamps, mimic the dead, hunt the medic.
        world = true,          -- Cover behind rocks, cave ambushes, explosions heard from afar.
        events = true,         -- Revenge for a queen, migrations, territories, rutting season, the Ancient.
        intel = true,          -- After-action lessons, fears in the bestiary, sonar forecast.
        minStage = 2,          -- Evolution stage most instincts need.
        coverStage = 3,        -- Stage at which creatures take cover behind rocks.
        doorStage = 3,         -- Stage at which husks open doors.
        shareRate = 0.15,      -- Part of the best learner's habit other species pick up each round.
        routeMin = 1,          -- How well a route must be remembered before a pack waits on it.
        stationMin = 1,        -- How long (remembered) you must linger at an outpost before a pack waits outside.
        repairMin = 2,         -- Fights after which you repaired at once before they strike during repairs.
        bloodRange = 9000,
        noiseCooldown = 45,
        rivalryChance = 0.3,
        scoutPack = 3,
        blastRange = 12000,
        territoryRadius = 4000,
        territoryChance = 0.35,       -- Share of big predators (thresher, hammerhead, moloch) that keep to a home spot.
        territoryChaseSeconds = 60,   -- Once provoked, how long it keeps chasing after losing the submarine.
        migrationChance = 0.15,
        rutChance = 0.2,
        ancientChance = 0.05,
        ancientGeneration = 10, -- Memory generations (rounds) before the Ancient can appear.
        debug = false
    },
    -- Legends: ten more things Europa's creatures do (each can be switched off in the mod menu).
    legend = {
        enabled = true,
        crewHunt = true,       -- The pack goes for whoever killed the most of them.
        theft = true,          -- Small creatures drag away loose items and bodies outside the submarine.
        corpseScent = true,    -- Piles of dead creatures by the hull draw a big predator.
        night = true,          -- "The dark hour": more creatures, and they do not back off.
        crewRank = true,       -- How the creatures rate the crew; a higher rank means fiercer creatures.
        playDead = true,       -- A badly hurt creature drifts like a corpse and strikes when someone comes close.
        younglings = true,     -- Adults bring their young; young that survive make the species smarter.
        hitchhiker = true,     -- A creature clings to the hull and lets go at the next outpost.
        memorial = true,       -- Where an alpha died, the pack comes back bigger and angrier.
        hunger = true,         -- Few losses last round: starving and reckless. Many: wary and cunning.
        minStage = 2,
        huntKills = 3,         -- Kills a crew member needs before the pack hunts them.
        corpses = 4,           -- Dead creatures by the hull that draw a predator...
        corpseSeconds = 60,    -- ...if they lie there this long.
        nightChance = 0.2,
        nightSeconds = 150,
        playDeadChance = 0.5,
        youngChance = 0.3,
        hitchChance = 0.25,
        hungryBelow = 3,       -- Kills of a species last round below this: it is hungry.
        carefulAbove = 10,     -- At or above this: it is careful.
        debug = false
    },
    -- Mind of Europa: creatures that learn weapons, pick the weakest, plug the airlock and wake up as one.
    mind = {
        enabled = true,
        weaponLearn = true,    -- A species that keeps taking one kind of hand weapon shies away from whoever holds it.
        weakTarget = true,     -- A creature fighting a diver switches to the weakest crew member nearby.
        gateSiege = true,      -- Two creatures plug the airlock exit while the pack tears at the hull.
        awakening = true,      -- After enough kills the creatures act as one: these tricks work more often.
        minStage = 2,
        weaponHits = 10,       -- Hits by hand before a species dreads a weapon kind...
        weaponShare = 0.6,     -- ...and this share of all hits must be of that kind.
        weakChance = 0.5,
        weakBelow = 0.7,       -- Only crew members below this health share count as weak.
        siegeChance = 0.4,
        siegeSeconds = 40,
        awakeScore = 60,       -- Kills (alphas count five) that wake the mind.
        debug = false
    },
    -- The Echosnare: an eel-like hunter that fakes crew voices on the radio and sonar warnings,
    -- and is drawn to an active sonar ping. For now it looks like a pale, smaller tiger thresher.
    -- Influence map: how strongly the mind of Europa holds each region (see ae_influence.lua).
    influence = {enabled = true, debug = false},
    -- The Jammer (Глушитель): a sucker-ray that clings to the hull and blinds the sonar (ae_jammer.lua).
    jammer = {enabled = true, chance = 0.25, minDelaySeconds = 120, maxDelaySeconds = 360,
        packOnJam = true, packSize = 3, blockTurrets = true, debug = false},
    -- Raiders (Рейдеры): a hidden pirate mission on some routes; they sneak up, clamp on and board (ae_raiders.lua).
    -- chance: per route leaving an outpost; boarders: how many come in; triggerDistance: how close you must come
    -- (stopTriggerDistance: or this close while you stand still).
    -- Enemy crews fight back instead of dying to pressure when their ship floods (ae_repulse.lua).
    -- nuclear: one nuclearshell in an enemy railgun loader. Off by default; Hard/Nightmare turn it on.
    repulse = {enabled = true, boarders = 3, divers = false, nuclear = false, debug = false},
    raiders = {enabled = true, chance = 0.3, boarders = 3, minDelaySeconds = 45,
        triggerDistance = 12000, stopTriggerDistance = 25000, debug = false},
    echo = {
        enabled = true,
        chance = 0.3,                -- Chance per round (outside outposts) that one shows up.
        minDelaySeconds = 90,        -- It arrives between these two times after the round starts.
        maxDelaySeconds = 240,
        fakeRadio = true,            -- "Help, I'm stuck at the airlock!" in a crewmate's voice.
        fakeSonar = true,            -- A sonar warning from one side, the strike from the other.
        sonarHunt = true,            -- An active sonar ping draws it straight to the submarine.
        trickCooldownSeconds = 70,
        lureSeconds = 35,            -- How long it waits at the airlock after a fake call.
        debug = false
    },
    -- Noise buoy (ae_lure): throw it into open water, away from the hull. Nearby smart creatures
    -- swim to the noise for a few seconds. See ae_lure.lua.
    lure = {
        enabled = true,
        seconds = 22,          -- How long one buoy keeps calling.
        range = 7500,          -- Creatures farther than this ignore it.
        maxCreatures = 8,      -- How many it can pull at once (the nearest).
        minFromHull = 900,     -- Closer than this past the hull, and it does not pull anyone.
        debug = false
    },
    -- Rescue: the captain bot brings the submarine to a diver.
    rescue = {
        enabled = true,
        beacon = true,         -- Hold the Signal Beacon in your hands outside: the submarine comes to you.
        autoRescue = true,     -- A player far outside who runs low on oxygen or health is picked up.
        farAway = 2000,        -- Distance from the hull that counts as "far" for the auto-rescue.
        lowOxygen = 35,
        lowHealth = 0.35,
        arriveDistance = 350,
        giveUpSeconds = 70,    -- No progress for this long: the captain asks the diver to swim over.
        debug = false
    },
    -- Bestiary: players type !bestiary (or !бестиарий, !ae) in chat to see what the creatures know about them.
    bestiary = {
        enabled = true,
        roundHint = true,      -- Remind players of the command at the start of each round.
        debug = false
    },
    director = {
        enabled = true,
        waves = true,          -- Sends a pack of the most evolved species when the crew is comfortable.
        maxWaves = 3,          -- Extra packs per round at most.
        calmSeconds = 150,     -- Quiet time (no creatures nearby) before the director sends a pack.
        warmupSeconds = 90,    -- Nothing extra in the first seconds of a round.
        maxPackSize = 5,
        greatHunt = true,      -- A stage IV species on a vendetta gathers a large, announced wave.
        huntSize = 6,
        huntReward = 1000,     -- Campaign marks for repelling a Great Hunt (0 = off).
        mutations = true,      -- Stage III+ species sometimes appear as the game's stronger variants.
        mutationChance = 0.25,
        ecosystem = true,      -- Heavily culled species thin out in that biome; predators move in.
        cullThreshold = 15,    -- Remembered kills of a species in one biome before it thins out.
        replaceChance = 0.35,
        maxReplacements = 6,   -- Natural spawns replaced (mutation/ecosystem) per round at most.
        -- Creature attacks at outposts:
        --   "off"    - peace while docked at an outpost and in outpost levels (default);
        --   "docked" - packs may come while you are docked at the start of a normal level;
        --   "all"    - no peace anywhere, outpost levels included (hardcore).
        outpostAttacks = "off",
        queen = true,          -- After several repelled Great Hunts the species sends its queen (a boss with an escort).
        queenAfter = 2,        -- Repelled Great Hunts of one species before its queen can come.
        queenChance = 0.5,     -- Chance per round once the queen is ready.
        queenReward = 3000,    -- Campaign marks for killing a queen (0 = off). Killing her resets the species' evolution.
        queenEscort = 3,
        trophies = true,       -- Killed alphas and queens leave a trophy item that sells well at outposts.
        nests = true,          -- An experienced species lays a nest of eggs: leave it and the species grows stronger.
        nestChance = 0.5,      -- Chance per round (a minute in, away from outposts).
        nestEggs = 3,
        debug = false
    },
    evolution = {
        enabled = true,
        step = 0.015,       -- Each confirmed observation; first two per metric are neutral.
        roundCap = 0.08,    -- Max absolute learning per species/metric/round (hard max is 0.08).
        decay = 0.90,       -- Multiply deviation from neutral after each completed round.
        saveInterval = 120, -- Seconds, only when dirty. Round end also saves.
        serverId = "",     -- Empty: server port. Set unique ID for servers sharing files/port.
        sandboxKey = "",   -- Empty: Sandbox is round-only. Explicit test namespace if needed.
        slowdown = 20,      -- Learning slows as a metric gains samples (half speed at ~23). 0 = off.
        playerProfiles = true, -- Remember (as an anonymous hash) which crew members kill the most.
        resistanceCarry = 0.5, -- Share of last round's kill statistics kept for resistance. 0 = round-only.
        crewScaling = true, -- Few players: creatures learn slower (1 player x0.6); big crews: faster (up to x1.3).
        chatSummary = true, -- Short chat message at round start: what the creatures remember.
        roundRecap = true,  -- Short chat message at round end: kills, alpha, how the creatures changed.
        milestones = true,  -- Chat announcement when a species reaches a new evolution stage.
        notesDecay = 0.97,  -- Remembered hull breaches / enemy-sub losses fade this much per round (1 = never).
        debug = false
    },
    tactics = {
        enabled = true,
        variation = true, -- One bounded tactical choice per encounter; never reroll every frame.
        revenge = true,   -- Pack reacts when a member is killed: bold species rush, scared ones back off.
        learnedFlee = true, -- Frightened species flee earlier, confident ones fight longer (max 25% health).
        silentHunt = true,  -- Frightened species hold still while the sonar pings and strike when it stops.
        silentHuntSeconds = 15, -- Longest wait before they attack anyway (5..60).
        antiIdle = true,        -- Watchdog: a smart creature near the submarine that has done nothing for a while attacks.
        antiIdleSeconds = 12,   -- Seconds without moving or attacking before it is sent in (6..60).
        antiIdleRadius = 4000,  -- Only creatures this close to the hull are watched.
        alpha = true,       -- Wounded survivors return as a named pack alpha (tougher, leads its pack).
        alphaChance = 0.35, -- Chance per round that a remembered alpha shows up (0..1).
        engineNoise = true, -- Crews that keep running at full speed get packs following the engines.
        lightLearning = true, -- Species that keep dying in your searchlights learn to steer around them.
        vendetta = true,    -- Heavy losses in one round: the species declares a hunt next round (no fleeing, avenges kills).
        vendettaKills = 8,  -- Kills of one species in one round that trigger a vendetta (3..50).
        alphaGrudge = true, -- An alpha remembers the player who wounded it and hunts them next time.
        alphaReward = 500,  -- Campaign bounty (marks) for killing an alpha; 0 = off.
        stalkDivers = true, -- Frightened species creep up behind a lone diver instead of charging.
        -- husk = all husks; other = creatures from other mods (vanilla bosses and passive creatures stay vanilla).
        species = { crawler=true, mudraptor=true, tigerthresher=true,
            spineling=true, hammerhead=true, moloch=true, husk=true, other=true },
        retreat = true,
        flank = true,
        bottomAttack = true, -- Prefer a clear bottom approach; false disables bottom launches.
        squads = true,
        ambush = true,       -- Brief wait only behind cover from the last known attacker.
        diversion = true,    -- Temporary Distractor role in crawler/mudraptor groups of 3+.
        weakPoints = true,   -- Inspect only a nearby wall hit by a sight ray; no whole-sub scan.
        hitWindow = 2.5,
        hitsToReact = 2,
        heavyHitFraction = 0.12,
        retreatHealthFraction = 0.45,
        retreatSeconds = 2.5,
        retreatDistance = 500, -- World display units (about 5 m).
        flankMargin = 250,
        squadRadius = 1400,
        maxSquad = 4,
        rallySeconds = 1.25,
        maxManeuverSeconds = 22,
        ambushSeconds = 2,
        diversionDelay = 0.8,
        maxReplans = 2,       -- New hits/obstacles cannot cause an endless route search.
        cooldownSeconds = 16,
        memorySeconds = 25,
        maxActive = 12,
        debug = false -- Phase messages only; no per-frame spam.
    }
}

-- Presets only change the listed values; every hard safety cap in the code still applies
-- (resistance can never exceed 15%, learning per round stays capped, and so on).
local presets = {
    soft = {
        resistancePerLevel = 0.05,
        evolution = { step = 0.010, roundCap = 0.04, resistanceCarry = 0.25 },
        tactics = { maxSquad = 3, cooldownSeconds = 22 },
        crewAwareness = { huntCooldown = 30 }
    },
    hard = {
        resistancePerLevel = 0.15,
        evolution = { step = 0.020, roundCap = 0.08, decay = 0.95, resistanceCarry = 0.75 },
        tactics = { maxSquad = 5, cooldownSeconds = 12 },
        crewAwareness = { huntCooldown = 15 }
    }
}
local chosen = presets[type(config.preset) == "string" and string.lower(config.preset) or "normal"]
if chosen then
    for key, value in pairs(chosen) do
        if type(value) == "table" then
            if type(config[key]) == "table" then
                for inner, v in pairs(value) do config[key][inner] = v end
            end
        else
            config[key] = value
        end
    end
end
return config
