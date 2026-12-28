// The room card's name up to 2.4.0, for dashboards that already use "custom:proxon-room-card". The integration "proxon" (HA Proxon FWT 2.0
// Modbus) has a card of the same name and uses it on its own page: panel.py leaves this file out where that integration is set up.
customElements.whenDefined("proxon-control-room-card").then(Card => {
  if (!customElements.get("proxon-room-card")) customElements.define("proxon-room-card", class extends Card {});
});
