# EA depleted-fuel SMG magazine warning — decision V1

Target:
- Enhanced Armaments 1.45
- Barotrauma 1.15.34.1

## Runtime observation

Both the content-only and LuaCs/code-layer dedicated-server probes start successfully, but the game emits two warnings while resolving the item variant `smgmagazinedepletedfuel`.

The warning claims inherited fabrication quantities might be ambiguous.

## File-level audit

Current vanilla:
- `smgmagazine` fabrication has one steel and no output amount attribute.
- the vanilla depleted-fuel variant inherits from `smgmagazine`.

Current EA:
- replaces `smgmagazine` with an explicit `amount="2"` fabrication recipe;
- explicitly gives steel `amount="2"`;
- replaces `smgmagazinedepletedfuel`;
- both depleted-fuel Fabricate blocks contain `<Clear />`;
- the new depleted-fuel fabrication recipe explicitly has output `amount="2"` and steel `amount="2"`;
- its recycle recipe explicitly has output `amount="2"` and a `smgammo amount="2"` input.

Therefore the final EA definition already expresses the intended quantities explicitly.

## Decision

**Do not add a QYZ recipe override.**

The warning is retained as an upstream initialization/variant-resolution warning, not treated as a current collection blocker.

Adding another full prefab override would:
- create an additional maintenance surface;
- increase identifier/order risk;
- duplicate a definition that is already explicit in the final EA XML.

## Local runtime gate

When Windows is available, perform one concrete behavior check:
1. inspect the depleted-fuel SMG magazine fabrication recipe;
2. fabricate it once;
3. recycle a low-condition magazine once;
4. verify displayed material counts and produced quantity match the current EA definition.

Only patch if actual runtime behavior differs from the final file-level definition.
