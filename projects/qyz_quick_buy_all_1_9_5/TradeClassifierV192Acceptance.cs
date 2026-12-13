using System;
using System.Collections.Generic;
using QuickBuyAllMod;
using QYZ.QuickBuyAll.V192;
using QYZ.QuickBuyAll.V16;

internal static class TradeClassifierV192Acceptance
{
    private static int passed;
    private static int failed;

    private static TradeItemDescriptor D(
        string id,
        string text = null,
        string[] tags = null,
        int stack = 1,
        bool recipe = false,
        bool modded = false,
        string[] components = null,
        bool hideInMenus = false,
        bool dangerous = false,
        bool canBuy = true,
        string[] unlockRecipeIds = null,
        string[] trainingSkillIds = null)
    {
        return new TradeItemDescriptor
        {
            ItemId = id,
            SearchText = text ?? id,
            Tags = new HashSet<string>(tags ?? Array.Empty<string>(), StringComparer.OrdinalIgnoreCase),
            ComponentNames = new HashSet<string>(components ?? Array.Empty<string>(), StringComparer.OrdinalIgnoreCase),
            MaxStackSize = stack,
            RecipeBacked = recipe,
            UnlockRecipeIds = new HashSet<string>(unlockRecipeIds ?? Array.Empty<string>(), StringComparer.OrdinalIgnoreCase),
            TrainingSkillIds = new HashSet<string>(trainingSkillIds ?? Array.Empty<string>(), StringComparer.OrdinalIgnoreCase),
            IsModded = modded,
            HideInMenus = hideInMenus,
            IsDangerous = dangerous,
            CanBeBoughtSomewhere = canBuy
        };
    }

    private static void Check(string name, bool condition)
    {
        if (condition)
        {
            passed++;
            Console.WriteLine("PASS " + name);
        }
        else
        {
            failed++;
            Console.WriteLine("FAIL " + name);
        }
    }

