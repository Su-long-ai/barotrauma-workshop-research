using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using Barotrauma;
using QYZ.QuickBuyAll.V16;

namespace QuickBuyAllMod
{
    internal enum TradeDisposition
    {
        AdaptiveConsumable,
        DurablePortfolio,
        SurplusCommodity,
        ProtectedHold
    }

    internal sealed class TradeItemClassification
    {
        public string ItemId { get; set; } = "";
        public TradeDisposition Disposition { get; set; } = TradeDisposition.ProtectedHold;
        public SupplyKind SupplyKind { get; set; } = SupplyKind.Other;
        public string DemandFamily { get; set; } = "";
        public string DurableFamily { get; set; } = "";
        public int BaseTarget { get; set; }
        public double Criticality { get; set; } = 1.0;
        public double Confidence { get; set; }
        public string Reason { get; set; } = "unclassified";
        public string AmmoFamily { get; set; } = "";
        public HashSet<string> CapabilityTags { get; set; } = new HashSet<string>(StringComparer.Ordinal);

        public bool AutoBuyEnabled =>
            Disposition == TradeDisposition.AdaptiveConsumable ||
            Disposition == TradeDisposition.DurablePortfolio;
        public bool AdaptiveConsumptionLearningEnabled =>
            Disposition == TradeDisposition.AdaptiveConsumable &&
            SupplyKind != SupplyKind.Utility;
        public bool AutoSellCandidate =>
            (Disposition == TradeDisposition.DurablePortfolio &&
             !string.Equals(DurableFamily, "recipe_unlock", StringComparison.Ordinal) &&
             !string.Equals(DurableFamily, "training_book", StringComparison.Ordinal) &&
             !string.Equals(DurableFamily, "genetic_sample", StringComparison.Ordinal) &&
             Confidence >= 0.60) ||
            (Disposition == TradeDisposition.SurplusCommodity && Confidence >= 0.70);
        public bool Accounted => !string.IsNullOrWhiteSpace(Reason);
    }

    internal sealed class TradeItemDescriptor
    {
        public string ItemId { get; set; } = "";
        public string SearchText { get; set; } = "";
        public HashSet<string> Tags { get; set; } = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        public HashSet<string> ComponentNames { get; set; } = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        public int MaxStackSize { get; set; } = 1;
        public bool RecipeBacked { get; set; }
        public HashSet<string> UnlockRecipeIds { get; set; } = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        public HashSet<string> TrainingSkillIds { get; set; } = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        public bool IsModded { get; set; }
        public bool HideInMenus { get; set; }
        public bool IsDangerous { get; set; }
        public bool CanBeBoughtSomewhere { get; set; }

        public static TradeItemDescriptor FromPrefab(ItemPrefab prefab)
        {
            if (prefab == null) { return null; }

            var tags = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            if (prefab.Tags != null)
            {
                foreach (var tag in prefab.Tags)
                {
                    string value = TradeItemClassifier.NormalizeToken(tag.ToString());
                    if (!string.IsNullOrWhiteSpace(value)) { tags.Add(value); }
                }
            }

            var components = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            try
            {
                if (prefab.ConfigElement != null)
                {
                    foreach (var child in prefab.ConfigElement.Elements())
                    {
                        string component = TradeItemClassifier.NormalizeToken(child.Name.LocalName);
                        if (!string.IsNullOrWhiteSpace(component)) { components.Add(component); }
                    }
                }
            }
            catch { }

            string id = TradeItemClassifier.NormalizeToken(prefab.Identifier.ToString());
            string original = "";
            string subcategory = "";
            try { original = TradeItemClassifier.NormalizeToken(prefab.OriginalName); } catch { }
            try { subcategory = TradeItemClassifier.NormalizeToken(prefab.Subcategory); } catch { }
            string category = TradeItemClassifier.NormalizeToken(prefab.Category.ToString());

            var unlockRecipeIds = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            var trainingSkillIds = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            try
            {
                foreach (Identifier recipeId in prefab.UnlockedRecipeInToolTip ?? Array.Empty<Identifier>())
                {
                    string normalized = TradeItemClassifier.NormalizeToken(recipeId.ToString());
                    if (!string.IsNullOrWhiteSpace(normalized)) { unlockRecipeIds.Add(normalized); }
                }

                // Mod authors do not always mirror unlockrecipe into
                // UnlockedRecipeInToolTip. The actual StatusEffect is stronger evidence:
                // it is the behavior that permanently unlocks the recipe on use.
                if (prefab.ConfigElement != null)
                {
                    foreach (ContentXElement descendant in prefab.ConfigElement.Descendants())
                    {
                        string raw = descendant.GetAttributeString("unlockrecipe", "");
                        if (!string.IsNullOrWhiteSpace(raw))
                        {
                            foreach (string token in raw.Split(new[] { ',', ';' }, StringSplitOptions.RemoveEmptyEntries))
                            {
                                string normalized = TradeItemClassifier.NormalizeToken(token);
                                if (!string.IsNullOrWhiteSpace(normalized)) { unlockRecipeIds.Add(normalized); }
                            }
                        }

                        if (descendant.Name.LocalName.Equals("GiveSkill", StringComparison.OrdinalIgnoreCase))
                        {
                            string skillId = TradeItemClassifier.NormalizeToken(
                                descendant.GetAttributeString("skillidentifier", ""));
                            if (!string.IsNullOrWhiteSpace(skillId)) { trainingSkillIds.Add(skillId); }
                        }
                    }
                }
            }
            catch { }

            bool recipeBacked = false;
            try
            {
                recipeBacked =
                    (prefab.FabricationRecipes?.Count ?? 0) > 0 ||
                    prefab.DeconstructItems.Length > 0 ||
                    prefab.AllowDeconstruct;
            }
            catch { }

            bool canBeBoughtSomewhere = false;
            try
            {
                canBeBoughtSomewhere = prefab.DefaultPrice?.CanBeBought == true;
                PropertyInfo storePricesProperty = typeof(ItemPrefab).GetProperty(
                    "StorePrices",
                    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                if (storePricesProperty?.GetValue(prefab) is
                    IEnumerable<KeyValuePair<Identifier, PriceInfo>> prices)
                {
                    canBeBoughtSomewhere |= prices.Any(p => p.Value != null && p.Value.CanBeBought);
                }
            }
            catch { }

            return new TradeItemDescriptor
            {
                ItemId = id,
                // Do not use prefab.Name here. It is localized/display text and can
                // change across language selection or even content-load ordering. Trade
                // semantics must be deterministic across clients and dedicated-server restarts.
                SearchText = string.Join(" ", new[] { id, original, subcategory, category }
                    .Concat(tags)
                    .Where(x => !string.IsNullOrWhiteSpace(x))),
                Tags = tags,
                ComponentNames = components,
                MaxStackSize = Math.Max(1, prefab.MaxStackSize),
                RecipeBacked = recipeBacked,
                UnlockRecipeIds = unlockRecipeIds,
                TrainingSkillIds = trainingSkillIds,
                IsModded = TradeItemClassifier.ReadOptionalBool(prefab, "IsModded"),
                HideInMenus = prefab.HideInMenus,
                IsDangerous = prefab.IsDangerous,
                CanBeBoughtSomewhere = canBeBoughtSomewhere
            };
        }
    }

