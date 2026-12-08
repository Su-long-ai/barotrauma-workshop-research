# Code-UI false-positive review — 2026-12-08

Reviewed against specialist-route source/package evidence after the 275-target full audit.

- AI Gear Up 3851478070: 22/22 native Simplified-Chinese text keys; scanner hits are TextManager.Get expressions. Language gate cleared, Windows client/Kubek behavior gate retained.
- Fake Mission 3844806077: sole scanner literal is an internal map/style diagnostic. Language code gate cleared; campaign reward exactly-once behavior gate retained.
- Time of Sins 3776732396: narrowed hits are Chinese or expression fragments. Language code gate cleared; isolated-route overlap gate retained.

No change to real code-language blockers such as Kubek, Crew Health Display, Item Finder, Oxygen Reloader, Neurotrauma Guide, NG Logger, or Sellable Submarines.
