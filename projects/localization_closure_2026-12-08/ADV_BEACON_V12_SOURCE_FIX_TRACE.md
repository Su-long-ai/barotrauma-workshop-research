# ADV Beacon v1.2 source-generation correction

The preceding syntax-fix commit still serialized the replacement line array as one comma-joined Lua line. This commit corrects that source-generation mistake before re-running acceptance.

The implementation now contains six normal Lua statements for the Orange-Line formatter. No test result from the malformed source is accepted as localization evidence.