    /// <summary>
    /// Runtime classifier for every trade-visible ItemPrefab.
    /// Unknown/modded items fail closed to an explicit HOLD instead of inheriting
    /// an arbitrary stock target or becoming auto-sell candidates.
    /// </summary>
    internal static class TradeItemClassifier
    {
        private static readonly string[] ProtectedTerms =
        {
            "mission", "quest", "objective", "unique", "artifact", "keycard", "captainid",
            "idcard", "eventitem", "story", "campaignspecial"
        };

        private static readonly string[] MedicalTerms =
        {
            "morphine", "opium", "saline", "bloodpack", "stabilozine", "antibiotic",
            "antidama", "calyxanide", "antibleeding", "antibloodloss", "antinarc",
            "antirad", "antipsychosis", "medicine", "antidote",
            "painkiller", "bandage", "steroid", "hyperzine"
        };

        private static readonly string[] BleedingTerms =
        {
            "antibleeding", "bandage", "tourniquet", "bleeding"
        };

        private static readonly string[] BloodVolumeTerms =
        {
            "antibloodloss", "bloodpack", "bloodbag", "saline", "bloodvolume", "transfusion"
        };

        private static readonly string[] AnalgesicTerms =
        {
            "morphine", "opium", "fentanyl", "diamorphine", "painkiller", "analgesic"
        };

        private static readonly string[] InfectionTerms =
        {
            "antibiotic", "antimicrobial", "infection"
        };

        private static readonly string[] StabilizationTerms =
        {
            "stabilozine", "stabilization", "trauma", "medkit", "firstaid", "medicalkit"
        };

        private static readonly string[] AntidoteTerms =
        {
            "antidote", "antinarc", "antitoxin", "antipoison", "antidama", "calyxanide", "toxin", "poison"
        };

        private static readonly string[] RadiationTerms =
        {
            "antirad", "radiation", "radiationproof", "radiationshield", "radaway"
        };

        private static readonly string[] StimulantTerms =
        {
            "adrenaline", "hyperzine", "steroid", "stimulant", "combateserum", "performance", "ethanol", "tonic"
        };

        private static readonly string[] AmmoTerms =
        {
            "ammo", "ammunition", "round", "shell", "bullet", "bolt", "harpoon",
            "magazine", "grenade", "explosive", "depthcharge", "torpedo", "decoy"
        };

        private static readonly string[] CriticalTerms =
        {
            "fuelrod", "reactorfuel", "oxygentank", "weldingfueltank", "batterycell"
        };

        private static readonly string[] BulkMaterialTerms =
        {
            "iron", "steel", "plastic", "rubber", "lead", "copper", "aluminum", "aluminium",
            "titanium", "tin", "zinc", "silicon", "carbon", "elastin", "physicorium",
            "uranium", "thorium", "fulgurium", "incendium", "dementonite", "sulphurite",
            "sulfurite"
        };

        private static readonly string[] MaterialTerms =
        {
            "material", "crafting", "mineral", "ingot", "resource", "scrap",
            "fiber", "fibre", "organic"
        };

        private static readonly string[] UtilityConsumableTerms =
        {
            "wire", "component", "relay", "detector", "circuit", "logic", "memorycomponent",
            "signalcheckcomponent", "button", "lever", "switch"
        };

        private static readonly string[] FoodTerms =
        {
            "food", "drink", "ration", "meal", "stew", "seed", "fertilizer",
            "fertiliser", "fruit", "vegetable", "nutrient", "fillet", "cooked"
        };

        private static readonly string[] DurableTerms =
        {
            "wrench", "screwdriver", "weldingtool", "plasmacutter", "crowbar",
            "toolbelt", "toolbox", "divingsuit", "divingmask", "goggles",
            "uniform", "clothes", "helmet", "headset",
            "healthscanner", "scanner", "underwaterscooter", "scooter",
            "weapon", "gun", "rifle", "pistol", "revolver", "shotgun", "smg",
            "launcher", "stunbaton", "stungun", "melee", "armor", "armour",
            "knife", "sword", "axe", "exosuit", "shield", "handheldsonar",
            "sonarbeacon", "mobileradio", "prosthetic", "hardhat", "scope", "medpod",
            "translator", "itemfinder", "reactorpda"
        };

