# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Owners of a Proxon ventilation unit with heat pump (FWT, optionally the T300 hot-water module) who run Home Assistant and
install the integration through HACS. Many different homes: different numbers of rooms (up to 20), with or without the
hot-water module, CO₂ sensor or cooling, local network or Proxon server. The page "Proxon" is used both on a phone (quick
check and adjustment, often one-handed) and on a wall-mounted tablet seen by the whole household.

## Product Purpose

Replace the manufacturer's app inside Home Assistant: see at a glance whether everything runs, how warm the rooms and the
hot water are, and change targets, ventilation level and automatic functions safely. Success: a household member glancing at
the wall tablet knows within three seconds that the unit runs fine, how warm the water is and how warm the rooms are.

## Positioning

Built around how this specific unit works (air paths through the heat exchanger, the hot-water tank's charge and minutes of
showering, room targets as base value plus offset), not a generic smart-home dashboard of entity tiles.

## Operating Context

Home Assistant panel (custom web component, shadow DOM) on phones (bottom tab bar), tablets and desktops, light and dark.
Values arrive every 10 seconds; every write is read back from the unit and can take up to a minute on the hot-water module.

## Capabilities and Constraints

- Tabs: Home, Energy, Settings. Three priorities on Home, in this order: is everything running (status/fault), hot water,
  room temperatures.
- No sliders or drag gestures for set points (a swipe while scrolling once changed the hot-water target): − and + only.
- Must adapt to any number of rooms and to missing parts (no T300, no CO₂, no cooling) without empty holes.
- Two existing looks the user can switch under Configure: Liquid Glass (default) and Soft; a third look is planned for 1.1.
- German and English UI.

## Brand Commitments

No logos, images or texts of the manufacturer's app. Product name "Proxon Control" (may need to change if the manufacturer asks).

## Evidence on Hand

Real values from the user's unit (diagnostics downloads, screenshots in the conversation). Room names in diagnostics are
redacted; no other users' data is available. Do not invent energy history or prices.

## Product Principles

1. Safe before clever: no accidental changes to a heating system.
2. Answer the household's questions (warm enough? enough hot water? all fine?), not show registers.
3. Works for every home: any room count, optional modules, phone and wall tablet.
4. Honest status: a fault or pending write is visible, estimates are labelled as estimates.

## Accessibility & Inclusion

Readable from a distance on a wall tablet; text contrast at least 4.5:1 including small labels; touch targets at least 44 px;
reduced motion respected.
