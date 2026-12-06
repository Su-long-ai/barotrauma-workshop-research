# Candidate and Support Closure Policy

## Root candidate rule

The merged dual-leaderboard universe remains the **only source of root gameplay mods**:

- Top Rated All Time top 1000.
- Total Unique Subscribers top 1000.
- 1,488 unique root Workshop IDs after union.

A standalone gameplay/content/QOL mod may enter the collection as a root only if its base mod is in this 1,488-ID universe.

## Support closure rule

A root mod may bring along support items that are outside the 1,488 root universe when they are directly tied to that root.

Allowed support closure:
- hard dependencies and frameworks;
- author-declared Required items;
- localization / Chinese translation packs;
- compatibility patches;
- current fixed forks or hotfixes whose purpose is to keep the selected root working;
- optional official/author-linked support modules needed for the selected root's intended functionality.

These support items are **not independent candidates**. Their inclusion authority comes from an in-pool root.

## Not automatically allowed

The following do not become eligible just because a root mentions them:
- unrelated recommended gameplay mods;
- collections/bundles containing the root;
- broad “works well with” suggestions;
- successor mods that substantially replace the original with a new independent gameplay direction, unless explicitly treated as a repair/replacement of the selected root;
- dependencies-of-a-support-pack that are merely other supported targets rather than runtime prerequisites.

## Examples

- ConditionBarsForInteractionLabels is a 1,488 root. A current fixed fork may be used as its support/fix even if the fix is outside 1,488.
- Kubek Advanced AI is a 1,488 root. A Chinese translation pack outside 1,488 is allowed as support, provided it actually matches the current Kubek version.
- Enhanced Armaments is a 1,488 root. A current EA-only Chinese patch outside 1,488 is allowed and may be preferable to a broad integrated translation bundle.
- A random weapon pack recommended on Enhanced Armaments' page does not become a candidate merely because it is recommended.

## Practical consequence

The root universe stays bounded at 1,488, but the final installed collection can contain more than 1,488-universe IDs because direct support closure is allowed.

Track every pool-external support item with:
- RootWorkshopId
- SupportWorkshopId
- SupportType
- Evidence/relationship
- Current-version status
- Load-order requirement
