# ADV Beacon v1.2 syntax-fix trace

The first v1.2 runtime attempt completed 12/12 game rounds but the support Lua failed to parse before execution.

Root cause: the generated dynamic Orange-Line pattern was truncated in the committed source, leaving an unfinished Lua string. This was a build/source-generation defect, not a runtime localization miss.

This commit repairs the source directly. The same 12-round acceptance workflow is re-run; no translation scope or matching policy is widened.
