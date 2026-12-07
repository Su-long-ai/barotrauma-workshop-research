# DDA Simplified-Chinese source audit V1

Source revision: `b1b0f9eddc373d03e2521b8e820e1e15c9bb893a`

## Registered localization

DDA registers six localization files: Simplified Chinese + English main text, Gunsmith text, and configuration text. The manifest writes `text/Chinese.xml`, while the repository path is `text/chinese.xml`; this is one of four case-sensitive path mismatches in the package.

## Identifier parity

- Main Simplified-Chinese text: **2,687 unique localization tags**.
- Main English text: **3,101 unique localization tags**.
- Raw tag-set comparison: **414 English tags absent from CN**, while CN has **20 tags absent from English**.
- Gunsmith UI: **464 vs 464**, exact identifier parity.
- Config UI: **15 vs 15**, exact identifier parity.

Raw main-text parity is not equivalent to player-visible coverage because the files contain legacy/test identifiers and many modular parts can be named by framework/UI logic.

Against the **1,296 currently defined top-level item identifiers**:
- Simplified Chinese has a direct `entityname.*` for **1,055** items and a direct `entitydescription.*` for **880**.
- English has direct names for **1,051** and descriptions for **871**.
- CN therefore is not simply an older subset of English; on current item identifiers it is slightly ahead in direct name/description coverage.
- **236 current item identifiers** have neither a direct CN name nor description; English has **245** such identifiers. A large share of the samples are Gunsmith internals such as receivers, barrels, stocks and grips, so they require UI/runtime visibility review rather than automatic rejection.

## Decision impact

DDA is **Chinese-capable but not yet proven player-visible-complete**. Gunsmith/config parity is strong evidence in its favor. Keep it in OPTIONAL_ISOLATED and perform a focused UI/runtime sweep for the 236 direct-unlocalized current identifiers before any MAIN promotion.
