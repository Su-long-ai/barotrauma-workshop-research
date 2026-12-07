# World-route feedback — New Wrecks visible English

Status: runtime PASS, localization gated.

Global adversarial .sub scan found the following high-confidence player-visible fields in Workshop 2184257427:

- `Wrecks/Orca2_WreckedM.sub` — ItemLabel.Text: `Ballast Level`
- `Wrecks/Typhon2_Wrecked2.sub` — ItemLabel.Text: `ERROR!`
- `Wrecks/Berilia_Wrecked2.sub` — Submarine.description: `Berilia is one of the biggest cargo ships on Europa. Its two engines and three ballasts require a copious amount of power to operate, and keeping the machinery in good working condition is a handful for even a moderately large crew.`
- `Wrecks/Berilia_Wrecked2.sub` — ItemLabel.Text: `error`
- `Wrecks/Berilia_Wrecked2.sub` — ItemLabel.Text: `dialogbleeding`
- `Wrecks/50L1-TUD3_Wrecked.sub` — ItemLabel.Text: `Battery`
- `Wrecks/50L1-TUD3_Wrecked.sub` — ItemLabel.Text: `Reactor`
- `Wrecks/50L1-TUD3_Wrecked.sub` — ItemLabel.Text: `Discharge Coil`
- `Wrecks/50L1-TUD3_Wrecked.sub` — ItemLabel.Text: `Made By: Kaileris`
- `Wrecks/50L1-TUD3_Wrecked.sub` — ItemLabel.Text: `follow the clown`
- `Wrecks/Camel_Wrecked2.sub` — Submarine.description: `Easily identified by its two humps, the CML (Cargo & Medical Logistics) submarine is best known as the Camel. The Camel has an extensive medic bay and ample cargo space, but it handles flooding poorly. The front ballast tank is a liability, and some less-liked crew members may have found an untimely death in an 'accident' there. Trivia: The two humps were added for easier cargo loading as well as retrieval if a transport mission went awry.`
- `Wrecks/Camel_Wrecked2.sub` — ItemLabel.Text: `Toggle signal in`
- `Wrecks/Camel_Wrecked2.sub` — ItemLabel.Text: `>There's been reports of a...`
- `Wrecks/Mule_Wrecked.sub` — Submarine.description: `Mule is a dredger submarine model, utilized in mining, construction, and wreck salvaging operations. These days it is a common practice for outpost shipyards to refit Mules into lightweight Transport class vessels, suitable for broader applications.`
- `Wrecks/Orca_Wrecked1.1.sub` — Submarine.description: `With a relatively high top speed and fantastic ascent and descent characteristics due to her 3 large ballast tanks, Orca class subs are agile vessels, let down only by their small compliment of weapons, unreliable engine and reactors with a greater than average hunger for fuel.`
- `Wrecks/Orca_Wrecked1.1.sub` — ItemLabel.Text: `ERROR`
- `Wrecks/Orca_Wrecked1.1.sub` — LinkedSubmarine.description: `With a relatively high top speed and fantastic ascent and descent characteristics due to her 3 large ballast tanks, Orca class subs are agile vessels, let down only by their small compliment of weapons, unreliable engine and reactors with a greater than average hunger for fuel.`
- `Wrecks/Humpback_Wrecked2.sub` — Submarine.description: `A former military vessel, WH4-L3 'Humpback' has been outfitted to withstand most of the dangers in deep Europa. Her relatively high velocity is offset by low maneuverability. As she's still boasting an older model reactor, power needs to be supplemented by a backup battery array or the crew will find themselves unable to run all of the new equipment.`
- `Wrecks/Remora_WreckedM.sub` — ItemLabel.Text: `lights`
- `Wrecks/Luoti-S_Wrecked.sub` — Submarine.description: `The Luoti-S is a scout class variant of the Luoti submarine. It is cheaper, fits more cargo, but has less turret hardpoints, no discharge coils and no depth charge tube, yet still sports a scouting drone and it's "Silent Running Mode" allowing the submarine to follow or move around the creatures of Europa mostly unnoticed. DISCLAIMER: Silent Running does not make you invisible nor compensate for bad piloting!`
- `Wrecks/Luoti-S_Wrecked.sub` — ItemLabel.Text: `BLINK`
- `Wrecks/Luoti-S_Wrecked.sub` — ItemLabel.Text: `EXTERIOR LIGHTS`
- `Wrecks/Luoti-S_Wrecked.sub` — ItemLabel.Text: `OFF`
- `Wrecks/Azimuth_Wrecked2.sub` — ItemLabel.Text: `NOBODY IS COMING TO SAVE US`
- `Wrecks/Azimuth_Wrecked2.sub` — ItemLabel.Text: `atleast they wont maul me alive...`
- `Wrecks/R-29_Wrecked2.sub` — Submarine.description: `R-29 is a heavyweight transport ship. While not terribly well armed against Europa's underwater denizens, it has been retrofitted with two powerful electric discharge coils. Original design by rav2n.`
- `Wrecks/R-29_Wrecked2.sub` — ItemLabel.Text: `showlighting`
- `Wrecks/R-29_Wrecked2.sub` — ItemLabel.Text: `dialogcombatretreating`
- `Wrecks/Structure_Wrecked.sub` — ItemLabel.Text: `Welcome to s---`
- `Wrecks/Herja_Wrecked3.sub` — Submarine.description: `With its varied weaponry, Herja submarines are equipped for encounters against most expected and unexpected run-ins with the denizens of Europa. A reliable workhorse in the Coalition fleet. If a monster nest has been cleared nearby, chances are high that it was a Herja that did the deed.`
- `Wrecks/Typhon_Wrecked1.1.sub` — ItemLabel.Text: `ERROR!`
- `Wrecks/Dugong_Wrecked1.1.sub` — ItemLabel.Text: `HANDLE WITH CARE`
- `Wrecks/Dugong_Wrecked1.1.sub` — ItemLabel.Text: `EXPLOSIVES`
- `Wrecks/Winterhalter_Wrecked.sub` — Submarine.description: `Originally manufactured by Archsteel Yards in New Iapetus, Winterhalter submarines were only in production for a year until they were acquired by the Coalition for research purposes. Many surviving models come equipped with an onboard research laboratory, and they are heavily armed.`
- `Wrecks/Winterhalter_Wrecked.sub` — ItemLabel.Text: `error`
- `Wrecks/WreckShuttles/Typhon_Wrecked1.2.sub` — ItemLabel.Text: `ERROR!`
- `Wrecks/WreckShuttles/Orca_Wrecked1.2.sub` — Submarine.description: `With a relatively high top speed and fantastic ascent and descent characteristics due to her 3 large ballast tanks, Orca class subs are agile vessels, let down only by their small compliment of weapons, unreliable engine and reactors with a greater than average hunger for fuel.`

Requested route closure: translate or override only the confirmed display/interaction literals; do not touch internal entity names. After closure, rerun the isolated NEW_WRECKS profile and global content gate.

Evidence: `global_compat/sub_text/SUB_VISIBLE_TEXT_V1.json`.