    public static int Main()
    {
        var morphine = TradeItemClassifier.ClassifyDescriptor(D("morphine"));
        Check("morphine adaptive medical",
            morphine.Disposition == TradeDisposition.AdaptiveConsumable &&
            morphine.BaseTarget == 24 &&
            morphine.DemandFamily == "medical:analgesic" &&
            !morphine.AutoSellCandidate);

        var familyMedical = TradeItemClassifier.ClassifyDescriptor(D("mod_saline", tags: new[] { "medical", "chemical" }));
        Check("medical family uses stable therapeutic semantics",
            familyMedical.DemandFamily == "medical:bloodloss");

        var radiationMedical = TradeItemClassifier.ClassifyDescriptor(
            D("antirad", tags: new[] { "medical", "chem" }));
        Check("radiation medicine shares radiation family",
            radiationMedical.DemandFamily == "medical:radiation");

        var stimulantMedical = TradeItemClassifier.ClassifyDescriptor(
            D("adrenaline", tags: new[] { "medical", "chem" }));
        Check("stimulant medicine shares stimulant family",
            stimulantMedical.DemandFamily == "medical:stimulant");

        var antidoteMedical = TradeItemClassifier.ClassifyDescriptor(
            D("calyxanide", tags: new[] { "medical", "chem" }));
        Check("husk antidote shares antidote family",
            antidoteMedical.DemandFamily == "medical:antidote");

        var ammo = TradeItemClassifier.ClassifyDescriptor(D("coilgunammobox"));
        Check("ammo adaptive",
            ammo.Disposition == TradeDisposition.AdaptiveConsumable &&
            ammo.SupplyKind.ToString() == "Ammo" &&
            ammo.BaseTarget == 16);

        var ea45 = TradeItemClassifier.ClassifyDescriptor(
            D("scp_45mag", tags: new[] { "smallitem", "45pistolammo", "ehaammo", "handheldammo", "4510mag" }));
        Check("EA 45 magazine keeps exact 45 ammo family",
            ea45.Disposition == TradeDisposition.AdaptiveConsumable &&
            ea45.SupplyKind.ToString() == "Ammo" &&
            ea45.AmmoFamily == "45");

        var ea9mm = TradeItemClassifier.ClassifyDescriptor(
            D("scp_9mmsmgmag", tags: new[] { "smallitem", "9mmammo", "ehaammo", "handheldammo", "9mmsmgmag" }));
        Check("EA 9mm SMG magazine keeps exact 9mm ammo family",
            ea9mm.Disposition == TradeDisposition.AdaptiveConsumable &&
            ea9mm.SupplyKind.ToString() == "Ammo" &&
            ea9mm.AmmoFamily == "9mm");

        var iron = TradeItemClassifier.ClassifyDescriptor(D("iron"));
        Check("bulk material target",
            iron.Disposition == TradeDisposition.AdaptiveConsumable &&
            iron.BaseTarget == 32);

        var wire = TradeItemClassifier.ClassifyDescriptor(D("bluewire"));
        Check("utility wire keeps static target but cannot learn consumption",
            wire.Disposition == TradeDisposition.AdaptiveConsumable &&
            wire.SupplyKind.ToString() == "Utility" &&
            wire.BaseTarget == 0 &&
            !wire.AdaptiveConsumptionLearningEnabled);

        var waterDetector = TradeItemClassifier.ClassifyDescriptor(D("waterdetector"));
        Check("utility detector cannot learn consumption",
            waterDetector.Disposition == TradeDisposition.AdaptiveConsumable &&
            waterDetector.SupplyKind.ToString() == "Utility" &&
            !waterDetector.AdaptiveConsumptionLearningEnabled);

        Check("bulk material remains learnable",
            iron.AdaptiveConsumptionLearningEnabled);
        Check("medical remains learnable",
            morphine.AdaptiveConsumptionLearningEnabled);
        Check("ammo remains learnable",
            ammo.AdaptiveConsumptionLearningEnabled);

        var wrench = TradeItemClassifier.ClassifyDescriptor(D("wrench"));
        Check("wrench durable repair",
            wrench.Disposition == TradeDisposition.DurablePortfolio &&
            wrench.DurableFamily == "repair_tool" &&
            wrench.AutoSellCandidate);

        var oxygen = TradeItemClassifier.ClassifyDescriptor(D("oxygentank"));
        Check("oxygen tank durable coverage",
            oxygen.Disposition == TradeDisposition.DurablePortfolio &&
            oxygen.DurableFamily == "oxygen_tank" &&
            oxygen.BaseTarget == 0);

        var mission = TradeItemClassifier.ClassifyDescriptor(D("missionartifact"));
        Check("mission protected",
            mission.Disposition == TradeDisposition.ProtectedHold &&
            mission.BaseTarget == 0 &&
            !mission.AutoSellCandidate);

        var unknownMod = TradeItemClassifier.ClassifyDescriptor(
            D("xyz_quantum_widget", modded: true));
        Check("unknown mod explicit hold",
            unknownMod.Disposition == TradeDisposition.ProtectedHold &&
            unknownMod.BaseTarget == 0 &&
            unknownMod.Reason == "explicit-hold-unknown-modded-trade-item" &&
            !unknownMod.AutoSellCandidate);

        var recipeResource = TradeItemClassifier.ClassifyDescriptor(
            D("xyz_crystal", stack: 8, recipe: true, modded: true));
        Check("unknown recipe-backed stackable managed",
            recipeResource.Disposition == TradeDisposition.AdaptiveConsumable &&
            recipeResource.BaseTarget == 8);

        var unknownVanilla = TradeItemClassifier.ClassifyDescriptor(D("odddecorativewidget"));
        Check("unknown vanilla explicit hold",
            unknownVanilla.Disposition == TradeDisposition.ProtectedHold &&
            unknownVanilla.BaseTarget == 0);

        var idcard = TradeItemClassifier.ClassifyDescriptor(D("idcard"));
        Check("idcard protected",
            idcard.Disposition == TradeDisposition.ProtectedHold);

        var rifle = TradeItemClassifier.ClassifyDescriptor(D("assaultrifle"));
        Check("rifle durable ranged",
            rifle.Disposition == TradeDisposition.DurablePortfolio &&
            rifle.DurableFamily == "weapon" &&
            rifle.CapabilityTags.Contains("ranged"));

        var rifleBlueprint = TradeItemClassifier.ClassifyDescriptor(
            D("assaultrifleblueprint", components: new[] { "Holdable" }, unlockRecipeIds: new[] { "assaultrifle" }));
        Check("permanent rifle blueprint is recipe unlock and protected from selling",
            rifleBlueprint.Disposition == TradeDisposition.DurablePortfolio &&
            rifleBlueprint.SupplyKind.ToString() == "Tool" &&
            rifleBlueprint.DurableFamily == "recipe_unlock" &&
            rifleBlueprint.BaseTarget == 0 &&
            rifleBlueprint.Reason == "runtime-recipe-unlock-blueprint" &&
            rifleBlueprint.CapabilityTags.Contains("recipe_unlock") &&
            !rifleBlueprint.AutoSellCandidate);

        var itemCatalogBlueprint = TradeItemClassifier.ClassifyDescriptor(
            D("blueprint_battery", components: new[] { "Holdable" }));
        Check("itemcatalog blueprint without unlock ids stays hold",
            itemCatalogBlueprint.Disposition == TradeDisposition.ProtectedHold &&
            itemCatalogBlueprint.Reason == "explicit-hold-blueprint-or-unlock");

        var alienBlueprint = TradeItemClassifier.ClassifyDescriptor(
            D("alienblueprint", components: new[] { "Holdable" }));
        Check("raw alien blueprint without unlock ids stays hold",
            alienBlueprint.Disposition == TradeDisposition.ProtectedHold &&
            alienBlueprint.Reason == "explicit-hold-blueprint-or-unlock");

        Check("unlock gating detects any locked recipe",
            TradeItemClassifier.HasLockedRecipe(
                new[] { "already_unlocked", "still_locked" },
                id => id == "already_unlocked"));
        Check("unlock gating closes when all recipes are unlocked",
            !TradeItemClassifier.HasLockedRecipe(
                new[] { "one", "two" },
                id => true));

        var grenade = TradeItemClassifier.ClassifyDescriptor(D("fraggrenade"));
        Check("grenade consumable ammo",
            grenade.Disposition == TradeDisposition.AdaptiveConsumable &&
            grenade.SupplyKind.ToString() == "Ammo");

        var medicalClothes = TradeItemClassifier.ClassifyDescriptor(D("medicalofficerclothes"));
        Check("medical clothes not consumable",
            medicalClothes.Disposition == TradeDisposition.DurablePortfolio &&
            medicalClothes.DurableFamily == "personal_gear");

        var taggedWeapon = TradeItemClassifier.ClassifyDescriptor(
            D("mod_item_1", tags: new[] { "weapon", "rangedweapon" }, modded: true));
        Check("mod weapon tags durable",
            taggedWeapon.Disposition == TradeDisposition.DurablePortfolio &&
            taggedWeapon.AutoSellCandidate);

        var taggedMaterial = TradeItemClassifier.ClassifyDescriptor(
            D("mod_item_2", tags: new[] { "material" }, stack: 16, modded: true));
        Check("mod material tags adaptive",
            taggedMaterial.Disposition == TradeDisposition.AdaptiveConsumable &&
            taggedMaterial.SupplyKind.ToString() == "Material");

        var submissionBaton = TradeItemClassifier.ClassifyDescriptor(
            D("scp_submissionbaton", tags: new[] { "weapon", "mountableweapon", "stunner" }, modded: true));
        Check("submission baton not false mission hold",
            submissionBaton.Disposition == TradeDisposition.DurablePortfolio &&
            submissionBaton.DurableFamily == "weapon");

        var exosuit = TradeItemClassifier.ClassifyDescriptor(
            D("mcfe_exosuit_black", tags: new[] { "deepdiving", "diving", "human" }, modded: true));
        Check("mod exosuit diving durable",
            exosuit.Disposition == TradeDisposition.DurablePortfolio &&
            exosuit.DurableFamily == "diving_suit");

        var shield = TradeItemClassifier.ClassifyDescriptor(D("riotshield", modded: true));
        Check("shield armor durable",
            shield.Disposition == TradeDisposition.DurablePortfolio &&
            shield.DurableFamily == "armor");

        var sonar = TradeItemClassifier.ClassifyDescriptor(
            D("handheldsonar", tags: new[] { "sonar", "smallitem" }));
        Check("sonar scanner durable",
            sonar.Disposition == TradeDisposition.DurablePortfolio &&
            sonar.DurableFamily == "scanner" &&
            sonar.CapabilityTags.Contains("scanner"));

        var prosthetic = TradeItemClassifier.ClassifyDescriptor(
            D("prostheticbasicarm", tags: new[] { "prosthetic", "smallitem" }));
        Check("prosthetic durable",
            prosthetic.Disposition == TradeDisposition.DurablePortfolio &&
            prosthetic.DurableFamily == "prosthetic");

        var radio = TradeItemClassifier.ClassifyDescriptor(
            D("ek_security_radio", tags: new[] { "mobileradio", "smallitem" }, modded: true));
        Check("mobile radio utility durable",
            radio.Disposition == TradeDisposition.DurablePortfolio &&
            radio.DurableFamily == "utility_tool");

        var hardhat = TradeItemClassifier.ClassifyDescriptor(D("descendantengineerhardhat"));
        Check("hardhat armor durable",
            hardhat.Disposition == TradeDisposition.DurablePortfolio &&
            hardhat.DurableFamily == "armor");

        var componentWearable = TradeItemClassifier.ClassifyDescriptor(
            D("mod_unknown_suit", modded: true, components: new[] { "Wearable" }));
        Check("component wearable durable",
            componentWearable.Disposition == TradeDisposition.DurablePortfolio &&
            componentWearable.DurableFamily == "personal_gear");

        var componentWeapon = TradeItemClassifier.ClassifyDescriptor(
            D("mod_unknown_launcher", modded: true, components: new[] { "RangedWeapon" }));
        Check("component ranged weapon durable",
            componentWeapon.Disposition == TradeDisposition.DurablePortfolio &&
            componentWeapon.DurableFamily == "weapon");

        var componentRepair = TradeItemClassifier.ClassifyDescriptor(
            D("mod_unknown_repairer", modded: true, components: new[] { "RepairTool" }));
        Check("component repair tool durable",
            componentRepair.Disposition == TradeDisposition.DurablePortfolio &&
            componentRepair.DurableFamily == "repair_tool");

        var medicalMelee = TradeItemClassifier.ClassifyDescriptor(
            D("morphine", tags: new[] { "medical" }, components: new[] { "MeleeWeapon" }));
        Check("melee component does not override medical",
            medicalMelee.Disposition == TradeDisposition.AdaptiveConsumable &&
            medicalMelee.SupplyKind.ToString() == "Medical");

        var linkTool = TradeItemClassifier.ClassifyDescriptor(
            D("linktool", components: new[] { "Holdable", "LinkToolComponent" }));
        Check("link tool component durable",
            linkTool.Disposition == TradeDisposition.DurablePortfolio &&
            linkTool.DurableFamily == "utility_tool");

        var portableJunction = TradeItemClassifier.ClassifyDescriptor(
            D("scp_portablejunctionbox", modded: true,
              components: new[] { "Holdable", "ConnectionPanel", "PowerTransfer", "Repairable" }));
        Check("portable electrical durable",
            portableJunction.Disposition == TradeDisposition.DurablePortfolio &&
            portableJunction.DurableFamily == "utility_tool");

        var scope = TradeItemClassifier.ClassifyDescriptor(D("scope"));
        Check("scope accessory durable",
            scope.Disposition == TradeDisposition.DurablePortfolio &&
            scope.DurableFamily == "weapon_accessory");

        var medPod = TradeItemClassifier.ClassifyDescriptor(D("avpmedpod", modded: true));
        Check("medpod durable medical device",
            medPod.Disposition == TradeDisposition.DurablePortfolio &&
            medPod.DurableFamily == "medical_device");

        var blueprint = TradeItemClassifier.ClassifyDescriptor(
            D("hmgblueprint", components: new[] { "Holdable" }));
        Check("blueprint semantic hold",
            blueprint.Disposition == TradeDisposition.ProtectedHold &&
            blueprint.Reason == "explicit-hold-blueprint-or-unlock");

        var instrument = TradeItemClassifier.ClassifyDescriptor(
            D("accordion", tags: new[] { "instrument", "smallitem" }, components: new[] { "Holdable" }));
        Check("instrument semantic hold",
            instrument.Disposition == TradeDisposition.ProtectedHold &&
            instrument.Reason == "explicit-hold-nonessential-novelty");

        var enhancedMaterial = TradeItemClassifier.ClassifyDescriptor(
            D("k_em_coelanthfang", tags: new[] { "k_em_item", "smallitem" }, modded: true));
        Check("enhanced material tag adaptive",
            enhancedMaterial.Disposition == TradeDisposition.AdaptiveConsumable &&
            enhancedMaterial.SupplyKind.ToString() == "Material");

        var hiddenWaste = TradeItemClassifier.ClassifyDescriptor(
            D("scp_presowaste", modded: true, hideInMenus: true, dangerous: true, canBuy: false));
        Check("hidden dangerous semantic hold",
            hiddenWaste.Disposition == TradeDisposition.ProtectedHold &&
            hiddenWaste.BaseTarget == 0 &&
            !hiddenWaste.AutoSellCandidate);

        var creatureLoot = TradeItemClassifier.ClassifyDescriptor(
            D("guardianlifesupport", modded: true, recipe: true, canBuy: false));
        Check("sell-only loot commodity",
            creatureLoot.Disposition == TradeDisposition.SurplusCommodity &&
            creatureLoot.BaseTarget == 2 &&
            creatureLoot.AutoSellCandidate &&
            !creatureLoot.AutoBuyEnabled);

        var sellOnlyMaterial = TradeItemClassifier.ClassifyDescriptor(
            D("k_em_coelanthfang", tags: new[] { "k_em_item" }, modded: true, canBuy: false));
        Check("sell-only material commodity",
            sellOnlyMaterial.Disposition == TradeDisposition.SurplusCommodity &&
            sellOnlyMaterial.SupplyKind.ToString() == "Material" &&
            sellOnlyMaterial.BaseTarget == 4);

        var skillBook = TradeItemClassifier.ClassifyDescriptor(
            D("skillbooksubmarinewarfare",
              tags: new[] { "skillbook" },
              trainingSkillIds: new[] { "helm", "weapons" }));
        Check("behavior-backed skillbook is conservative training durable",
            skillBook.Disposition == TradeDisposition.DurablePortfolio &&
            skillBook.DurableFamily == "training_book" &&
            skillBook.CapabilityTags.Contains("training") &&
            !skillBook.AutoSellCandidate);

        var unprovenSkillBook = TradeItemClassifier.ClassifyDescriptor(
            D("mod_skillbook_unknown", tags: new[] { "skillbook" }, modded: true));
        Check("skillbook without GiveSkill evidence stays hold",
            unprovenSkillBook.Disposition == TradeDisposition.ProtectedHold &&
            unprovenSkillBook.Reason == "explicit-hold-skillbook");

        Check("team skill gap true when team best below threshold",
            TradeItemClassifier.HasTeamSkillGap(
                new[] { "weapons" },
                _ => 35f,
                40f));
        Check("team skill gap false when team best meets threshold",
            !TradeItemClassifier.HasTeamSkillGap(
                new[] { "weapons" },
                _ => 55f,
                40f));

        var internalProjectile = TradeItemClassifier.ClassifyDescriptor(
            D("bananapeelprojectile", components: new[] { "Projectile" }, canBuy: false));
        Check("internal projectile protected",
            internalProjectile.Disposition == TradeDisposition.ProtectedHold &&
            internalProjectile.Reason == "explicit-hold-internal-projectile");

        var geneticSample = TradeItemClassifier.ClassifyDescriptor(
            D("geneticmaterialhusk",
              tags: new[] { "smallitem", "geneticmaterial" },
              components: new[] { "GeneticMaterial" },
              canBuy: true));
        Check("genetic material component becomes bounded genetic sample durable",
            geneticSample.Disposition == TradeDisposition.DurablePortfolio &&
            geneticSample.DurableFamily == "genetic_sample" &&
            geneticSample.CapabilityTags.Contains("genetics") &&
            !geneticSample.AutoSellCandidate);

        var sellOnlyGeneticHead = TradeItemClassifier.ClassifyDescriptor(
            D("geneticmaterialhammerhead",
              tags: new[] { "smallitem", "geneticmaterial" },
              components: new[] { "GeneticMaterial", "Holdable" },
              canBuy: false));
        Check("sell-only genetic head sample stays protected genetic durable",
            sellOnlyGeneticHead.Disposition == TradeDisposition.DurablePortfolio &&
            sellOnlyGeneticHead.DurableFamily == "genetic_sample" &&
            sellOnlyGeneticHead.CapabilityTags.Contains("genetics") &&
            !sellOnlyGeneticHead.AutoSellCandidate);

        var growLight = TradeItemClassifier.ClassifyDescriptor(
            D("growlight",
              tags: new[] { "light", "smallitem" },
              components: new[] { "Holdable", "ConnectionPanel", "LightComponent" },
              canBuy: true));
        Check("grow light remains hold instead of becoming logistics stock",
            growLight.Disposition == TradeDisposition.ProtectedHold);

        var finder = TradeItemClassifier.ClassifyDescriptor(
            D("handhelditemfinder", components: new[] { "MiniMap", "Holdable" }, canBuy: true));
        Check("minimap finder durable utility",
            finder.Disposition == TradeDisposition.DurablePortfolio &&
            finder.DurableFamily == "utility_tool");

        var pda = TradeItemClassifier.ClassifyDescriptor(
            D("reactorpda", components: new[] { "RemoteController", "Holdable" }, canBuy: true));
        Check("remote pda durable utility",
            pda.Disposition == TradeDisposition.DurablePortfolio &&
            pda.DurableFamily == "utility_tool");

        var inheritedBlueprint = TradeItemClassifier.ClassifyDescriptor(
            D("advancedgenesplicerblueprint", text: "advancedgenesplicerblueprint medical gene", components: new[] { "Holdable" }));
        Check("blueprint outranks medical and gene",
            inheritedBlueprint.Disposition == TradeDisposition.ProtectedHold &&
            inheritedBlueprint.Reason == "explicit-hold-blueprint-or-unlock");

        var exosuitBlueprint = TradeItemClassifier.ClassifyDescriptor(
            D("mcfe_blueprintcoaltionexosuit", text: "mcfe_blueprintcoaltionexosuit equipment exosuit", modded: true));
        Check("blueprint outranks exosuit durable",
            exosuitBlueprint.Disposition == TradeDisposition.ProtectedHold);

        var underwaterScooter = TradeItemClassifier.ClassifyDescriptor(
            D("underwaterscooter", text: "underwaterscooter equipment scooter", tags: new[] { "scooter", "smallitem" }));
        Check("underwater scooter not food from water substring",
            underwaterScooter.Disposition == TradeDisposition.DurablePortfolio &&
            underwaterScooter.DurableFamily == "mobility");

        var planterGoggles = TradeItemClassifier.ClassifyDescriptor(
            D("plantergoggles", text: "plantergoggles equipment", components: new[] { "Wearable" }));
        Check("planter goggles not food from plant substring",
            planterGoggles.Disposition == TradeDisposition.DurablePortfolio &&
            planterGoggles.DurableFamily == "personal_gear");

        var pomegrenade = TradeItemClassifier.ClassifyDescriptor(
            D("pomegrenadeextract",
              text: "pomegrenadeextract medical syringe treatment",
              tags: new[] { "smallitem", "chem", "medical", "syringe" },
              components: new[] { "MeleeWeapon", "Projectile" }));
        Check("pomegrenade extract keeps medical identity despite lexical grenade",
            pomegrenade.Disposition == TradeDisposition.AdaptiveConsumable &&
            pomegrenade.SupplyKind.ToString() == "Medical" &&
            pomegrenade.DemandFamily == "medical:other");

        var xenoDroneHead = TradeItemClassifier.ClassifyDescriptor(
            D("xenodronehead",
              tags: new[] { "smallitem" },
              components: new[] { "Body", "Holdable", "InventoryIcon", "Price", "Sprite", "Upgrade" },
              canBuy: false,
              modded: true));
        Check("sell-only nonwearable creature head is trophy commodity not armor",
            xenoDroneHead.Disposition == TradeDisposition.SurplusCommodity &&
            xenoDroneHead.SupplyKind.ToString() == "Material" &&
            xenoDroneHead.Reason == "sell-only-creature-trophy");

        var wearableHead = TradeItemClassifier.ClassifyDescriptor(
            D("advancedheadarmor",
              tags: new[] { "smallitem", "wearable", "armor" },
              components: new[] { "Wearable", "Holdable" },
              canBuy: false,
              modded: true));
        Check("wearable head armor remains durable rather than trophy",
            wearableHead.Disposition == TradeDisposition.DurablePortfolio &&
            wearableHead.DurableFamily == "armor");

        var xenoInfection = TradeItemClassifier.ClassifyDescriptor(
            D("xenoinfectionsyringe",
              tags: new[] { "smallitem", "chem", "medical", "syringe" },
              components: new[] { "MeleeWeapon", "Projectile" }, modded: true));
        Check("infection syringe is hazardous biological hold despite medical tag",
            xenoInfection.Disposition == TradeDisposition.ProtectedHold &&
            xenoInfection.Reason == "explicit-hold-biological-or-scripted-special");

        var xenoEmbryo = TradeItemClassifier.ClassifyDescriptor(
            D("xenomorphembryo", tags: new[] { "smallitem", "chem", "medical" }, modded: true));
        Check("xeno embryo is biological hold despite medical tag",
            xenoEmbryo.Disposition == TradeDisposition.ProtectedHold &&
            xenoEmbryo.Reason == "explicit-hold-biological-or-scripted-special");

        var huskEggs = TradeItemClassifier.ClassifyDescriptor(
            D("huskeggs", tags: new[] { "smallitem", "chem", "medical", "syringe" }));
        Check("husk eggs are biological hold despite medical tag",
            huskEggs.Disposition == TradeDisposition.ProtectedHold &&
            huskEggs.Reason == "explicit-hold-biological-or-scripted-special");

        var royalJelly = TradeItemClassifier.ClassifyDescriptor(
            D("xenoroyaljelly", tags: new[] { "smallitem", "chem", "medical" }, modded: true));
        Check("xeno royal jelly is special biological hold not routine medicine",
            royalJelly.Disposition == TradeDisposition.ProtectedHold &&
            royalJelly.Reason == "explicit-hold-biological-or-scripted-special");

        var virusAntidote = TradeItemClassifier.ClassifyDescriptor(
            D("nuggetvirusantidote", tags: new[] { "smallitem", "chem", "medical", "syringe" }, modded: true));
        Check("explicit antidote remains medical after biological safety gate",
            virusAntidote.Disposition == TradeDisposition.AdaptiveConsumable &&
            virusAntidote.SupplyKind.ToString() == "Medical" &&
            virusAntidote.DemandFamily == "medical:antidote");

        var chemGrenade = TradeItemClassifier.ClassifyDescriptor(
            D("chemgrenade", tags: new[] { "chem", "explosive", "handgrenade" }));
        Check("chemical grenade ammo outranks chemistry",
            chemGrenade.Disposition == TradeDisposition.AdaptiveConsumable &&
            chemGrenade.SupplyKind.ToString() == "Ammo" &&
            chemGrenade.BaseTarget == 16);

        var flashPowder = TradeItemClassifier.ClassifyDescriptor(
            D("flashpowder", tags: new[] { "chem", "explosive", "smallitem" }, stack: 8, recipe: true));
        Check("flash powder explosive not medical",
            flashPowder.Disposition == TradeDisposition.AdaptiveConsumable &&
            flashPowder.SupplyKind.ToString() == "Ammo");

        var emField = TradeItemClassifier.ClassifyDescriptor(
            D("advancedarmor_exosuit_emfieldgenerator",
              tags: new[] { "advancedarmorplate", "advancedarmorexosuitplate", "advancedarmoremfieldgenerator" },
              components: new[] { "Holdable" }, modded: true));
        Check("generator not false gene medical",
            emField.Disposition == TradeDisposition.DurablePortfolio &&
            emField.DurableFamily == "armor_module_emfield");

        var oxygenPlantSeed = TradeItemClassifier.ClassifyDescriptor(
            D("snakeplantseed",
              tags: new[] { "biofuelprocessable", "oxygenplant", "plantitem", "seed", "smallitem" },
              modded: true));
        Check("oxygen plant seed is not false critical life support consumable",
            oxygenPlantSeed.SupplyKind != SupplyKind.Critical);

        var fulguriumBattery = TradeItemClassifier.ClassifyDescriptor(
            D("fulguriumbatterycell",
              tags: new[] { "loadable", "mobilebattery", "smallitem" }));
        Check("fulgurium rechargeable battery remains durable despite material name",
            fulguriumBattery.Disposition == TradeDisposition.DurablePortfolio &&
            fulguriumBattery.DurableFamily == "battery_cell");

        var physicoriumChaingunBox = TradeItemClassifier.ClassifyDescriptor(
            D("chaingunammoboxphysicorium",
              tags: new[] { "ammobox", "chaingunammo", "chaingunequipment" }));
        Check("material-named chaingun ammo box remains ammo",
            physicoriumChaingunBox.Disposition == TradeDisposition.AdaptiveConsumable &&
            physicoriumChaingunBox.SupplyKind.ToString() == "Ammo");

        var dementoniteSpear = TradeItemClassifier.ClassifyDescriptor(
            D("mcfe_explosivespeardementonite",
              tags: new[] { "demolitionsexpert", "handheldammo", "harpoonammo", "mediumitem" },
              modded: true));
        Check("material-named handheld harpoon remains ammo",
            dementoniteSpear.Disposition == TradeDisposition.AdaptiveConsumable &&
            dementoniteSpear.SupplyKind.ToString() == "Ammo");

        var armorPlate = TradeItemClassifier.ClassifyDescriptor(
            D("advancedarmor_exosuit_armorplate",
              tags: new[] { "advancedarmorplate", "advancedarmorexosuitplate" },
              components: new[] { "Holdable" }, modded: true));
        Check("armor plate not false ore material",
            armorPlate.Disposition == TradeDisposition.DurablePortfolio &&
            armorPlate.DurableFamily == "armor_module_plate");

        var steelMaterial = TradeItemClassifier.ClassifyDescriptor(
            D("steel", tags: new[] { "advmunition_core", "scrapcannonammo", "alloymaterial" },
              components: new[] { "Projectile", "Holdable" }));
        Check("steel stays material despite ammo capability",
            steelMaterial.Disposition == TradeDisposition.AdaptiveConsumable &&
            steelMaterial.SupplyKind.ToString() == "Material" &&
            steelMaterial.BaseTarget == 32);

        var leadMaterial = TradeItemClassifier.ClassifyDescriptor(
            D("lead", tags: new[] { "munition_core", "scrapcannonammo", "orematerial" },
              components: new[] { "Projectile", "Holdable" }));
        Check("lead stays material despite ammo capability",
            leadMaterial.Disposition == TradeDisposition.AdaptiveConsumable &&
            leadMaterial.SupplyKind.ToString() == "Material");

        var antinarcMedical = TradeItemClassifier.ClassifyDescriptor(
            D("antinarc", tags: new[] { "chem", "medical", "smallitem", "syringe" }));
        Check("antinarc not false tin material",
            antinarcMedical.Disposition == TradeDisposition.AdaptiveConsumable &&
            antinarcMedical.SupplyKind.ToString() == "Medical");

        var adrenalineMedical = TradeItemClassifier.ClassifyDescriptor(
            D("adrenaline", tags: new[] { "chem", "medical", "smallitem", "syringe" }));
        Check("adrenaline medical identity",
            adrenalineMedical.Disposition == TradeDisposition.AdaptiveConsumable &&
            adrenalineMedical.SupplyKind.ToString() == "Medical");

        var plasmaCutter = TradeItemClassifier.ClassifyDescriptor(
            D("plasmacutter", tags: new[] { "cuttingequipment", "mountableweapon", "tool" },
              components: new[] { "RepairTool", "Holdable" }));
        Check("plasma cutter durable not false tin material",
            plasmaCutter.Disposition == TradeDisposition.DurablePortfolio &&
            plasmaCutter.DurableFamily == "repair_tool");

        var extinguisher = TradeItemClassifier.ClassifyDescriptor(
            D("extinguisher", tags: new[] { "fireextinguisher", "mediumitem" },
              components: new[] { "RepairTool", "Holdable" }));
        Check("extinguisher durable own family",
            extinguisher.Disposition == TradeDisposition.DurablePortfolio &&
            extinguisher.DurableFamily == "fire_extinguisher");

        var harpoonGun = TradeItemClassifier.ClassifyDescriptor(
            D("harpoongun", tags: new[] { "weapon", "mountableweapon" },
              components: new[] { "RangedWeapon", "Holdable" }));
        Check("harpoon gun durable not ammo",
            harpoonGun.Disposition == TradeDisposition.DurablePortfolio &&
            harpoonGun.DurableFamily == "weapon");

        var grenadeLauncher = TradeItemClassifier.ClassifyDescriptor(
            D("grenadelauncher", tags: new[] { "weapon", "mountableweapon", "gun" },
              components: new[] { "RangedWeapon", "Wearable" }));
        Check("grenade launcher durable not grenade ammo",
            grenadeLauncher.Disposition == TradeDisposition.DurablePortfolio &&
            grenadeLauncher.DurableFamily == "weapon");

        var roundComponent = TradeItemClassifier.ClassifyDescriptor(
            D("roundcomponent", tags: new[] { "logic", "circuitboxcomponent" },
              components: new[] { "FunctionComponent", "ConnectionPanel", "Holdable" }));
        Check("round component utility not ammo",
            roundComponent.Disposition == TradeDisposition.AdaptiveConsumable &&
            roundComponent.SupplyKind.ToString() == "Utility");

        var beer = TradeItemClassifier.ClassifyDescriptor(
            D("beerbottle1", text: "beerbottle1 beer medicalmisc", stack: 8, recipe: true));
        Check("beer recreational hold not medical stockpile",
            beer.Disposition == TradeDisposition.ProtectedHold &&
            beer.Reason == "explicit-hold-recreational-consumable");

        var rum = TradeItemClassifier.ClassifyDescriptor(
            D("rum", tags: new[] { "rum", "smallitem" }));
        Check("rum exact recreational hold",
            rum.Disposition == TradeDisposition.ProtectedHold &&
            rum.Reason == "explicit-hold-recreational-consumable");

        var combatSerum = TradeItemClassifier.ClassifyDescriptor(
            D("mcfe_templar_combateserum", tags: new[] { "chem", "medical", "smallitem", "syringe" }, modded: true));
        Check("combat serum not false rum hold",
            combatSerum.Disposition == TradeDisposition.AdaptiveConsumable &&
            combatSerum.SupplyKind.ToString() == "Medical" &&
            combatSerum.DemandFamily == "medical:stimulant");

        var cyanide = TradeItemClassifier.ClassifyDescriptor(
            D("cyanide", tags: new[] { "chem", "poison", "smallitem" }));
        Check("poison protected not medical stockpile",
            cyanide.Disposition == TradeDisposition.ProtectedHold &&
            cyanide.Reason == "explicit-hold-poison-or-toxin");

        var cyanideAntidote = TradeItemClassifier.ClassifyDescriptor(
            D("cyanideantidote", tags: new[] { "chem", "medical", "smallitem", "syringe" }));
        Check("named poison antidote is medical not poison",
            cyanideAntidote.Disposition == TradeDisposition.AdaptiveConsumable &&
            cyanideAntidote.SupplyKind.ToString() == "Medical" &&
            cyanideAntidote.DemandFamily == "medical:antidote");

        var paint = TradeItemClassifier.ClassifyDescriptor(
            D("bluepaint", stack: 8, recipe: true));
        Check("paint protected not generic recipe stockpile",
            paint.Disposition == TradeDisposition.ProtectedHold &&
            paint.Reason == "explicit-hold-nonessential-decorative");

        var wearableProsthetic = TradeItemClassifier.ClassifyDescriptor(
            D("prostheticbikehornarm", tags: new[] { "prosthetic" }, components: new[] { "Wearable" }));
        Check("wearable prosthetic keeps prosthetic family",
            wearableProsthetic.Disposition == TradeDisposition.DurablePortfolio &&
            wearableProsthetic.DurableFamily == "prosthetic");

        var flashlight = TradeItemClassifier.ClassifyDescriptor(
            D("flashlight", tags: new[] { "tool" }, components: new[] { "Holdable" }));
        Check("flashlight utility family",
            flashlight.Disposition == TradeDisposition.DurablePortfolio &&
            flashlight.DurableFamily == "utility_tool");

        // Mirrors the real SCP leadbox prefab: mobilecontainer/tool tags with
        // MeleeWeapon + ItemContainer, not a synthetic Holdable component.
        var leadbox = TradeItemClassifier.ClassifyDescriptor(
            D("scp_leadbox",
              tags: new[] { "smallitem", "mobilecontainer", "tool", "radiationshielding" },
              components: new[] { "MeleeWeapon", "ItemContainer" }, modded: true));
        Check("portable leadbox is specialized storage",
            leadbox.Disposition == TradeDisposition.DurablePortfolio &&
            leadbox.DurableFamily == "specialized_storage" &&
            leadbox.BaseTarget == 0 && leadbox.Confidence >= 0.90);

        var installedCrate = TradeItemClassifier.ClassifyDescriptor(
            D("generic_installed_crate", tags: new[] { "crate" },
              components: new[] { "ItemContainer", "ItemLabel" }, modded: true));
        Check("generic installed crate remains hold",
            installedCrate.Disposition == TradeDisposition.ProtectedHold);

        Check("commodity hysteresis reserve",
            SurplusCommodityPolicy.ComputeHysteresisReserve(4) == 6);
        Check("commodity surplus quantity",
            SurplusCommodityPolicy.ComputeSafeSaleQuantity(10, 4, 10, 100, 10000, false) == 4);
        Check("commodity merchant balance cap",
            SurplusCommodityPolicy.ComputeSafeSaleQuantity(10, 4, 10, 100, 250, false) == 2);
        Check("commodity native sellable cap",
            SurplusCommodityPolicy.ComputeSafeSaleQuantity(10, 4, 1, 100, 10000, false) == 1);
        Check("commodity protected blocks",
            SurplusCommodityPolicy.ComputeSafeSaleQuantity(10, 4, 10, 100, 10000, true) == 0);

        var methClass = TradeItemClassifier.ClassifyDescriptor(
            D("meth", tags: new[] { "smallitem", "chem", "medical", "syringe" }));
        var methCliff = ConsumptionObservationPolicy.Evaluate(
            methClass, previousCount: 106, currentCount: 10, crewCount: 10);
        Check("meth 96-item stock cliff quarantined",
            methCliff.Quarantined &&
            methCliff.AcceptedUse == 0 &&
            methCliff.RawDrop == 96 &&
            methCliff.CredibleLimit == 48);

        var normalMedicalUse = ConsumptionObservationPolicy.Evaluate(
            morphine, previousCount: 20, currentCount: 14, crewCount: 10);
        Check("normal medical use learned",
            !normalMedicalUse.Quarantined &&
            normalMedicalUse.AcceptedUse == 6);

        var heavyAmmoUse = ConsumptionObservationPolicy.Evaluate(
            ammo, previousCount: 220, currentCount: 100, crewCount: 10);
        Check("heavy ammo use remains learnable",
            !heavyAmmoUse.Quarantined &&
            heavyAmmoUse.AcceptedUse == 120);

        var materialUse = ConsumptionObservationPolicy.Evaluate(
            iron, previousCount: 150, currentCount: 60, crewCount: 10);
        Check("large crafting material use remains learnable",
            !materialUse.Quarantined &&
            materialUse.AcceptedUse == 90);

        var contaminatedMeth = AdaptiveLearningStatePolicy.Evaluate(
            methClass,
            manualTarget: -1,
            maxManualTarget: 2500,
            learnedTarget: 201,
            emaUse: 39.744,
            peakUse: 86.4,
            depletionScore: 0.85,
            totalObservedUse: 96,
            observations: 34,
            lastEffectiveCount: 10);
        Check("legacy dominant meth discontinuity sanitized",
            contaminatedMeth.Applies &&
            contaminatedMeth.Changed &&
            contaminatedMeth.LearnedTarget == 24 &&
            contaminatedMeth.EmaUse == 0 &&
            contaminatedMeth.PeakUse == 0 &&
            contaminatedMeth.TotalObservedUse == 0 &&
            contaminatedMeth.Observations == 0 &&
            contaminatedMeth.LastEffectiveCount == -1);

        var normalMedicalHistory = AdaptiveLearningStatePolicy.Evaluate(
            morphine,
            manualTarget: -1,
            maxManualTarget: 2500,
            learnedTarget: 30,
            emaUse: 3.0,
            peakUse: 7.0,
            depletionScore: 0.5,
            totalObservedUse: 18,
            observations: 12,
            lastEffectiveCount: 16);
        Check("normal medical history preserved",
            !normalMedicalHistory.Applies &&
            !normalMedicalHistory.Changed);

        var ammoReservePlan = SmartBuyPolicy.BuildPlan(
            new SmartBuyContext
            {
                Profile = SupplyProfile.Standard,
                Balance = 100000,
                CrewCount = 10,
                ManagedOwnedTotal = 100,
                AllowNewNovelTypes = false
            },
            new[]
            {
                new StockSignal
                {
                    ItemId = "revolverround",
                    Kind = SupplyKind.Ammo,
                    Behavior = StockBehavior.Consumable,
                    Owned = 30,
                    InCart = 0,
                    ExistingTarget = 16,
                    Available = 13,
                    UnitPrice = 100,
                    RegularPrice = 100,
                    EquipmentCompatible = true,
                    DemandFamily = "ammoequip:weapon:revolver",
                    FamilyOwned = 0,
                    FamilyTarget = 12,
                    IsNovelType = true
                }
            });
        Check("family reserve buys public revolver spares despite carried ammo",
            ammoReservePlan.Lines.Count == 1 &&
            ammoReservePlan.Lines[0].ItemId == "revolverround" &&
            ammoReservePlan.Lines[0].Quantity == 12);

        var loaded45Plan = SmartBuyPolicy.BuildPlan(
            new SmartBuyContext
            {
                Profile = SupplyProfile.Standard,
                Balance = 100000,
                CrewCount = 10,
                ManagedOwnedTotal = 100,
                AllowNewNovelTypes = false
            },
            new[]
            {
                new StockSignal
                {
                    ItemId = "scp_45mag",
                    Kind = SupplyKind.Ammo,
                    Behavior = StockBehavior.Consumable,
                    Owned = 5,
                    InCart = 0,
                    ExistingTarget = 21,
                    Available = 6,
                    UnitPrice = 100,
                    RegularPrice = 100,
                    EquipmentCompatible = true,
                    DemandFamily = "ammoequip:weapon:scp_meusoc",
                    FamilyOwned = 0,
                    FamilyTarget = 8,
                    IsNovelType = false
                }
            });
        Check("loaded personal 45 magazines do not satisfy public spare reserve",
            loaded45Plan.Lines.Count == 1 &&
            loaded45Plan.Lines[0].ItemId == "scp_45mag" &&
            loaded45Plan.Lines[0].Quantity == 6);

        Console.WriteLine($"RESULT {passed} passed, {failed} failed");
        return failed == 0 ? 0 : 1;
    }
}