        internal static bool ReadOptionalBool(object instance, string propertyName)
        {
            if (instance == null || string.IsNullOrWhiteSpace(propertyName)) { return false; }
            try
            {
                PropertyInfo property = instance.GetType().GetProperty(
                    propertyName,
                    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                return property?.GetValue(instance) is bool value && value;
            }
            catch { return false; }
        }

        internal static string NormalizeToken(string value)
        {
            if (string.IsNullOrWhiteSpace(value)) { return ""; }
            return new string(value
                .Trim()
                .ToLowerInvariant()
                .Where(c => char.IsLetterOrDigit(c) || c == '_' || c == '-')
                .ToArray());
        }

        private static bool Any(string text, params string[] terms)
            => terms.Any(t => text.IndexOf(t, StringComparison.OrdinalIgnoreCase) >= 0);

        private static bool AnyTag(HashSet<string> tags, params string[] terms)
            => tags.Any(tag => terms.Any(t =>
                tag.Equals(t, StringComparison.OrdinalIgnoreCase) ||
                tag.IndexOf(t, StringComparison.OrdinalIgnoreCase) >= 0));

        private static bool AnyExactTag(HashSet<string> tags, params string[] terms)
            => tags.Any(tag => terms.Any(t =>
                tag.Equals(t, StringComparison.OrdinalIgnoreCase)));

        private static bool AnyToken(string text, params string[] terms)
        {
            string[] tokens = (text ?? "")
                .Split(new[] { ' ', '\t', '\r', '\n', ',', ';', '/', '|', ':' },
                    StringSplitOptions.RemoveEmptyEntries);
            return tokens.Any(token => terms.Any(t =>
                token.Equals(t, StringComparison.OrdinalIgnoreCase)));
        }

        private static bool IsBulkMaterialId(string itemId)
        {
            string id = NormalizeToken(itemId);
            foreach (string term in BulkMaterialTerms)
            {
                string t = NormalizeToken(term);
                if (string.IsNullOrWhiteSpace(t)) { continue; }
                if (id.Equals(t, StringComparison.OrdinalIgnoreCase)) { return true; }
                if (id.StartsWith(t, StringComparison.OrdinalIgnoreCase) ||
                    id.EndsWith(t, StringComparison.OrdinalIgnoreCase))
                {
                    return true;
                }
                if (t.Length >= 5 &&
                    id.IndexOf(t, StringComparison.OrdinalIgnoreCase) >= 0)
                {
                    return true;
                }
            }
            return false;
        }

        public static TradeItemClassification Classify(ItemPrefab prefab)
        {
            TradeItemDescriptor descriptor = TradeItemDescriptor.FromPrefab(prefab);
            if (descriptor == null)
            {
                return new TradeItemClassification
                {
                    Disposition = TradeDisposition.ProtectedHold,
                    Confidence = 1.0,
                    Reason = "null-prefab"
                };
            }
            return ClassifyDescriptor(descriptor);
        }

        internal static TradeItemClassification ClassifyDescriptor(TradeItemDescriptor d)
        {
            if (d == null)
            {
                return new TradeItemClassification
                {
                    Disposition = TradeDisposition.ProtectedHold,
                    Confidence = 1.0,
                    Reason = "null-descriptor"
                };
            }

            var tags = d.Tags ?? new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            var components = d.ComponentNames ?? new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            string text = (d.SearchText ?? d.ItemId ?? "") + " " + string.Join(" ", tags);
            var c = new TradeItemClassification { ItemId = d.ItemId ?? "" };

            if (IsProtected(text, tags))
            {
                c.Disposition = TradeDisposition.ProtectedHold;
                c.Confidence = 0.98;
                c.Reason = "protected-or-story-item";
                return c;
            }

            // Hidden dangerous prefabs that are not sold anywhere are usually
            // internal projectiles/spawn-only weapon variants. They are not a player
            // logistics SKU. Fail closed so neither auto-buy nor durable/surplus
            // auto-sell can ever touch an internal combat entity.
            if (d.HideInMenus && d.IsDangerous && !d.CanBeBoughtSomewhere)
            {
                c.Disposition = TradeDisposition.ProtectedHold;
                c.SupplyKind = SupplyKind.Other;
                c.BaseTarget = 0;
                c.Criticality = 0.0;
                c.Confidence = 1.0;
                c.Reason = "explicit-hold-hidden-dangerous-internal";
                return c;
            }

            if (d.UnlockRecipeIds != null && d.UnlockRecipeIds.Count > 0)
            {
                c.Disposition = TradeDisposition.DurablePortfolio;
                c.SupplyKind = SupplyKind.Tool;
                c.DurableFamily = "recipe_unlock";
                c.BaseTarget = 0;
                c.Criticality = 3.0;
                c.Confidence = 0.98;
                c.Reason = "runtime-recipe-unlock-blueprint";
                c.CapabilityTags.Add("recipe_unlock");
                return c;
            }

            if (AnyExactTag(tags, "skillbook") &&
                d.TrainingSkillIds != null &&
                d.TrainingSkillIds.Count > 0)
            {
                c.Disposition = TradeDisposition.DurablePortfolio;
                c.SupplyKind = SupplyKind.Tool;
                c.DurableFamily = "training_book";
                c.BaseTarget = 0;
                c.Criticality = 1.8;
                c.Confidence = 0.96;
                c.Reason = "runtime-skill-training-book";
                c.CapabilityTags.Add("training");
                return c;
            }

            if (components.Contains("geneticmaterial"))
            {
                c.Disposition = TradeDisposition.DurablePortfolio;
                c.SupplyKind = SupplyKind.Tool;
                c.DurableFamily = "genetic_sample";
                c.BaseTarget = 0;
                c.Criticality = 1.6;
                c.Confidence = 0.97;
                c.Reason = "runtime-genetic-material";
                c.CapabilityTags.Add("genetics");
                return c;
            }

            // Special semantic classes must win before broad lexical matching.
            // Otherwise ids such as "advancedgenesplicerblueprint" are mistaken for
            // medical items and "mcfe_blueprint...exosuit" for diving equipment.
            if (Any(text, "blueprint") || components.Contains("blueprint"))
            {
                c.Disposition = TradeDisposition.ProtectedHold;
                c.Confidence = 1.0;
                c.Reason = "explicit-hold-blueprint-or-unlock";
                return c;
            }

            string stableItemId = NormalizeToken(d.ItemId);
            bool recreationalConsumable =
                stableItemId.StartsWith("beerbottle", StringComparison.OrdinalIgnoreCase) ||
                stableItemId.Equals("pipetobacco", StringComparison.OrdinalIgnoreCase) ||
                stableItemId.StartsWith("cigarette", StringComparison.OrdinalIgnoreCase) ||
                stableItemId.StartsWith("clowncig", StringComparison.OrdinalIgnoreCase) ||
                stableItemId.Equals("captainspipe", StringComparison.OrdinalIgnoreCase) ||
                stableItemId.Equals("rum", StringComparison.OrdinalIgnoreCase) ||
                stableItemId.Equals("vodka", StringComparison.OrdinalIgnoreCase) ||
                stableItemId.Equals("scp_vodka", StringComparison.OrdinalIgnoreCase) ||
                AnyExactTag(tags, "rum", "alcohol", "tobacco", "cigarette");

            if (recreationalConsumable)
            {
                c.Disposition = TradeDisposition.ProtectedHold;
                c.Confidence = 0.98;
                c.Reason = "explicit-hold-recreational-consumable";
                return c;
            }

            if (Any(text, "blackpaint", "bluepaint", "greenpaint", "redpaint", "whitepaint") ||
                AnyTag(tags, "paint", "decorative"))
            {
                c.Disposition = TradeDisposition.ProtectedHold;
                c.Confidence = 0.98;
                c.Reason = "explicit-hold-nonessential-decorative";
                return c;
            }

            bool explicitAntidote =
                Any(text, "antidote", "antitoxin", "antipoison") ||
                AnyExactTag(tags, "antidote", "antitoxin", "antipoison");

            bool poisonOrToxin =
                !explicitAntidote &&
                (AnyExactTag(tags, "poison", "toxin") ||
                 Any(text, "cyanide", "morbusine", "sufforin", "radiotoxin",
                     "paralyzant", "chloralhydrate", "deliriumine", "sulphuricacid",
                     "sulfuricacid", "huskervenom"));

            string normalizedId = NormalizeToken(d.ItemId);

            // Harmful/biological special items often carry "medical"/"chem" tags because
            // Barotrauma exposes them through the health UI or medical fabricator. Those
            // tags do NOT prove therapeutic value. Fail closed before broad medical
            // matching so infection injectors, embryos and husk eggs are never stocked
            // as routine medicine. Explicit antidotes remain exempt.
            bool hazardousBiologicalSpecial =
                !explicitAntidote &&
                (normalizedId.IndexOf("infectionsyringe", StringComparison.OrdinalIgnoreCase) >= 0 ||
                 normalizedId.IndexOf("embryo", StringComparison.OrdinalIgnoreCase) >= 0 ||
                 normalizedId.IndexOf("huskegg", StringComparison.OrdinalIgnoreCase) >= 0 ||
                 normalizedId.IndexOf("royaljelly", StringComparison.OrdinalIgnoreCase) >= 0);
            if (hazardousBiologicalSpecial)
            {
                c.Disposition = TradeDisposition.ProtectedHold;
                c.SupplyKind = SupplyKind.Other;
                c.BaseTarget = 0;
                c.Criticality = 0.0;
                c.Confidence = 0.99;
                c.Reason = "explicit-hold-biological-or-scripted-special";
                return c;
            }

            bool canonicalBulkMaterial = IsBulkMaterialId(normalizedId);
            bool repairConsumable = Any(normalizedId, "repairpatch");
            bool medical = Any(text, MedicalTerms) ||
                           AnyExactTag(tags, "medical", "medicine", "drug", "chemical", "chem", "genetic");
            bool explicitAmmoTag =
                AnyTag(tags, "ammo", "ammunition", "projectile", "grenade", "explosive");
            bool primaryAmmoProduct =
                AnyExactTag(tags, "ammobox", "handheldammo") ||
                normalizedId.IndexOf("ammobox", StringComparison.OrdinalIgnoreCase) >= 0;
            bool ammo = explicitAmmoTag || Any(text, AmmoTerms);
            bool critical = Any(text, CriticalTerms) ||
                            AnyExactTag(
                                tags,
                                "fuelrod",
                                "reactorfuel",
                                "divingsuitfuel",
                                "oxygensource",
                                "weldingfuel",
                                "weldingtoolfuel",
                                "batterycell",
                                "mobilebattery");
            bool material =
                canonicalBulkMaterial ||
                repairConsumable ||
                AnyToken(text, "material", "crafting", "mineral", "resource") ||
                AnyExactTag(tags, "material", "crafting", "ore", "mineral", "resource", "k_em_item") ||
                tags.Any(tag => tag.EndsWith("material", StringComparison.OrdinalIgnoreCase));
            bool strongUtilityConsumable =
                normalizedId.EndsWith("component", StringComparison.OrdinalIgnoreCase) ||
                AnyExactTag(tags, "wire", "component", "circuit", "logic", "circuitboxcomponent");
            bool utilityConsumable =
                strongUtilityConsumable ||
                Any(text, UtilityConsumableTerms) ||
                AnyTag(tags, "wire", "component", "circuit", "logic");
            // "ration" must not be a broad substring match: localized/display
            // words such as "decoration" contain "ration" and previously caused
            // deterministic restart drift (op_sepsandbag). Strong food terms may
            // still use lexical matching, while ration requires a stable item-id,
            // exact semantic token or explicit tag.
            bool rationFood =
                normalizedId.IndexOf("ration", StringComparison.OrdinalIgnoreCase) >= 0 ||
                AnyToken(text, "ration") ||
                AnyExactTag(tags, "ration");
            bool food =
                Any(text, FoodTerms.Where(t =>
                    !string.Equals(t, "ration", StringComparison.OrdinalIgnoreCase)).ToArray()) ||
                rationFood ||
                AnyExactTag(tags, "food", "drink", "seed", "plant", "fertilizer");

            // Explosives/ammunition outrank generic chemistry tags.
            if (poisonOrToxin && !ammo)
            {
                c.Disposition = TradeDisposition.ProtectedHold;
                c.SupplyKind = SupplyKind.Other;
                c.BaseTarget = 0;
                c.Criticality = 0.0;
                c.Confidence = 0.98;
                c.Reason = "explicit-hold-poison-or-toxin";
                return c;
            }

            bool durableLexical = Any(text, DurableTerms);
            bool specializedStorage = IsStrongPortableStorage(d, text, tags, components);
            bool portableElectrical =
                components.Contains("holdable") &&
                components.Contains("connectionpanel") &&
                (components.Contains("powertransfer") || components.Contains("repairable"));
            bool durableComponent =
                components.Contains("wearable") ||
                components.Contains("repairtool") ||
                components.Contains("rangedweapon") ||
                components.Contains("sonar") ||
                components.Contains("linktoolcomponent") ||
                components.Contains("minimap") ||
                components.Contains("remotecontroller") ||
                portableElectrical;
            bool durableTag = AnyTag(tags,
                "weapon", "mountableweapon", "tool", "wearable", "clothing", "armor", "armour",
                "divingsuit", "divingmask", "diving", "deepdiving", "deepdivinglarge",
                "scanner", "sonar", "scooter", "mobileradio", "prosthetic");
            bool refillableDurable = critical && Any(text, "oxygentank", "weldingfueltank", "batterycell");
            bool explicitArmorModule =
                !repairConsumable &&
                Any(text, "advancedarmorplate", "advancedarmorexosuitplate", "advancedarmoremfieldgenerator");
            bool strongDurable =
                durableComponent ||
                refillableDurable ||
                explicitArmorModule ||
                AnyExactTag(tags, "tool", "wearable", "clothing", "divingsuit", "divingmask",
                    "scanner", "sonar", "scooter", "mobileradio", "prosthetic");
            bool durable = durableLexical || durableTag || strongDurable;

            // The prefab's primary identity wins over secondary capability tags:
            // raw steel/lead can be loaded into some weapons but remain materials;
            // a harpoon gun contains "harpoon" but is still a durable weapon.
            if (specializedStorage)
            {
                c.Disposition = TradeDisposition.DurablePortfolio;
                c.SupplyKind = SupplyKind.Tool;
                c.DurableFamily = "specialized_storage";
                c.BaseTarget = 0;
                c.Criticality = 3.0;
                c.Confidence = 0.96;
                c.Reason = "runtime-specialized-portable-storage";
                AddCapabilities(c.CapabilityTags, text, tags, components);
                c.CapabilityTags.Add("specialized_storage");
                return c;
            }
            else if ((canonicalBulkMaterial && !primaryAmmoProduct && !refillableDurable) || repairConsumable)
            {
                ammo = false;
                medical = false;
                utilityConsumable = false;
                food = false;
                material = true;
            }
            else if (strongDurable)
            {
                c.Disposition = TradeDisposition.DurablePortfolio;
                c.SupplyKind = SupplyKind.Tool;
                c.DurableFamily = GetDurableFamily(text, d.ItemId, components);
                c.BaseTarget = 0;
                c.Criticality = refillableDurable ? 4.0 : 2.5;
                c.Confidence = c.DurableFamily.StartsWith("unknown_durable:", StringComparison.Ordinal)
                    ? 0.55
                    : 0.80;
                c.Reason = refillableDurable ? "runtime-refillable-durable" : "runtime-durable";
                c.AmmoFamily = GetAmmoFamily(text);
                AddCapabilities(c.CapabilityTags, text, tags, components);
                return c;
            }
            else if (strongUtilityConsumable)
            {
                ammo = false;
                medical = false;
                material = false;
                food = false;
                utilityConsumable = true;
            }
            else if (medical && !explicitAmmoTag)
            {
                // Explicit medical identity outranks lexical ammo words in names/descriptions.
                // Example: vanilla pomegrenadeextract is a syringe treatment whose identifier
                // happens to contain "grenade"; real explosive/grenade tags still win.
                ammo = false;
                material = false;
            }

            bool materialSellOnly = material && !d.CanBeBoughtSomewhere;
            bool consumableDominant =
                ammo || critical || medical || utilityConsumable || food ||
                (material && !materialSellOnly);

            if (consumableDominant)
            {
                c.Disposition = TradeDisposition.AdaptiveConsumable;
                c.SupplyKind = ammo ? SupplyKind.Ammo
                    : critical ? SupplyKind.Critical
                    : medical ? SupplyKind.Medical
                    : material ? SupplyKind.Material
                    : utilityConsumable ? SupplyKind.Utility
                    : SupplyKind.Other;
                c.DemandFamily = c.SupplyKind == SupplyKind.Medical
                    ? GetMedicalDemandFamily(text, tags, components)
                    : "";

                bool bulk = canonicalBulkMaterial;
                c.BaseTarget = ammo ? 16
                    : critical ? 24
                    : medical ? 24
                    : material ? (bulk ? 32 : 16)
                    : utilityConsumable ? 0
                    : 8;

                c.Criticality = critical ? 6.0
                    : ammo ? 5.0
                    : medical ? 6.0
                    : material ? 3.0
                    : utilityConsumable ? 2.5
                    : 2.0;
                c.Confidence = 0.86;
                c.Reason = ammo ? "runtime-ammo"
                    : critical ? "runtime-critical-consumable"
                    : medical ? "runtime-medical"
                    : material ? "runtime-material"
                    : utilityConsumable ? "runtime-utility-consumable"
                    : "runtime-food-consumable";
                c.AmmoFamily = GetAmmoFamily(text);
                AddCapabilities(c.CapabilityTags, text, tags, components);
                return c;
            }

            bool sellOnlyCreatureTrophyHead =
                !d.CanBeBoughtSomewhere &&
                normalizedId.EndsWith("head", StringComparison.OrdinalIgnoreCase) &&
                components.Contains("holdable") &&
                !components.Contains("wearable") &&
                !components.Contains("rangedweapon") &&
                !components.Contains("meleeweapon") &&
                !AnyExactTag(tags, "wearable", "clothing", "armor", "helmet");

            if (sellOnlyCreatureTrophyHead)
            {
                string holdReason = GetExplicitHoldReason(d, text, tags, components);
                bool onlyFallbackHold =
                    holdReason == "explicit-hold-unknown-modded-trade-item" ||
                    holdReason == "explicit-hold-unrecognized-trade-item";
                if (onlyFallbackHold)
                {
                    c.Disposition = TradeDisposition.SurplusCommodity;
                    c.SupplyKind = SupplyKind.Material;
                    c.BaseTarget = 4;
                    c.Criticality = 1.0;
                    c.Confidence = 0.92;
                    c.Reason = "sell-only-creature-trophy";
                    return c;
                }
            }

            if (durable)
            {
                c.Disposition = TradeDisposition.DurablePortfolio;
                c.SupplyKind = SupplyKind.Tool;
                c.DurableFamily = GetDurableFamily(text, d.ItemId, components);
                c.BaseTarget = 0;
                c.Criticality = refillableDurable ? 4.0 : 2.5;
                c.Confidence = c.DurableFamily.StartsWith("unknown_durable:", StringComparison.Ordinal)
                    ? 0.55
                    : 0.80;
                c.Reason = refillableDurable ? "runtime-refillable-durable" : "runtime-durable";
                c.AmmoFamily = GetAmmoFamily(text);
                AddCapabilities(c.CapabilityTags, text, tags, components);
                return c;
            }

            string semanticHold = GetExplicitHoldReason(d, text, tags, components);
            bool semanticIsFallback =
                semanticHold == "explicit-hold-unknown-modded-trade-item" ||
                semanticHold == "explicit-hold-unrecognized-trade-item";

            if (!semanticIsFallback)
            {
                c.Disposition = TradeDisposition.ProtectedHold;
                c.SupplyKind = SupplyKind.Other;
                c.BaseTarget = 0;
                c.Criticality = 0.0;
                c.Confidence = 1.0;
                c.Reason = semanticHold;
                return c;
            }

            if (!d.CanBeBoughtSomewhere)
            {
                c.Disposition = TradeDisposition.SurplusCommodity;
                c.SupplyKind = material ? SupplyKind.Material : SupplyKind.Other;
                c.BaseTarget = material ? (Any(text, BulkMaterialTerms) ? 8 : 4) : 2;
                c.Criticality = material ? 1.5 : 0.5;
                c.Confidence = material ? 0.84 : 0.74;
                c.Reason = material
                    ? "sell-only-material-or-loot"
                    : "sell-only-surplus-commodity";
                return c;
            }

            if (d.MaxStackSize > 1 && d.RecipeBacked)
            {
                c.Disposition = TradeDisposition.AdaptiveConsumable;
                c.SupplyKind = SupplyKind.Material;
                c.BaseTarget = Math.Min(16, Math.Max(4, d.MaxStackSize));
                c.Criticality = 2.0;
                c.Confidence = 0.68;
                c.Reason = "runtime-stackable-recipe-resource";
                AddCapabilities(c.CapabilityTags, text, tags, components);
                return c;
            }

            c.Disposition = TradeDisposition.ProtectedHold;
            c.SupplyKind = SupplyKind.Other;
            c.BaseTarget = 0;
            c.Criticality = 0.0;
            c.Confidence = 1.0;
            c.Reason = semanticHold;
            return c;
        }

        private static string GetExplicitHoldReason(
            TradeItemDescriptor d,
            string text,
            HashSet<string> tags,
            HashSet<string> components)
        {
            string id = d?.ItemId ?? "";
            if (d != null && d.HideInMenus && d.IsDangerous)
                return "explicit-hold-hidden-dangerous-item";

            if (Any(text, "blueprint") || components.Contains("blueprint"))
                return "explicit-hold-blueprint-or-unlock";

            if (components.Contains("terminal") ||
                Any(text, "bookof", "scripture", "templarbook"))
                return "explicit-hold-lore-or-readable";

            if (AnyTag(tags, "instrument", "hornitem", "sound") ||
                Any(text, "accordion", "guitar", "harmonica", "memehorn", "soundplayer", "buzzer"))
                return "explicit-hold-nonessential-novelty";

            if (Any(text, "stasis", "embryo", "spawner") ||
                AnyTag(tags, "huskcult"))
                return "explicit-hold-biological-or-scripted-special";

            if (AnyTag(tags, "crate", "concealed") ||
                Any(text, "contrabandcontainer", "computersystems"))
                return "explicit-hold-special-container-or-commodity";

            if (AnyTag(tags, "skillbook"))
                return "explicit-hold-skillbook";

            if (components.Contains("projectile") && !components.Contains("holdable"))
                return "explicit-hold-internal-projectile";

            if (components.Contains("itemlabel") && !components.Contains("holdable"))
                return "explicit-hold-installed-fixture";

            if (components.Contains("nametag"))
                return "explicit-hold-pet-or-identity-accessory";

            if (Any(text, "special", "vipbombing"))
                return "explicit-hold-special-event-item";

            if (components.Contains("itemcomponent") &&
                !components.Contains("repairtool") &&
                !components.Contains("rangedweapon"))
                return "explicit-hold-scripted-item";

            if (components.Contains("itemcontainer") &&
                !AnyTag(tags, "ammo", "ammunition", "material", "medical"))
                return "explicit-hold-special-container";

            return d != null && d.IsModded
                ? "explicit-hold-unknown-modded-trade-item"
                : "explicit-hold-unrecognized-trade-item";
        }

        private static bool IsProtected(string text, HashSet<string> tags)
        {
            string[] tokens = (text ?? "")
                .Split(new[] { ' ', '\t', '\r', '\n', ',', ';' }, StringSplitOptions.RemoveEmptyEntries);

            bool Starts(string prefix) => tokens.Any(t =>
                t.StartsWith(prefix, StringComparison.OrdinalIgnoreCase));

            // Avoid substring traps such as "submissionbaton" containing "mission".
            if (Starts("mission") || Starts("quest") || Starts("objective") ||
                Starts("eventitem") || Starts("campaignspecial"))
            {
                return true;
            }

            if (Any(text ?? "", "artifact", "keycard", "captainid", "idcard", "unique") ||
                AnyTag(tags, "mission", "quest", "objective", "unique", "artifact", "key"))
            {
                return true;
            }

            return false;
        }

        public static bool IsAutoManaged(ItemPrefab prefab, int manualTarget)
        {
            if (manualTarget > 0) { return true; }
            return Classify(prefab).AutoBuyEnabled;
        }

        internal static bool HasLockedRecipe(
            IEnumerable<string> recipeIds,
            Func<string, bool> isUnlocked)
        {
            if (recipeIds == null || isUnlocked == null) { return false; }
            foreach (string recipeId in recipeIds)
            {
                if (!string.IsNullOrWhiteSpace(recipeId) && !isUnlocked(recipeId))
                    return true;
            }
            return false;
        }

        internal static HashSet<string> GetUnlockRecipeIds(ItemPrefab prefab)
            => TradeItemDescriptor.FromPrefab(prefab)?.UnlockRecipeIds ??
               new HashSet<string>(StringComparer.OrdinalIgnoreCase);

        internal static HashSet<string> GetTrainingSkillIds(ItemPrefab prefab)
            => TradeItemDescriptor.FromPrefab(prefab)?.TrainingSkillIds ??
               new HashSet<string>(StringComparer.OrdinalIgnoreCase);

        internal static bool HasTeamSkillGap(
            IEnumerable<string> skillIds,
            Func<string, float> getTeamBestSkill,
            float threshold)
        {
            if (skillIds == null || getTeamBestSkill == null || threshold <= 0f) { return false; }
            foreach (string skillId in skillIds)
            {
                if (string.IsNullOrWhiteSpace(skillId)) { continue; }
                if (getTeamBestSkill(skillId) < threshold) { return true; }
            }
            return false;
        }

        public static string GetDurableFamily(ItemPrefab prefab)
            => Classify(prefab).DurableFamily;

        public static HashSet<string> GetCapabilityTags(ItemPrefab prefab)
            => Classify(prefab).CapabilityTags;

        public static string GetAmmoFamily(ItemPrefab prefab)
            => Classify(prefab).AmmoFamily;

        public static string GetDemandFamily(ItemPrefab prefab)
            => Classify(prefab).DemandFamily;

        internal static string GetDemandFamily(TradeItemDescriptor descriptor)
            => ClassifyDescriptor(descriptor).DemandFamily;

        private static string GetMedicalDemandFamily(
            string text,
            HashSet<string> tags,
            HashSet<string> components)
        {
            string value = (text ?? "") + " " + string.Join(" ", tags ?? new HashSet<string>()) + " " +
                string.Join(" ", components ?? new HashSet<string>());
            if (Any(value, BleedingTerms)) return "medical:bleeding";
            if (Any(value, BloodVolumeTerms)) return "medical:bloodloss";
            if (Any(value, AnalgesicTerms)) return "medical:analgesic";
            if (Any(value, InfectionTerms)) return "medical:infection";
            if (Any(value, StabilizationTerms)) return "medical:stabilization";
            if (Any(value, AntidoteTerms)) return "medical:antidote";
            if (Any(value, RadiationTerms)) return "medical:radiation";
            if (Any(value, StimulantTerms)) return "medical:stimulant";
            return "medical:other";
        }

        private static bool IsStrongPortableStorage(
            TradeItemDescriptor d,
            string text,
            HashSet<string> tags,
            HashSet<string> components)
        {
            if (d == null || components == null || tags == null) return false;

            // "mobilecontainer" is a strong content-side promise that this is portable
            // inventory, unlike generic crate/locker/container tags used by installed
            // submarine/outpost fixtures. Do not require a Holdable component: several
            // real mods implement portable boxes through MeleeWeapon/Pickable behavior
            // while still exposing ItemContainer + mobilecontainer.
            bool container = components.Contains("itemcontainer");
            bool mobileContainer = AnyExactTag(tags, "mobilecontainer");
            bool portableSemantic =
                AnyExactTag(tags, "smallitem", "tool") ||
                components.Contains("pickable") ||
                components.Contains("holdable") ||
                components.Contains("meleeweapon");

            return container && mobileContainer && portableSemantic;
        }

        private static string GetDurableFamily(
            string text,
            string itemId,
            HashSet<string> components)
        {
            components ??= new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            if (Any(text, "extinguisher")) return "fire_extinguisher";
            if (components.Contains("repairtool")) return "repair_tool";
            if (components.Contains("rangedweapon")) return "weapon";
            if (components.Contains("sonar")) return "scanner";
            if (components.Contains("linktoolcomponent")) return "utility_tool";
            if (components.Contains("minimap")) return "utility_tool";
            if (components.Contains("remotecontroller")) return "utility_tool";
            if (components.Contains("holdable") && components.Contains("connectionpanel") &&
                (components.Contains("powertransfer") || components.Contains("repairable")))
                return "utility_tool";
            if (Any(text, "advancedarmorhelmetoptic", "night_vision_goggles", "nightvisiongoggles",
                         "threat_analyzer", "electriciansgoggles"))
            {
                return "helmet_optic";
            }
            if (Any(text, "advancedarmoremfieldgenerator")) return "armor_module_emfield";
            if (Any(text, "advancedarmorplate", "advancedarmorexosuitplate")) return "armor_module_plate";
            if (Any(text, "flashlight")) return "utility_tool";
            if (Any(text, "wrench", "screwdriver", "repairtool")) return "repair_tool";
            if (Any(text, "weldingtool")) return "welding_tool";
            if (Any(text, "plasmacutter", "cutter")) return "cutting_tool";
            if (Any(text, "divingsuit", "exosuit", "deepdiving")) return "diving_suit";
            if (Any(text, "divingmask")) return "diving_mask";
            if (Any(text, "prosthetic")) return "prosthetic";
            if (Any(text, "shield", "hardhat", "helmet", "bodyarmor", "ballisticarmor", "armor", "armour")) return "armor";
            if (components.Contains("wearable") || Any(text, "uniform", "clothes", "cap", "headset", "goggles", "wearable")) return "personal_gear";
            if (Any(text, "healthscanner", "scanner", "handheldsonar", "sonarbeacon", " sonar")) return "scanner";
            if (Any(text, "medpod")) return "medical_device";
            if (Any(text, "scope")) return "weapon_accessory";
            if (Any(text, "underwaterscooter", "scooter")) return "mobility";
            if (Any(text, "oxygentank")) return "oxygen_tank";
            if (Any(text, "weldingfueltank")) return "welding_fuel_tank";
            if (Any(text, "batterycell")) return "battery_cell";
            if (Any(text, "weapon", "rangedweapon", "gun", "rifle", "pistol", "revolver", "shotgun",
                    "smg", "launcher", "stunbaton", "stungun", "melee", "knife", "sword", "axe"))
                return "weapon";
            if (Any(text, "toolbelt", "toolbox", "crowbar", "mobileradio", "radio",
                    "translator", "itemfinder", "reactorpda")) return "utility_tool";
            return "unknown_durable:" + (itemId ?? "");
        }

        private static string GetAmmoFamily(string text)
        {
            string value = text ?? "";
            if (Any(value, "pulselaser", "pulse_laser")) return "pulselaser";
            if (Any(value, "depthcharge", "depthdecoy", "boardingpod")) return "depthcharge";
            if (Any(value, "mgturret", "machinegunturret", "machinegunammo")) return "mgturret";
            if (Any(value, "357round", ".357", "357ammo")) return "357";
            if (Any(value, "45pistolammo", "45ammo", "4510mag", "45acp", "45cal")) return "45";
            if (Any(value, "9mmammo", "9mmpistolammo", "9mmsmgmag", "9x19", "9mmmag")) return "9mm";

            foreach (string family in new[]
            {
                "shotgun", "smg", "rifle", "revolver", "pistol", "harpoon",
                "coilgun", "railgun", "chaingun"
            })
            {
                if (value.IndexOf(family, StringComparison.OrdinalIgnoreCase) >= 0) return family;
            }
            return "";
        }

        private static void AddCapabilities(
            HashSet<string> caps,
            string text,
            HashSet<string> tags,
            HashSet<string> components)
        {
            components ??= new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            string joined = text + " " + string.Join(" ", tags);
            if (components.Contains("repairtool")) caps.Add("repair");
            if (components.Contains("rangedweapon")) caps.Add("ranged");
            if (components.Contains("sonar")) caps.Add("scanner");
            if (components.Contains("linktoolcomponent")) caps.Add("wiring");
            if (components.Contains("minimap")) caps.Add("navigation");
            if (components.Contains("remotecontroller")) caps.Add("remote_control");
            if (components.Contains("holdable") && components.Contains("connectionpanel")) caps.Add("wiring");
            if (Any(joined, "medpod")) caps.Add("medical_support");
            if (Any(joined, "scope")) caps.Add("ranged_support");
            if (Any(joined, "wrench", "screwdriver", "repair")) caps.Add("repair");
            if (Any(joined, "welding")) caps.Add("welding");
            if (Any(joined, "plasmacutter", "cutting", "cutter")) caps.Add("cutting");
            if (Any(joined, "diving", "pressure")) caps.Add("diving");
            if (Any(joined, "oxygen")) caps.Add("oxygen");
            if (Any(joined, "scooter", "mobility")) caps.Add("mobility");
            if (Any(joined, "stun", "shock", "electric")) caps.Add("stun");
            if (Any(joined, "advancedarmorhelmetoptic", "night_vision", "nightvision", "goggles")) caps.Add("vision");
            if (Any(joined, "armor", "armour", "ballistic") && !caps.Contains("vision")) caps.Add("armor");
            if (Any(joined, "scanner", "sonar")) caps.Add("scanner");
            if (Any(joined, "prosthetic")) caps.Add("prosthetic");
            if (Any(joined, "explosive", "grenade", "launcher")) caps.Add("explosive");
            if (Any(joined, "rifle", "pistol", "revolver", "shotgun", "smg", "gun", "weapon")) caps.Add("ranged");
            if (Any(joined, "melee", "crowbar", "knife", "sword", "axe")) caps.Add("melee");
        }
    }
}
