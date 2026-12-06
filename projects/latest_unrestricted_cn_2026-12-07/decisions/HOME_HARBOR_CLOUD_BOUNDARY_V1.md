# Home & Harbor cloud boundary V1

Target: Barotrauma 1.15.34.1 / Steam DLC app 3714450.

## Proven from the current Windows dedicated-server installation

The anonymous dedicated-server package contains:
- `Data/dlc_catalog.xml`;
- Home & Harbor catalog entry with `appid="3714450"`;
- `hascontentpackage="true"`;
- base-game code/documentation paths that understand Home & Harbor features, including outpost claiming and singularity/reactor synchronization;
- official DLC Companion Update localization files, including Simplified Chinese.

Official DLC localization key comparison:
- English DLC text keys: **761**.
- Simplified Chinese DLC text keys: **761**.
- English keys covered by Simplified Chinese: **761/761**.
- missing Simplified Chinese keys: **0**.

## Not present in the anonymous dedicated package

The scanned `Content/ContentPackages` directory exposed only `Vanilla.xml`.
The catalog nevertheless marks Home & Harbor as having its own content package.

Therefore the cloud anonymous server can prove that the current executable understands the DLC and ships its official localization surface, but it cannot prove entitlement-dependent installation/loading of the actual Home & Harbor content package.

## Local gate

When the user's Steam account/PC reconnects, the remaining DLC checks are narrowly:
1. Steam reports Home & Harbor owned/installed.
2. The DLC content package is present/loaded by the client.
3. A fresh campaign with DLC enabled generates/loads correctly with Neutral V3.
4. Home & Harbor-specific content (outpost ownership/building/Descendants/singularity-related content as applicable) is reachable without mod errors.

Do not treat official Simplified-Chinese DLC text coverage as a blocker: the 1.15.34.1 dedicated package has exact 761/761 key parity for the audited DLC localization file.
