# Dependency Closure V3 — root pool + support closure

## Rule

Independent/root mods must come from the fixed 1,488 dual-board universe.

Pool-external support is allowed when directly anchored to an eligible root:
- dependency/framework;
- translation/localization;
- compatibility patch;
- fixed fork/hotfix;
- directly required support module.

## Verified support closure

| Root | Root ID | Support | Support ID | Pool status | Current assessment |
|---|---:|---|---:|---|---|
| ConditionBarsForInteractionLabels | 3471496395 | ConditionBarsForInteractionLabels (Fixed) | 3847124130 | outside 1,488 | valid fixed-fork support; requires LuaCs; isolate in A1 because current reports are mixed |
| BetterHealthUI (Rework) | 3231293294 | BetterHealthUI (Rework) CN Patch | 3638836658 | outside 1,488 | valid direct CN support; load root then patch |
| Neurotrauma CS | 3744761298 | NeurotraumaCS汉化补丁 | 3848073208 | outside 1,488 | valid current CN support; use in separate deep-medical profile |
| Kubek Advanced AI | 3822006749 | Kubek's AI 简体中文汉化 3.2.10 | 3831027736 | outside 1,488 | direct support but stale: patch targets 3.2.10 / game 1.13.5, root has moved on |
| Enhanced Armaments | 2764968387 | Enhanced Armaments 中文补丁完全汉化 | 3074834899 | outside 1,488 | direct clean dependency but stale (2023); not preferred |
| Enhanced Armaments | 2764968387 | 老虎脱粒机汉化组整合包 | 2861028841 | inside 1,488 | current fallback/source; broad Required-items graph means use exact-download/local mirror rather than normal dependency pull |
| Barotraumatic | 2518816103 | Barotraumatic汉化 | 3073925793 | inside 1,488 | valid current test translation; place above root |

## Framework notes

- LuaCsForBarotrauma 2559634234 remains the active framework root.
- old Cs For Barotrauma 2795927223 is pool-external support in principle, but is not needed under the current Companion Update LuaCs plugin model.
- do not add unnecessary support merely because it is allowed.

## Operational consequences

1. ConditionBars is no longer rejected because its fix is outside the root pool.
2. BetterHealthUI is no longer language-blocked.
3. Neurotrauma CS is no longer language-blocked; it remains optional because it is a large medical overhaul.
4. Kubek AI remains held only because the currently found Chinese patch is version-mismatched.
5. Enhanced Armaments keeps the current integrated translation bundle/local-mirror fallback because the direct standalone EA patches found so far are older.

## Guardrail

Support closure is not a loophole for adding arbitrary mods.

A support item must have a clear edge:

`eligible root -> dependency / translation / compatibility / fix`

If that edge cannot be stated and evidenced, the item must qualify as a root from the 1,488 universe instead.
