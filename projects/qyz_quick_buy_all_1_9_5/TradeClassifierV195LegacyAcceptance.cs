using System;
using System.Collections.Generic;
using QuickBuyAllMod;
using QYZ.QuickBuyAll.V192;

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
        bool canBuy = true)
    {
        return new TradeItemDescriptor
        {
            ItemId = id,
            SearchText = text ?? id,
            Tags = new HashSet<string>(tags ?? Array.Empty<string>(), StringComparer.OrdinalIgnoreCase),
            ComponentNames = new HashSet<string>(components ?? Array.Empty<string>(), StringComparer.OrdinalIgnoreCase),
            MaxStackSize = stack,
            RecipeBacked = recipe,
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
            !morphine.AutoSellCandidate);

        var ammo = TradeItemClassifier.ClassifyDescriptor(D("coilgunammobox"));
        Check("ammo adaptive",
            ammo.Disposition == TradeDisposition.AdaptiveConsumable &&
            ammo.SupplyKind.ToString() == "Ammo" &&
            ammo.BaseTarget == 16);

        var hiddenInternalAmmo = TradeItemClassifier.ClassifyDescriptor(
            D("ClownheadTorpedo1", text: "ClownheadTorpedo1",
              hideInMenus: true, dangerous: true, canBuy: false));
        Check("hidden dangerous internal ammo fails closed",
            hiddenInternalAmmo.Disposition == TradeDisposition.ProtectedHold &&
            hiddenInternalAmmo.BaseTarget == 0 &&
            !hiddenInternalAmmo.AutoBuyEnabled &&
            !hiddenInternalAmmo.AutoSellCandidate &&
            hiddenInternalAmmo.Reason == "explicit-hold-hidden-dangerous-internal");

        var hiddenInternalWeapon = TradeItemClassifier.ClassifyDescriptor(
            D("scp_hexshotgun", text: "scp_hexshotgun shotgun weapon",
              components: new[] { "RangedWeapon" },
              hideInMenus: true, dangerous: true, canBuy: false, modded: true));
        Check("hidden dangerous internal weapon fails closed",
            hiddenInternalWeapon.Disposition == TradeDisposition.ProtectedHold &&
            hiddenInternalWeapon.BaseTarget == 0 &&
            !hiddenInternalWeapon.AutoBuyEnabled &&
            !hiddenInternalWeapon.AutoSellCandidate);

        var visibleDangerousWeapon = TradeItemClassifier.ClassifyDescriptor(
            D("visible_test_shotgun", text: "visible_test_shotgun shotgun weapon",
              components: new[] { "RangedWeapon" },
              hideInMenus: false, dangerous: true, canBuy: true, modded: true));
        Check("visible purchasable dangerous weapon remains durable",
            visibleDangerousWeapon.Disposition == TradeDisposition.DurablePortfolio &&
            visibleDangerousWeapon.DurableFamily == "weapon");

        var iron = TradeItemClassifier.ClassifyDescriptor(D("iron"));
        Check("bulk material target",
            iron.Disposition == TradeDisposition.AdaptiveConsumable &&
            iron.BaseTarget == 32);

        var wire = TradeItemClassifier.ClassifyDescriptor(D("bluewire"));
        Check("utility wire defaults to zero auto-buy and cannot learn consumption",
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
        Check("hidden dangerous nonbuyable semantic hold",
            hiddenWaste.Disposition == TradeDisposition.ProtectedHold &&
            hiddenWaste.BaseTarget == 0 &&
            !hiddenWaste.AutoBuyEnabled &&
            !hiddenWaste.AutoSellCandidate &&
            hiddenWaste.Reason == "explicit-hold-hidden-dangerous-internal");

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
            D("skillbook_warstories", tags: new[] { "skillbook" }, canBuy: false));
        Check("skillbook protected not commodity",
            skillBook.Disposition == TradeDisposition.ProtectedHold &&
            skillBook.Reason == "explicit-hold-skillbook");

        var internalProjectile = TradeItemClassifier.ClassifyDescriptor(
            D("bananapeelprojectile", components: new[] { "Projectile" }, canBuy: false));
        Check("internal projectile protected",
            internalProjectile.Disposition == TradeDisposition.ProtectedHold &&
            internalProjectile.Reason == "explicit-hold-internal-projectile");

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

        var decorationRationCollision = TradeItemClassifier.ClassifyDescriptor(
            D("op_sepsandbag",
              text: "op_sepsandbag separatistdecoration banditseparatist decorativewrecked",
              stack: 1, recipe: false, canBuy: false,
              components: new[] { "Sprite" }));
        Check("decoration does not false-match ration food",
            decorationRationCollision.Disposition == TradeDisposition.SurplusCommodity &&
            decorationRationCollision.Reason == "sell-only-surplus-commodity");

        var actualRation = TradeItemClassifier.ClassifyDescriptor(
            D("emergencyration", text: "emergencyration supplies", stack: 8, recipe: true));
        Check("ration id remains food consumable",
            actualRation.Disposition == TradeDisposition.AdaptiveConsumable &&
            actualRation.Reason == "runtime-food-consumable");

        var beer = TradeItemClassifier.ClassifyDescriptor(
            D("beerbottle1", text: "beerbottle1 beer medicalmisc", stack: 8, recipe: true));
        Check("beer recreational hold not medical stockpile",
            beer.Disposition == TradeDisposition.ProtectedHold &&
            beer.Reason == "explicit-hold-recreational-consumable");

        var cyanide = TradeItemClassifier.ClassifyDescriptor(
            D("cyanide", tags: new[] { "chem", "poison", "smallitem" }));
        Check("poison protected not medical stockpile",
            cyanide.Disposition == TradeDisposition.ProtectedHold &&
            cyanide.Reason == "explicit-hold-poison-or-toxin");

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

        var pollutedUtilityMigration = AdaptiveLearningStatePolicy.Evaluate(
            wire,
            manualTarget: -1,
            maxManualTarget: 2500,
            learnedTarget: 310,
            emaUse: 84.1,
            peakUse: 175.0,
            depletionScore: 4.5,
            totalObservedUse: 240,
            observations: 26,
            lastEffectiveCount: 79);
        Check("v3 migration clears polluted utility learning",
            pollutedUtilityMigration.Applies &&
            pollutedUtilityMigration.Changed &&
            pollutedUtilityMigration.LearnedTarget == 0 &&
            pollutedUtilityMigration.EmaUse == 0 &&
            pollutedUtilityMigration.PeakUse == 0 &&
            pollutedUtilityMigration.DepletionScore == 0 &&
            pollutedUtilityMigration.TotalObservedUse == 0 &&
            pollutedUtilityMigration.Observations == 0 &&
            pollutedUtilityMigration.LastEffectiveCount == -1);

        var manualUtilityMigration = AdaptiveLearningStatePolicy.Evaluate(
            wire, 42, 2500, 310, 84.1, 175.0, 4.5, 240, 26, 79);
        Check("v3 migration preserves explicit utility manual target",
            manualUtilityMigration.Applies &&
            manualUtilityMigration.Changed &&
            manualUtilityMigration.LearnedTarget == 42 &&
            manualUtilityMigration.EmaUse == 0 &&
            manualUtilityMigration.LastEffectiveCount == -1);

        var cleanUtilityMigration = AdaptiveLearningStatePolicy.Evaluate(
            wire, -1, 2500, 0, 0, 0, 0, 0, 0, -1);
        Check("v3 migration is idempotent for already-clean utility",
            cleanUtilityMigration.Applies &&
            !cleanUtilityMigration.Changed &&
            cleanUtilityMigration.LearnedTarget == 0);

        var materialMigration = AdaptiveLearningStatePolicy.Evaluate(
            iron, -1, 2500, 88, 12.5, 30, 2.0, 90, 8, 44);
        Check("v3 migration preserves genuine material learning",
            !materialMigration.Applies &&
            !materialMigration.Changed &&
            materialMigration.LearnedTarget == 88 &&
            materialMigration.EmaUse == 12.5 &&
            materialMigration.TotalObservedUse == 90 &&
            materialMigration.LastEffectiveCount == 44);

        var protectedMigration = AdaptiveLearningStatePolicy.Evaluate(
            blueprint, -1, 2500, 500, 10, 20, 3, 50, 5, 4);
        Check("v3 migration clears protected hold learning",
            protectedMigration.Applies &&
            protectedMigration.Changed &&
            protectedMigration.LearnedTarget == 0 &&
            protectedMigration.EmaUse == 0 &&
            protectedMigration.LastEffectiveCount == -1);

        var protectedManualMigration = AdaptiveLearningStatePolicy.Evaluate(
            blueprint, 7, 2500, 500, 10, 20, 3, 50, 5, 4);
        Check("v3 migration preserves explicit protected manual override",
            protectedManualMigration.Applies &&
            protectedManualMigration.Changed &&
            protectedManualMigration.LearnedTarget == 7);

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

        Console.WriteLine($"RESULT {passed} passed, {failed} failed");
        return failed == 0 ? 0 : 1;
    }
}
