# Localization handoff — Anomalous Artefacts

Root: **3169653196 Anomalous Artefacts 1.0.53**  
Existing support: **2861028841 老虎脱粒机汉化组整合**  
World runtime evidence: **47891678071**.

The current aggregate translation is useful but incomplete:
- root English keys: 593
- aggregate overlap: 546 (92.07%)
- entries with actual Chinese among those: 541 (91.23%)
- 47 root keys are absent from the aggregate, and another 5 overlapping keys have non-Han values; audit 52 potential visible residues in total.

Important missing examples include:
- `aadocobjectlcasses`
- `entityname/description.faradayartifact`
- `nasonovartifact`
- `psychosisartifact`
- `skyholderartifact`
- `thermalartifact`
- `scp_aa409bliss`
- `scp_aacigarette`
- `scp_aacoagulant`
- `scp_aaheavyhazmat`
- `scp_aalaidlawsuit`
- `scp_aamedblueprint`
- `scp_aap345`
- `scp_aascavbodytransform{,2,3}`
- `scp_aastarpodium`
- `scp_aathorn`
- `scp_aatransmutator`
- `scp_coriumleaklight/sarco`
- `scp_nervegrow`
- `scp_toxplant2/3`.

Requested closure:
1. treat 2861028841 as upstream AA translation support;
2. create a QYZ AA delta containing **only current root keys absent from that support**;
3. preserve placeholders/newlines exactly;
4. do not duplicate or replace the aggregate's existing translations;
5. keep the dedicated QYZ EA translation layers above the aggregate, because 2861028841 also conditionally supplies EA text and the dedicated EA route already has 100% visible coverage.

Evidence:
- `cloud_anomalous_current/ANOMALOUS_CN_COVERAGE_V1.json`
- `cloud_anomalous_current/RUNTIME_SUMMARY.json`
