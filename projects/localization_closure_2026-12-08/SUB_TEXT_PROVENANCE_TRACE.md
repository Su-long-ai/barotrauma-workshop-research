# .sub residual provenance enrichment

The .sub scanner now records, for every player-visible English/Chinese hit:
- internal submarine name;
- XML element/tag type;
- identifier when present;
- IgnoreLocalization state;
- source file and text.

This does not relax any localization gate. It makes small residuals directly actionable and distinguishes rendered ItemLabel literals from submarine descriptions/template metadata.
