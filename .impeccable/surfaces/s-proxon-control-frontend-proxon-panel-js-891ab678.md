---
version: 1
slug: "s-proxon-control-frontend-proxon-panel-js-891ab678"
primary_target: "custom_components/proxon_control/frontend/proxon-panel.js"
related_targets: []
---

# Surface: page "Proxon", third look (1.1 draft)

Scope: an alternative look for the existing panel (Home, Energy, Settings), switchable under Configure. Mode: Operate.
Audience and job: Proxon owners of many kinds; phone (quick check, one hand) and wall tablet (household glance).
Priorities on Home: is everything running, hot water, room temperatures. Constraints: − and + only, any room count,
optional modules, German/English. Draft only; implementation in 1.1.

## Direction contract

THESIS: The house as a wall of rails, like a streaming start page: one row per job (rooms, functions, unit), the focused tile
grows and tells its details while the rest steps back. Refuses the uniform grid of equal entity tiles.
OWN-WORLD: near-black blue-grey ground, tiles tinted by their own temperature (cool blue-grey to warm amber), one amber
accent only on the focused tile's border and the primary action; condensed tall display face for numbers and row titles,
quiet sans for labels; small tracked uppercase for rail links, never as eyebrows.
STORY: the household sees "Alles läuft", how much hot water is left and which room is off target; one tap on a room shows
its target with − and +.
FIRST VIEWPORT: rail left (Home, Energy, Settings); status headline top left in display type with mode, level and outside;
hot-water tank as the hero picture top right (fill = charge, minutes of showering); below the rails ROOMS (focused room
expanded with − and +), FUNCTIONS (on = filled), UNIT (four air temperatures). Primary action: boost ventilation.
FORM: chosen by the user from the hand (challenger pop-culture-shelf-streaming-title-card-wall, adopted over its verdict), seed:02f336ce52d83442.
FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
