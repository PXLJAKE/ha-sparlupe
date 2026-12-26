/*
 * Sparlupe page.
 *
 * Plain web component without a build step: small, fast and easy to audit.
 * It only talks to Home Assistant through the sparlupe/* commands.
 */

const TEXT = {
  de: {
    tabs: { overview: "Übersicht", devices: "Geräte", swap: "Tauschen" },
    loading: "Sparlupe liest gerade die Werte des letzten Jahres. Das dauert beim ersten Mal einen Moment.",
    noData: "Es gibt noch keine vollständige Nacht mit Messwerten. Schau morgen noch einmal vorbei.",
    failed: "Das hat nicht geklappt:",
    knownTitle: (p) => `Du kennst ${p} % deiner Grundlast`,
    knownIntro: "Die Grundlast läuft Tag und Nacht im Hintergrund. Je mehr Geräte du anlegst, desto kleiner wird der graue Teil.",
    base: "Grundlast",
    known: "Bekannt",
    unknown: "Noch unbekannt",
    more: (n) => `${n} weitere Geräte`,
    kwhYear: "kWh im Jahr",
    costYear: "im Jahr",
    costHint: (solar) => (solar ? "Kosten mit deiner PV gerechnet" : "Kosten zum vollen Strompreis"),
    tooMuch: "Deine Geräte ergeben zusammen mehr als die Grundlast. Meistens hängt dann ein Gerät hinter einem anderen, das schon gemessen wird. Trage das beim Gerät unter „Mehr“ ein.",
    addDevice: "Gerät anlegen",
    trendTitle: "Wird die Grundlast kleiner?",
    trendIntro: (w) => `Durchschnittliche Leistung in Watt pro Woche. Typisch über alle Nächte: ${w} W.`,
    trendWait: "Sobald zwei Wochen gemessen sind, siehst du hier den Verlauf.",
    valueTitle: "So viel ist eine gesparte kWh wert",
    valueIntro: (unit) => `${unit} für ein Gerät, das immer läuft.`,
    valueFeed: (v) => ` An sonnigen Tagen ist es weniger, weil du den Strom sonst für ${v} eingespeist hättest.`,
    valueEstimate: (d) => `Von deiner PV gibt es erst ${d} Tage mit Messwerten. Die übrigen Monate sind geschätzt und werden nach und nach ersetzt.`,
    pricesTitle: "Deine Preise",
    tariff: "Strompreis",
    feedIn: "Einspeisung",
    solarSize: "PV-Anlage",
    change: "Ändern",
    tariffIn: (u) => `Strompreis in ${u} je kWh`,
    feedInIn: (u) => `Einspeisevergütung in ${u} je kWh`,
    solarSizeIn: "Größe der PV-Anlage in kWp",
    solarSizeHint: "Leer lassen, wenn du sie nicht kennst. Dann schätzt Sparlupe sie aus deinen Messwerten.",
    averageValue: (v) => `Im Jahresdurchschnitt ist eine gesparte kWh bei dir ${v} wert.`,
    whyTitle: (v) => `Warum ${v} und nicht der volle Strompreis?`,
    why: (price, feed, v) => `Ohne Sonne kaufst du den Strom für ${price}. So viel spart dann jede kWh. Kommt dein Strom gerade aus PV oder Akku, wird der gesparte Strom am Ende eingespeist und bringt dir nur ${feed}. Über alle Stunden des Jahres ergibt das für dieses Gerät ${v}.`,
    how: "So wird gerechnet",
    howBase: (a, b, n) => `Sparlupe sucht die vier ruhigsten Stunden deines Tages (bei dir ${a} bis ${b} Uhr) und nimmt dort den Durchschnitt. Angezeigt wird der mittlere Wert der letzten 14 Nächte, insgesamt sind ${n} Nächte gemessen. So zählen auch die Pausen von Kühlschränken richtig mit. Geräte, die nur manchmal laufen, werden vorher abgezogen.`,
    howValue: "Sparlupe spielt ein Jahr Stunde für Stunde zweimal durch: einmal so, wie es ist, und einmal mit weniger Verbrauch. Zuerst wird Sonnenstrom genutzt, dann der Akku, dann das Netz. Der Unterschied auf der Stromrechnung ist der Wert der gesparten kWh.",
    check: (p) => ` Zur Probe: Der nachgerechnete Netzbezug liegt ${p} % ${"%s"} deinem Stromzähler.`,
    checkOver: "über",
    checkUnder: "unter",
    devicesTitle: "Deine Geräte",
    devicesIntro: "Der Anteil an der Grundlast ist ein Durchschnitt, Pausen sind eingerechnet.",
    noDevices: "Noch keine Geräte. Lege das erste an, zum Beispiel deinen Kühlschrank.",
    otherDevice: "Messsteckdose steckt jetzt woanders",
    otherDeviceHint: "Du hast nur eine Messsteckdose? Miss ein Gerät ein paar Tage lang, steck sie dann ans nächste und tippe hier. Die alte Messung bleibt erhalten.",
    quality: {
      none: "Noch keine Messwerte",
      manual: "Nach deiner Angabe",
      rough: (h) => `Grob, erst ${h} Stunden gemessen`,
      usable: (h) => `Brauchbar, ${Math.floor(h / 24)} Tage gemessen`,
      good: (h) => `Gut, ${Math.floor(h / 24)} Tage gemessen`,
      very_good: (h) => `Sehr gut, ${Math.floor(h / 24)} Tage gemessen`,
    },
    perYear: "im Jahr",
    edit: "Bearbeiten",
    compare: "Neues Gerät vergleichen",
    swapHeading: "Lohnt sich ein neues Gerät?",
    swapIntro: "Trage vom neuen Gerät den Verbrauch vom Energielabel und den Preis ein. Sparlupe rechnet aus, ab wann es sich bezahlt macht.",
    noSwap: "Noch kein Vergleich angelegt.",
    needDevice: "Lege zuerst das alte Gerät an.",
    swapTitle: (a) => `${a} tauschen?`,
    savedYear: (m) => `${m} im Jahr gespart`,
    noSaving: "Keine Ersparnis",
    verdict: {
      yes: (y) => `Ja, der Tausch lohnt sich. Das neue Gerät ist nach ${y} bezahlt.`,
      borderline: (y) => `Knapp. Das neue Gerät ist erst nach ${y} bezahlt. Sinnvoll, wenn das alte ohnehin bald ersetzt werden muss.`,
      no: (y) => `Nein, nur wegen des Stroms lohnt es sich nicht. Das neue Gerät wäre erst nach ${y} bezahlt.`,
      no_saving: "Das neue Gerät spart nichts gegenüber dem alten.",
    },
    waiting: "Sobald das alte Gerät eine Stunde lang gemessen ist, siehst du hier das Ergebnis.",
    manyYears: "mehr als 30 Jahren",
    years: (n) => (n === 0 ? "weniger als einem Jahr" : `rund ${n} ${n === "1" ? "Jahr" : "Jahren"}`),
    oldUse: "Bisher, hochgerechnet",
    newUse: "Neu",
    labelPlus: (k, e) => `Neu, ${k} kWh laut Label ${e < 0 ? "−" : "+"} ${Math.abs(e)} % im Alltag`,
    price: "Kaufpreis",
    valueSaved: "Wert je gesparter kWh",
    withoutSolar: "Ohne PV wären es",
    stillRough: "Das Ergebnis ist noch grob. Nach ein paar Tagen Messung wird es verlässlicher.",
    summerHint: "Kühlgeräte brauchen im Sommer mehr. Mit einer zweiten Messung an warmen Tagen wird das Ergebnis genauer.",
    curve: (c) => `Gewinn in ${c} nach dem Kauf`,
    today: "heute",
    yearShort: "J.",
    paid: "bezahlt",
    name: "Name",
    namePlaceholder: "z. B. Kühlschrank Küche",
    kind: "Wie läuft das Gerät?",
    kinds: {
      cooling: "Kühlschrank oder Gefriertruhe",
      always: "Läuft immer (Server, Router …)",
      sometimes: "Läuft nur manchmal (Waschmaschine, Klima …)",
    },
    sensor: "Welcher Sensor misst es?",
    sensorSearch: "Sensor suchen …",
    noSensor: "Kein Sensor, ich kenne die kWh im Jahr",
    sensorHint: "Hier stehen alle Sensoren für Watt und kWh, für die Home Assistant Werte speichert.",
    manual: "Verbrauch in kWh im Jahr",
    from: "Hängt daran seit",
    to: "Bis",
    fromHint: "Leer lassen, wenn das Gerät schon immer an diesem Sensor hängt.",
    toHint: "Leer lassen, wenn es noch daran hängt.",
    earlier: "Frühere Messungen",
    remove: "Entfernen",
    extraOptions: "Mehr",
    parent: "Wird schon mitgemessen von",
    parentNone: "Keinem anderen Gerät",
    parentHint: "Zum Beispiel ein Router an einer Steckdosenleiste, die selbst gemessen wird. So zählt er nicht doppelt.",
    oldDevice: "Altes Gerät",
    newName: "Neues Gerät",
    newKwh: "Verbrauch laut Energielabel in kWh im Jahr",
    newPrice: (c) => `Kaufpreis in ${c}`,
    newPriceHint: "Muss das alte Gerät ohnehin weg? Dann trage nur den Aufpreis zum billigsten Ersatz ein.",
    extra: "Zuschlag für den Alltag in %",
    extraHint: "Kühlgeräte brauchen zu Hause im Schnitt 16 % mehr als auf dem Label (Stiftung Warentest).",
    save: "Speichern",
    cancel: "Abbrechen",
    del: "Löschen",
    confirmDelete: "Wirklich löschen?",
    errors: {
      sensor_in_use: "Dieser Sensor gehört schon zu einem anderen Gerät. Trage ein, seit wann er an diesem hier hängt.",
      circle: "Die beiden Geräte können sich nicht gegenseitig enthalten.",
      invalid: "Bitte prüfe deine Eingaben.",
      name: "Gib dem Gerät einen Namen.",
      source: "Wähle einen Sensor oder trage die kWh im Jahr ein.",
      range: "„Bis“ muss nach „seit“ liegen.",
      numbers: "Trage Name, Verbrauch und Preis ein.",
      tariff: "Trage deinen Strompreis ein.",
    },
    menu: "Menü",
  },
  en: {
    tabs: { overview: "Overview", devices: "Devices", swap: "Replace" },
    loading: "Sparlupe is reading the values of the last year. This takes a moment the first time.",
    noData: "There is no complete night with measurements yet. Come back tomorrow.",
    failed: "That did not work:",
    knownTitle: (p) => `You know ${p}% of your base load`,
    knownIntro: "The base load runs in the background day and night. The more devices you add, the smaller the grey part gets.",
    base: "Base load",
    known: "Known",
    unknown: "Still unknown",
    more: (n) => `${n} more devices`,
    kwhYear: "kWh per year",
    costYear: "per year",
    costHint: (solar) => (solar ? "Cost with your solar system included" : "Cost at the full electricity price"),
    tooMuch: "Together your devices add up to more than the base load. Usually one device is behind another one that is measured already. Enter that at the device under “More”.",
    addDevice: "Add device",
    trendTitle: "Is the base load getting smaller?",
    trendIntro: (w) => `Average power in watts per week. Typical over all nights: ${w} W.`,
    trendWait: "The history appears here after two weeks of measurements.",
    valueTitle: "What a saved kWh is worth",
    valueIntro: (unit) => `${unit} for a device that always runs.`,
    valueFeed: (v) => ` It is less on sunny days, because you would have sold that electricity for ${v}.`,
    valueEstimate: (d) => `There are only ${d} days of measurements from your solar system. The other months are estimated and get replaced over time.`,
    pricesTitle: "Your prices",
    tariff: "Electricity",
    feedIn: "Feed-in",
    solarSize: "Solar system",
    change: "Change",
    tariffIn: (u) => `Electricity price in ${u} per kWh`,
    feedInIn: (u) => `Feed-in rate in ${u} per kWh`,
    solarSizeIn: "Size of the solar system in kWp",
    solarSizeHint: "Leave empty if you do not know it. Sparlupe then estimates it from your measurements.",
    averageValue: (v) => `On average over the year a saved kWh is worth ${v} to you.`,
    whyTitle: (v) => `Why ${v} and not the full electricity price?`,
    why: (price, feed, v) => `Without sun you buy electricity for ${price}, so that is what each kWh saves. When your electricity comes from the solar system or the battery, the saved electricity ends up being sold and only earns you ${feed}. Over all hours of the year this comes to ${v} for this device.`,
    how: "How this is calculated",
    howBase: (a, b, n) => `Sparlupe looks for the four quietest hours of your day (${a}:00 to ${b}:00 for you) and takes their average. The page shows the median of the last 14 nights, ${n} nights are measured in total. This way the breaks of refrigerators count correctly. Devices that only run sometimes are taken out first.`,
    howValue: "Sparlupe plays a year hour by hour twice: once as it is and once with less consumption. Solar power is used first, then the battery, then the grid. The difference on the electricity bill is the value of the saved kWh.",
    check: (p) => ` As a check: the calculated grid consumption is ${p}% ${"%s"} your electricity meter.`,
    checkOver: "above",
    checkUnder: "below",
    devicesTitle: "Your devices",
    devicesIntro: "The share of the base load is an average, breaks included.",
    noDevices: "No devices yet. Add the first one, for example your fridge.",
    otherDevice: "Measuring plug is somewhere else now",
    otherDeviceHint: "Only one measuring plug? Measure a device for a few days, plug it in at the next one and tap here. The old measurement is kept.",
    quality: {
      none: "No measurements yet",
      manual: "As entered by you",
      rough: (h) => `Rough, only ${h} hours measured`,
      usable: (h) => `Usable, ${Math.floor(h / 24)} days measured`,
      good: (h) => `Good, ${Math.floor(h / 24)} days measured`,
      very_good: (h) => `Very good, ${Math.floor(h / 24)} days measured`,
    },
    perYear: "per year",
    edit: "Edit",
    compare: "Compare a new device",
    swapHeading: "Does a new device pay off?",
    swapIntro: "Enter the consumption from the energy label and the price of the new device. Sparlupe works out when it pays off.",
    noSwap: "No comparison yet.",
    needDevice: "Add the old device first.",
    swapTitle: (a) => `Replace ${a}?`,
    savedYear: (m) => `${m} saved per year`,
    noSaving: "No saving",
    verdict: {
      yes: (y) => `Yes, replacing it pays off. The new device is paid for after ${y}.`,
      borderline: (y) => `Borderline. The new device is only paid for after ${y}. It makes sense if the old one has to go soon anyway.`,
      no: (y) => `No, not for the electricity alone. The new device would only be paid for after ${y}.`,
      no_saving: "The new device does not save anything compared to the old one.",
    },
    waiting: "The result appears here once the old device was measured for an hour.",
    manyYears: "more than 30 years",
    years: (n) => (n === 0 ? "less than a year" : `about ${n} ${n === "1" ? "year" : "years"}`),
    oldUse: "So far, projected",
    newUse: "New",
    labelPlus: (k, e) => `New, ${k} kWh on the label ${e < 0 ? "−" : "+"} ${Math.abs(e)}% in everyday use`,
    price: "Price",
    valueSaved: "Value per saved kWh",
    withoutSolar: "Without solar it would be",
    stillRough: "The result is still rough. It gets more reliable after a few days of measuring.",
    summerHint: "Refrigerators use more in summer. A second measurement on warm days makes the result more accurate.",
    curve: (c) => `Gain in ${c} after buying`,
    today: "today",
    yearShort: "y",
    paid: "paid for",
    name: "Name",
    namePlaceholder: "e.g. kitchen fridge",
    kind: "How does the device run?",
    kinds: {
      cooling: "Fridge or freezer",
      always: "Always on (server, router …)",
      sometimes: "Only sometimes (washing machine, air conditioner …)",
    },
    sensor: "Which sensor measures it?",
    sensorSearch: "Search sensor …",
    noSensor: "No sensor, I know the kWh per year",
    sensorHint: "This lists all sensors for watts and kWh that Home Assistant keeps a history for.",
    manual: "Consumption in kWh per year",
    from: "Connected since",
    to: "Until",
    fromHint: "Leave empty if the device has always been on this sensor.",
    toHint: "Leave empty if it is still connected.",
    earlier: "Earlier measurements",
    remove: "Remove",
    extraOptions: "More",
    parent: "Already measured by",
    parentNone: "No other device",
    parentHint: "For example a router on a power strip that is measured itself. This way it does not count twice.",
    oldDevice: "Old device",
    newName: "New device",
    newKwh: "Consumption on the energy label in kWh per year",
    newPrice: (c) => `Price in ${c}`,
    newPriceHint: "Does the old device have to go anyway? Then enter only the extra cost over the cheapest replacement.",
    extra: "Extra for everyday use in %",
    extraHint: "At home refrigerators use 16% more than on the label on average (Stiftung Warentest).",
    save: "Save",
    cancel: "Cancel",
    del: "Delete",
    confirmDelete: "Really delete?",
    errors: {
      sensor_in_use: "This sensor already belongs to another device. Enter since when it is connected to this one.",
      circle: "The two devices can not contain each other.",
      invalid: "Please check your entries.",
      name: "Give the device a name.",
      source: "Choose a sensor or enter the kWh per year.",
      range: "“Until” has to be after “since”.",
      numbers: "Enter name, consumption and price.",
      tariff: "Enter your electricity price.",
    },
    menu: "Menu",
  },
};

const STYLE = `
:host { display: block; min-height: 100vh; background: var(--primary-background-color); color: var(--primary-text-color);
  font-family: var(--ha-font-family-body, Roboto, "Noto Sans", sans-serif); font-size: 16px; line-height: 1.45; -webkit-font-smoothing: antialiased;
  --blue: #257de0; --grey: #8b9198; --soft: var(--secondary-text-color); --line: var(--divider-color, #e6e8ea); }
:host([dark]) { --blue: #338ced; --grey: #8d949b; }
* { box-sizing: border-box; }
header { display: flex; align-items: center; gap: 8px; min-height: 56px; padding: 0 16px; background: var(--app-header-background-color, var(--primary-background-color)); color: var(--app-header-text-color, var(--primary-text-color)); }
header h1 { font-size: 20px; font-weight: 500; margin: 0; }
.menu { display: none; background: none; border: 0; color: inherit; width: 44px; height: 44px; margin-left: -10px; cursor: pointer; }
:host([narrow]) .menu { display: block; }
nav { display: flex; gap: 4px; padding: 0 16px; border-bottom: 1px solid var(--line); }
nav button { background: none; border: 0; border-bottom: 3px solid transparent; color: var(--soft); font: inherit; padding: 12px; cursor: pointer; }
nav button[aria-selected="true"] { color: var(--primary-text-color); font-weight: 600; border-color: var(--blue); }
main { max-width: 1200px; margin: 0 auto; padding: 20px 16px 64px; display: grid; gap: 16px; }
.two { display: grid; gap: 16px; grid-template-columns: repeat(auto-fit, minmax(min(100%, 420px), 1fr)); }
.card { background: var(--card-background-color, #fff); border-radius: 16px; padding: 22px 24px; min-width: 0; }
h2 { font-size: 20px; font-weight: 600; margin: 0 0 4px; line-height: 1.3; }
p { margin: 0; } .soft { color: var(--soft); } .gap { margin-top: 16px; }
.facts { display: flex; flex-wrap: wrap; gap: 6px 28px; margin-top: 14px; } .facts b { font-weight: 600; }
svg { display: block; width: 100%; height: auto; overflow: visible; } svg text { font-family: inherit; font-size: 15px; fill: var(--primary-text-color); }
svg .m { fill: var(--soft); font-size: 13px; }
:host([compact]) .chart text { font-size: 23px; } :host([compact]) .chart .m { font-size: 21px; } svg .b { font-weight: 600; }
details { margin-top: 14px; } summary { cursor: pointer; color: var(--soft); min-height: 28px; } details p { margin-top: 8px; color: var(--soft); max-width: 75ch; }
.btn { font: inherit; font-weight: 600; background: var(--blue); color: #fff; border: 0; border-radius: 10px; min-height: 44px; padding: 8px 18px; cursor: pointer; }
.btn.plain { background: none; color: var(--primary-text-color); border: 1px solid var(--line); } .btn.danger { background: none; color: var(--error-color, #c62828); padding: 8px 0; margin-right: auto; }
.btn[disabled] { opacity: .5; cursor: default; }
button:focus-visible, input:focus-visible, select:focus-visible, summary:focus-visible { outline: 2px solid var(--blue); outline-offset: 2px; }
.bar { display: flex; flex-wrap: wrap; gap: 10px 12px; align-items: center; margin-top: 18px; }
.row { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 2px 16px; width: 100%; text-align: left; background: none; border: 0; border-top: 1px solid var(--line); padding: 13px 0; font: inherit; color: inherit; cursor: pointer; }
.row.static { cursor: default; } .row b { font-weight: 600; overflow-wrap: anywhere; } .row .n { text-align: right; font-variant-numeric: tabular-nums; } .row .soft { font-size: 14px; }
.list { margin-top: 14px; }
.stack { display: flex; height: 28px; gap: 2px; margin: 18px 0 6px; } .stack i { display: block; border-radius: 4px; min-width: 3px; }
.big { font-size: clamp(30px, 5vw, 42px); font-weight: 600; line-height: 1.15; margin: 10px 0 8px; letter-spacing: -.01em; }
.kv { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 8px 20px; margin: 16px 0 0; } .kv dt { margin: 0; } .kv dd { margin: 0; font-weight: 600; text-align: right; font-variant-numeric: tabular-nums; }
.swap { display: grid; gap: 28px 48px; grid-template-columns: repeat(auto-fit, minmax(min(100%, 400px), 1fr)); }
.prices { display: flex; flex-wrap: wrap; gap: 14px 24px; align-items: center; justify-content: space-between; } .prices .facts { margin-top: 6px; }
.note { background: color-mix(in srgb, var(--warning-color, #f2a600) 14%, transparent); border-radius: 10px; padding: 12px 14px; margin-top: 16px; }
dialog { border: 0; border-radius: 16px; padding: 0; width: min(560px, calc(100vw - 24px)); max-height: calc(100dvh - 32px); background: var(--card-background-color, #fff); color: var(--primary-text-color); }
dialog::backdrop { background: rgba(0, 0, 0, .45); } form { padding: 22px 24px; display: grid; gap: 16px; }
label, .field { display: grid; gap: 6px; } label > span, .field > span { font-weight: 600; } small { color: var(--soft); font-size: 14px; line-height: 1.4; }
input:not([type="radio"]), select { font: inherit; width: 100%; min-height: 44px; padding: 8px 12px; border: 1px solid var(--grey); border-radius: 10px; background: transparent; color: inherit; }
select option { background: var(--card-background-color, #fff); color: var(--primary-text-color); }
.pick { border: 1px solid var(--line); border-radius: 10px; max-height: 232px; overflow: auto; } .pick label { display: grid; grid-template-columns: auto minmax(0, 1fr) auto; gap: 10px; align-items: center; padding: 9px 12px; cursor: pointer; } .pick label > span { font-weight: 400; overflow-wrap: anywhere; }
.pick label:has(:checked) { background: color-mix(in srgb, var(--blue) 14%, transparent); }
.pair { display: grid; gap: 16px; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); align-items: start; } .err { color: var(--error-color, #c62828); font-weight: 600; } .err:empty { display: none; }
.end { display: flex; gap: 10px; justify-content: flex-end; flex-wrap: wrap; }
[hidden] { display: none !important; }
`;

const KINDS = ["cooling", "always", "sometimes"];
const COLUMNS_FROM = 640;

function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
}

/** Text for a datetime-local field, in the time zone of the browser. */
function toField(seconds) {
  if (seconds === null || seconds === undefined) return "";
  const d = new Date(seconds * 1000);
  const two = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())}T${two(d.getHours())}:${two(d.getMinutes())}`;
}

const fromField = (text) => (text ? new Date(text).getTime() / 1000 : null);

class SparlupePanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._tab = "overview";
    this._report = { status: "loading" };
    this._sensors = [];
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    this.toggleAttribute("dark", Boolean(hass.themes?.darkMode));
    if (first) this._start();
  }

  set narrow(narrow) {
    this.toggleAttribute("narrow", Boolean(narrow));
  }

  set panel(_panel) {}

  connectedCallback() {
    this._timer = setInterval(() => document.hidden || this._load(), 300000);
    this._resize = new ResizeObserver(() => {
      const wide = this.clientWidth >= COLUMNS_FROM;
      if (wide !== this._wide) {
        this._wide = wide;
        this.toggleAttribute("compact", !wide);
        if (this._hass) this._render();
      }
    });
    this._resize.observe(this);
    if (this._hass) this._load();
  }

  disconnectedCallback() {
    clearInterval(this._timer);
    clearTimeout(this._again);
    this._resize.disconnect();
  }

  _start() {
    this.t = (this._hass.locale?.language || this._hass.language || "en").startsWith("de") ? TEXT.de : TEXT.en;
    this.shadowRoot.innerHTML = `<style>${STYLE}</style>
      <header><button class="menu" aria-label="${this.t.menu}"><svg viewBox="0 0 24 24" width="24"><path fill="currentColor" d="M3 6h18v2H3zm0 5h18v2H3zm0 5h18v2H3z"/></svg></button><h1>Sparlupe</h1></header>
      <nav role="tablist"></nav><main></main><dialog></dialog>`;
    this.shadowRoot.querySelector(".menu").addEventListener("click", () =>
      this.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true })));
    this.shadowRoot.addEventListener("click", (event) => this._click(event));
    this._dialog = this.shadowRoot.querySelector("dialog");
    this._render();
    this._load();
  }

  async _load() {
    clearTimeout(this._again);
    try {
      this._show(await this._hass.callWS({ type: "sparlupe/report" }));
    } catch (err) {
      this._show({ status: "error", error: err.message || String(err) });
    }
    if (this._report.status === "loading") this._again = setTimeout(() => this._load(), 2000);
  }

  _show(report) {
    this._report = report;
    this._render();
  }

  // --- numbers ---------------------------------------------------------------------

  _num(value, digits = 0) {
    if (value === null || value === undefined) return "–";
    return new Intl.NumberFormat(this._hass.locale?.language || "en", { maximumFractionDigits: digits }).format(value);
  }

  _money(value, digits = 0) {
    if (value === null || value === undefined) return "–";
    return new Intl.NumberFormat(this._hass.locale?.language || "en", {
      style: "currency", currency: this._report.currency || "EUR", minimumFractionDigits: digits, maximumFractionDigits: digits,
    }).format(value);
  }

  get _symbol() {
    return new Intl.NumberFormat(this._hass.locale?.language || "en", { style: "currency", currency: this._report.currency || "EUR" })
      .formatToParts(0).find((part) => part.type === "currency").value;
  }

  get _cents() {
    return ["EUR", "USD", "CHF", "GBP", "AUD", "CAD", "NZD"].includes(this._report.currency);
  }

  get _centUnit() {
    return { EUR: "Cent", CHF: "Rappen", GBP: "Pence" }[this._report.currency] || "Cent";
  }

  _perKwh(value, digits = 0) {
    if (value === null || value === undefined) return "–";
    return this._cents ? `${this._num(value * 100, digits)} ${this._centUnit}` : this._money(value, digits || 2);
  }

  // --- page ------------------------------------------------------------------------

  _render() {
    const root = this.shadowRoot;
    root.querySelector("nav").innerHTML = Object.entries(this.t.tabs).map(([key, label]) =>
      `<button role="tab" aria-selected="${key === this._tab}" data-tab="${key}">${label}</button>`).join("");
    const r = this._report;
    let html;
    if (r.status === "loading") html = `<div class="card">${this.t.loading}</div>`;
    else if (r.status === "error") html = `<div class="card"><b>${this.t.failed}</b> ${esc(r.error)}</div>`;
    else if (this._tab === "overview") html = this._overview(r);
    else if (this._tab === "devices") html = this._devices(r);
    else html = this._swap(r);
    root.querySelector("main").innerHTML = html;
  }

  _overview(r) {
    const { t } = this;
    if (!r.base) return `<div class="card"><p>${t.noData}</p><div class="bar"><button class="btn" data-add>${t.addDevice}</button></div></div>`;
    const b = r.base;
    const check = r.value?.check;
    const probe = check === null || check === undefined ? "" :
      t.check(this._num(Math.abs(check * 100))).replace("%s", check < 0 ? t.checkUnder : t.checkOver);
    return `<section class="card"><h2>${t.knownTitle(this._num(b.known_share))}</h2><p class="soft">${t.knownIntro}</p>
        ${this._wide ? this._flow(r) : this._stack(r)}
        <div class="facts"><span><b>${this._num(b.kwh_year)}</b> ${t.kwhYear}</span>${b.cost_year === null ? "" : `<span><b>${this._money(b.cost_year)}</b> ${t.costYear}</span><span class="soft">${t.costHint(r.has_solar)}</span>`}</div>
        ${b.too_much ? `<p class="note">${t.tooMuch}</p>` : ""}
        <div class="bar"><button class="btn" data-add>${t.addDevice}</button></div>
        <details><summary>${t.how}</summary><p>${t.howBase(b.quiet_from, b.quiet_to, b.nights)}</p></details></section>
      ${this._prices(r)}<div class="two">${r.value ? `<section class="card"><h2>${t.valueTitle}</h2><p class="soft">${t.valueIntro(this._cents ? this._centUnit : r.currency)}${r.has_solar ? t.valueFeed(this._perKwh(r.feed_in)) : ""}</p>${r.has_solar ? `<p class="gap"><b>${t.averageValue(this._perKwh(r.value.average))}</b></p>` : ""}
        ${this._bars(r.value.months)}
        ${r.has_solar && r.value.solar_days < 350 ? `<p class="soft gap">${t.valueEstimate(r.value.solar_days)}</p>` : ""}
        <details><summary>${t.how}</summary><p>${t.howValue}${probe}</p></details></section>` : ""}
      <section class="card"><h2>${t.trendTitle}</h2>${b.trend.length > 1 ? `<p class="soft">${t.trendIntro(this._num(b.year_watts))}</p>${this._trend(b.trend)}` : `<p class="soft">${t.trendWait}</p>`}</section></div>`;
  }

  _prices(r) {
    const { t } = this;
    return `<section class="card prices"><div><h2>${t.pricesTitle}</h2><div class="facts"><span>${t.tariff} <b>${this._perKwh(r.price, 2)}</b></span>
      ${r.has_solar ? `<span>${t.feedIn} <b>${this._perKwh(r.feed_in, 2)}</b></span>${r.pv_kwp ? `<span>${t.solarSize} <b>${this._num(r.pv_kwp, 2)} kWp</b></span>` : ""}` : ""}</div></div>
      <button class="btn plain" data-prices>${t.change}</button></section>`;
  }

  /** Devices with a share in the base load, largest first, the smallest ones together. */
  _parts(r) {
    const all = r.devices.filter((d) => d.watts >= 1).sort((a, b) => b.watts - a.watts);
    if (all.length <= 9) return all;
    const rest = all.slice(8);
    return [...all.slice(0, 8), { name: this.t.more(rest.length), watts: rest.reduce((s, d) => s + d.watts, 0) }];
  }

  _flow(r) {
    const { t } = this;
    const parts = this._parts(r);
    const b = r.base;
    const total = Math.max(b.known + b.unknown, 1);
    const scale = 270 / total;
    const [x1, x2, x3, top] = [170, 500, 830, 34];
    const knownH = b.known * scale;
    const unknownH = b.unknown * scale;
    const unknownY = top + knownH + (b.known && b.unknown ? 34 : 0);
    const band = (a, ya, c, yc, h, color) => {
      const m = (a + c) / 2;
      return `<path d="M${a},${ya}C${m},${ya} ${m},${yc} ${c},${yc}V${yc + h}C${m},${yc + h} ${m},${ya + h} ${a},${ya + h}Z" fill="${color}" opacity=".22"/>`;
    };
    let y = top;
    let out = top;
    let right = "";
    for (const part of parts) {
      const h = part.watts * scale;
      const box = Math.max(h, 24);
      const mid = y + box / 2;
      const name = part.name.length > 28 ? `${part.name.slice(0, 27)}…` : part.name;
      right += `${band(x2 + 14, out, x3, mid - h / 2, h, "var(--blue)")}<rect x="${x3}" y="${mid - h / 2}" width="14" height="${Math.max(h, 1.5)}" rx="2" fill="var(--blue)"/>
        <text x="${x3 + 26}" y="${mid + 5}">${esc(name)}</text><text class="b" x="1150" y="${mid + 5}" text-anchor="end">${this._num(part.watts)} W</text>`;
      out += h;
      y += box + 6;
    }
    const height = Math.max(y, unknownY + Math.max(unknownH, 20), top + total * scale) + 8;
    const mid = top + (total * scale) / 2;
    return `<svg class="gap" viewBox="0 0 1150 ${height}" role="img" aria-label="${t.base} ${this._num(b.watts)} W, ${t.known} ${this._num(b.known)} W, ${t.unknown} ${this._num(b.unknown)} W">
      <text x="0" y="${mid}" style="font-size:30px" class="b">${this._num(b.watts)} W</text><text class="m" x="0" y="${mid + 22}">${t.base}</text>
      <rect x="${x1}" y="${top}" width="14" height="${total * scale}" rx="3" fill="var(--primary-text-color)" opacity=".75"/>
      ${b.known ? `${band(x1 + 14, top, x2, top, knownH, "var(--blue)")}<rect x="${x2}" y="${top}" width="14" height="${Math.max(knownH, 2)}" rx="3" fill="var(--blue)"/><text class="b" x="${x2}" y="${top - 11}">${t.known}: ${this._num(b.known)} W</text>${right}` : ""}
      ${b.unknown ? `${band(x1 + 14, top + knownH, x2, unknownY, unknownH, "var(--grey)")}<rect x="${x2}" y="${unknownY}" width="14" height="${Math.max(unknownH, 2)}" rx="3" fill="var(--grey)"/><text class="b" x="${x2 + 28}" y="${unknownY + unknownH / 2 + (unknownH < 24 ? 10 : 6)}">${t.unknown}: ${this._num(b.unknown)} W</text>` : ""}</svg>`;
  }

  _stack(r) {
    const { t } = this;
    const b = r.base;
    const parts = this._parts(r);
    const line = (name, watts, grey) => `<div class="row static"><b${grey ? ' class="soft"' : ""}>${esc(name)}</b><span class="n"><b>${this._num(watts)} W</b></span></div>`;
    return `<p class="big">${this._num(b.watts)} W</p><div class="stack" aria-hidden="true">${b.known ? `<i style="flex:${b.known};background:var(--blue)"></i>` : ""}${b.unknown ? `<i style="flex:${b.unknown};background:var(--grey);opacity:.5"></i>` : ""}</div>
      <div class="facts" style="margin:0 0 12px"><span>${t.known}: <b>${this._num(b.known)} W</b></span><span class="soft">${t.unknown}: ${this._num(b.unknown)} W</span></div>
      ${parts.map((p) => line(p.name, p.watts)).join("")}${b.unknown ? line(t.unknown, b.unknown, true) : ""}`;
  }

  _bars(months) {
    const names = Array.from({ length: 12 }, (_, i) =>
      new Intl.DateTimeFormat(this._hass.locale?.language || "en", { month: "short" }).format(new Date(2026, i, 15)).replace(".", "").slice(0, 3));
    const top = Math.max(...months.filter((m) => m !== null), 0.01);
    return `<svg class="gap chart" viewBox="0 0 604 230" role="img" aria-label="${this.t.valueTitle}"><line x1="0" x2="604" y1="200" y2="200" stroke="var(--line)"/>${months.map((m, i) => {
      if (m === null) return "";
      const h = Math.max(4, (m / top) * 165);
      const x = i * 50.4 + 7;
      const label = this._cents ? this._num(m * 100) : this._num(m, 2);
      return `<path d="M${x},200v${4 - h}q0,-4 4,-4h28q4,0 4,4v${h - 4}z" fill="var(--blue)"><title>${names[i]}: ${this._perKwh(m)}</title></path><text class="b" x="${x + 18}" y="${192 - h}" text-anchor="middle">${label}</text><text class="m" x="${x + 18}" y="221" text-anchor="middle">${names[i]}</text>`;
    }).join("")}</svg>`;
  }

  _trend(points) {
    const values = points.map((p) => p[1]);
    // The axis starts at 0, so that a small change does not look like a big one.
    const step = [10, 20, 50, 100, 200, 500, 1000, 2000, 5000].find((s) => Math.max(...values) / s <= 4) || 10000;
    const max = Math.ceil(Math.max(...values, 1) / step) * step;
    const x = (i) => 46 + (i / (points.length - 1)) * 540;
    const y = (v) => 194 - (v / max) * 170;
    // Day numbers count from 0001-01-01, day 719163 is 1970-01-01.
    const date = (day) => new Intl.DateTimeFormat(this._hass.locale?.language || "en", { day: "numeric", month: "short", timeZone: "UTC" }).format(new Date((day - 719163) * 86400000));
    let svg = "";
    for (let v = 0; v <= max; v += step) svg += `<line x1="46" x2="586" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)"/><text class="m" x="38" y="${y(v) + 4}" text-anchor="end">${this._num(v)}</text>`;
    const last = points.length - 1;
    return `<svg class="gap chart" viewBox="0 0 604 230" role="img" aria-label="${this.t.trendTitle}">${svg}
      <polyline points="${points.map((p, i) => `${x(i)},${y(p[1])}`).join(" ")}" fill="none" stroke="var(--blue)" stroke-width="2.5" stroke-linejoin="round"/>
      ${points.map((p, i) => `<circle cx="${x(i)}" cy="${y(p[1])}" r="${i === last ? 6 : 10}" fill="${i === last ? "var(--blue)" : "transparent"}"><title>${date(p[0])}: ${this._num(p[1])} W</title></circle>`).join("")}
      <text class="b" x="${x(last)}" y="${y(values[last]) - 14}" text-anchor="end">${this._num(values[last])} W</text>
      <text class="m" x="46" y="221">${date(points[0][0])}</text><text class="m" x="586" y="221" text-anchor="end">${date(points[last][0])}</text></svg>`;
  }

  _qualityText(d) {
    const q = this.t.quality[d.quality];
    return typeof q === "function" ? q(d.hours) : q;
  }

  _devices(r) {
    const { t } = this;
    const moving = r.devices.some((d) => d.sources.some((s) => s.start && !s.end));
    const sorted = [...r.devices].sort((a, b) => (b.watts ?? -1) - (a.watts ?? -1));
    return `<section class="card"><h2>${t.devicesTitle}</h2><p class="soft">${r.devices.length ? t.devicesIntro : t.noDevices}</p>
      <div class="bar"><button class="btn" data-add>${t.addDevice}</button>${moving ? `<button class="btn plain" data-moved>${t.otherDevice}</button>` : ""}</div>
      ${moving ? `<p class="soft gap">${t.otherDeviceHint}</p>` : ""}
      <div class="list">${sorted.map((d) => `<button class="row" data-edit="${esc(d.id)}" title="${t.edit}"><b>${esc(d.name)}</b><span class="n"><b>${d.watts === null ? "–" : `${this._num(d.watts, d.watts < 10 ? 1 : 0)} W`}</b></span>
        <span class="soft">${this._qualityText(d)}</span><span class="n soft">${d.kwh_year === null ? "" : `${this._num(d.kwh_year)} kWh${d.cost_year === null ? "" : `, ${this._money(d.cost_year)}`} ${t.perYear}`}</span></button>`).join("")}</div></section>`;
  }

  _swap(r) {
    const { t } = this;
    const cards = r.devices.flatMap((d) => d.alternatives.map((a) => this._swapCard(r, d, a)));
    return `<section class="card"><h2>${t.swapHeading}</h2><p class="soft">${r.devices.length ? t.swapIntro : t.needDevice}</p>
      <div class="bar">${r.devices.length ? `<button class="btn" data-compare>${t.compare}</button>` : `<button class="btn" data-add>${t.addDevice}</button>`}</div></section>${cards.join("")}${this._prices(r)}`;
  }

  _swapCard(r, d, a) {
    const { t } = this;
    const edit = `<div class="bar"><button class="btn plain" data-option="${esc(d.id)}|${esc(a.id)}">${t.edit}</button></div>`;
    if (!a.verdict) return `<section class="card"><h2>${esc(t.swapTitle(d.name))}</h2><p class="soft">${t.waiting}</p>${edit}</section>`;
    const years = a.years === null ? null : a.years > 30 ? t.manyYears : t.years(a.years < 1 ? 0 : this._num(a.years, a.years < 10 ? 1 : 0));
    const verdict = t.verdict[a.verdict];
    return `<section class="card"><h2>${esc(t.swapTitle(d.name))}</h2><p class="soft">${esc(a.name)}</p><div class="swap"><div>
        <p class="big">${a.verdict === "no_saving" ? t.noSaving : t.savedYear(this._money(a.money))}</p>
        <p>${typeof verdict === "function" ? verdict(years) : verdict}</p>
        <dl class="kv"><dt>${t.oldUse}</dt><dd>${this._num(d.kwh_year)} kWh</dd>
          <dt>${a.extra ? t.labelPlus(this._num(a.kwh), a.extra) : t.newUse}</dt><dd>${this._num(a.real_kwh)} kWh</dd>
          <dt>${t.price}</dt><dd>${this._money(a.price)}</dd>
          ${a.value === null ? "" : `<dt>${t.valueSaved}</dt><dd>${this._perKwh(a.value)}</dd>`}
          ${r.has_solar && a.money > 0 ? `<dt>${t.withoutSolar}</dt><dd>${this._money(a.money_without_solar)}</dd>` : ""}</dl>
        ${r.has_solar && a.value !== null ? `<details><summary>${t.whyTitle(this._perKwh(a.value))}</summary><p>${t.why(this._perKwh(r.price, 2), this._perKwh(r.feed_in, 2), this._perKwh(a.value))}</p></details>` : ""}
        ${["rough", "usable"].includes(d.quality) ? `<p class="soft gap">${t.stillRough}</p>` : d.kind === "cooling" && d.quality === "good" ? `<p class="soft gap">${t.summerHint}</p>` : ""}${edit}</div>
      ${a.verdict === "no_saving" ? "" : `<div><p class="soft">${t.curve(esc(this._symbol))}</p>${this._curve(a)}</div>`}</div></section>`;
  }

  _curve(a) {
    const { t } = this;
    const span = a.years > 9 ? Math.min(30, Math.ceil(a.years * 1.3)) : 10;
    const end = a.money * span - a.price;
    const low = -a.price;
    const high = Math.max(end, a.price * 0.25);
    const raw = (high - low) / 4;
    const unit = 10 ** Math.floor(Math.log10(Math.max(raw, 1)));
    const step = [1, 2, 2.5, 5, 10].map((s) => s * unit).find((s) => s >= raw) || raw;
    const min = Math.floor(low / step) * step;
    const max = Math.ceil(high / step) * step;
    const x = (year) => 56 + (year / span) * 520;
    const y = (money) => 224 - ((money - min) / (max - min || 1)) * 200;
    let svg = "";
    for (let v = min; v <= max + step / 2; v += step) svg += `<line x1="56" x2="576" y1="${y(v)}" y2="${y(v)}" stroke="${Math.abs(v) < step / 100 ? "var(--grey)" : "var(--line)"}"/><text class="m" x="48" y="${y(v) + 4}" text-anchor="end">${this._num(Math.abs(v) < step / 100 ? 0 : v)}</text>`;
    const every = span <= 10 ? 2 : 5;
    for (let year = 0; year <= span; year += every) svg += `<text class="m" x="${x(year)}" y="250" text-anchor="middle">${year ? `${year} ${t.yearShort}` : t.today}</text>`;
    const paid = a.years !== null && a.years <= span;
    return `<svg class="gap chart" viewBox="0 0 604 258" role="img" aria-label="${t.curve(esc(this._symbol))}">${svg}
      <line x1="${x(0)}" y1="${y(low)}" x2="${x(span)}" y2="${y(end)}" stroke="var(--blue)" stroke-width="2.5" stroke-linecap="round"/>
      ${paid ? `<circle cx="${x(a.years)}" cy="${y(0)}" r="7" fill="var(--blue)" stroke="var(--card-background-color, #fff)" stroke-width="2"/><text class="b" x="${x(a.years) + (a.years / span > 0.75 ? -12 : 12)}" y="${y(0) + (a.years / span > 0.75 ? -12 : 22)}" text-anchor="${a.years / span > 0.75 ? "end" : "start"}">${t.paid}</text>` : ""}
      <text class="b" x="${x(span)}" y="${y(end) - 10}" text-anchor="end">${end > 0 ? "+" : ""}${this._money(end)}</text></svg>`;
  }

  // --- actions ---------------------------------------------------------------------

  _click(event) {
    const el = event.target.closest("button");
    if (!el || this._dialog.contains(el)) return;
    const { tab, edit, option } = el.dataset;
    if (tab) {
      this._tab = tab;
      this._render();
    } else if (edit) this._editDevice(this._report.devices.find((d) => d.id === edit));
    else if (option) {
      const [device, id] = option.split("|");
      this._editOption(device, id);
    } else if ("compare" in el.dataset) this._editOption();
    else if ("add" in el.dataset) this._editDevice();
    else if ("prices" in el.dataset) this._editPrices();
    else if ("moved" in el.dataset) {
      const open = this._report.devices.flatMap((d) => d.sources).filter((s) => s.start && !s.end).sort((a, b) => b.start - a.start)[0];
      this._editDevice(null, { statistic_id: open.statistic_id, start: Date.now() / 1000 });
    }
  }

  /** Only what is stored, without the calculated results. */
  _plain(device) {
    const { id, name, kind, sources, manual_kwh, parent } = device;
    return { id, name, kind, sources, manual_kwh, parent,
      alternatives: device.alternatives.map((a) => ({ id: a.id, name: a.name, kwh: a.kwh, price: a.price, extra: a.extra })) };
  }

  _open(html, submit) {
    this._dialog.innerHTML = html;
    const form = this._dialog.querySelector("form");
    const error = form.querySelector(".err");
    const run = async (work) => {
      const buttons = form.querySelectorAll(".btn");
      buttons.forEach((b) => (b.disabled = true));
      error.textContent = "";
      try {
        const report = await work();
        if (report) {
          this._dialog.close();
          this._show(report);
        }
      } catch (err) {
        error.textContent = this.t.errors[err.code] || err.message || this.t.errors.invalid;
        error.scrollIntoView({ block: "nearest" });
      }
      buttons.forEach((b) => (b.disabled = false));
    };
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      run(() => submit(form));
    });
    form.querySelector("[data-cancel]").addEventListener("click", () => this._dialog.close());
    this._dialog.showModal();
    return { form, run };
  }

  /** Ask once more on the button itself before something is deleted. */
  _onDelete(button, work) {
    button?.addEventListener("click", () => {
      if (button.dataset.sure) work();
      else {
        button.dataset.sure = "1";
        button.textContent = this.t.confirmDelete;
      }
    });
  }

  async _editDevice(device = null, preset = null) {
    const { t } = this;
    try {
      this._sensors = await this._hass.callWS({ type: "sparlupe/sensors" });
    } catch (_err) {
      /* the list from last time is still good enough */
    }
    const sources = device ? device.sources.map((s) => ({ ...s })) : [];
    const current = preset || sources.find((s) => !s.end) || sources[sources.length - 1] || null;
    let earlier = sources.filter((s) => s !== current);
    let chosen = current ? current.statistic_id : device ? "" : null;
    const others = this._report.devices.filter((d) => d.id !== device?.id);
    const { form, run } = this._open(`<form novalidate><h2>${device ? esc(device.name) : t.addDevice}</h2>
      <label><span>${t.name}</span><input name="name" maxlength="80" value="${esc(device?.name)}" placeholder="${t.namePlaceholder}"></label>
      <label><span>${t.kind}</span><select name="kind">${KINDS.map((k) => `<option value="${k}"${(device?.kind || "cooling") === k ? " selected" : ""}>${t.kinds[k]}</option>`).join("")}</select></label>
      <div class="field"><span>${t.sensor}</span><input name="search" type="search" placeholder="${t.sensorSearch}" aria-label="${t.sensorSearch}"><div class="pick"></div><small>${t.sensorHint}</small></div>
      <div class="pair" data-measured><label><span>${t.from}</span><input name="start" type="datetime-local" value="${toField(current?.start)}"><small>${t.fromHint}</small></label>
        <label><span>${t.to}</span><input name="end" type="datetime-local" value="${toField(current?.end)}"><small>${t.toHint}</small></label></div>
      <label data-manual><span>${t.manual}</span><input name="manual" type="number" min="0" step="any" inputmode="decimal" value="${device?.manual_kwh ?? ""}"></label>
      <div class="field" data-earlier></div>
      <details${device?.parent ? " open" : ""}><summary>${t.extraOptions}</summary><label class="gap"><span>${t.parent}</span><select name="parent"><option value="">${t.parentNone}</option>${others.map((d) => `<option value="${esc(d.id)}"${device?.parent === d.id ? " selected" : ""}>${esc(d.name)}</option>`).join("")}</select><small>${t.parentHint}</small></label></details>
      <p class="err" role="alert"></p>
      <div class="end">${device ? `<button type="button" class="btn danger" data-delete>${t.del}</button>` : ""}<button type="button" class="btn plain" data-cancel>${t.cancel}</button><button class="btn">${t.save}</button></div></form>`,
    async (f) => {
      const fail = (code) => { throw { code }; };
      const name = f.elements.name.value.trim();
      if (!name) fail("name");
      if (chosen === null) fail("source");
      const manual = f.elements.manual.value === "" ? null : Number(f.elements.manual.value);
      const kept = [...earlier];
      if (chosen) {
        const same = current && current.statistic_id === chosen;
        // Keep the exact second when the field was not touched.
        const exact = (field, old) => (same && field.value === toField(old) ? old ?? null : fromField(field.value));
        const start = exact(f.elements.start, current?.start);
        const end = exact(f.elements.end, current?.end);
        if (start && end && end <= start) fail("range");
        if (current && !preset && !same && start) kept.push({ ...current, end: current.end || start });
        kept.push({ statistic_id: chosen, start, end });
      } else if (manual === null) fail("source");
      const data = {
        ...(device ? this._plain(device) : { alternatives: [] }),
        name, kind: f.elements.kind.value, sources: kept, manual_kwh: chosen ? device?.manual_kwh ?? null : manual, parent: f.elements.parent.value || null,
      };
      return this._hass.callWS({ type: "sparlupe/save_device", device: data });
    });

    const pick = form.querySelector(".pick");
    const update = () => {
      form.querySelector("[data-measured]").hidden = !chosen;
      form.querySelector("[data-manual]").hidden = chosen !== "";
    };
    const list = () => {
      const words = form.elements.search.value.toLowerCase().split(/\s+/).filter(Boolean);
      const matches = this._sensors.filter((s) => words.every((w) => `${s.name} ${s.statistic_id}`.toLowerCase().includes(w)));
      const first = matches.findIndex((s) => s.statistic_id === chosen);
      if (first > 0) matches.unshift(...matches.splice(first, 1));
      const item = (id, name, right) => `<label><input type="radio" name="sensor" value="${esc(id)}"${chosen === id ? " checked" : ""}><span>${esc(name)}</span><small>${esc(right)}</small></label>`;
      pick.innerHTML = item("", t.noSensor, "") + matches.slice(0, 150).map((s) => item(s.statistic_id, s.name, s.state && !Number.isNaN(Number(s.state)) ? `${this._num(Number(s.state), 1)} ${s.unit || ""}` : "")).join("");
    };
    const history = () => {
      const box = form.querySelector("[data-earlier]");
      box.hidden = !earlier.length;
      const day = (s) => (s ? new Date(s * 1000).toLocaleDateString(this._hass.locale?.language) : "…");
      box.innerHTML = `<span>${t.earlier}</span>${earlier.map((s, i) => `<div class="row static"><span>${esc(this._sensors.find((x) => x.statistic_id === s.statistic_id)?.name || s.statistic_id)}<br><small>${day(s.start)} – ${day(s.end)}</small></span><button type="button" class="btn plain" data-forget="${i}">${t.remove}</button></div>`).join("")}`;
    };
    form.elements.search.addEventListener("input", list);
    pick.addEventListener("change", (event) => {
      chosen = event.target.value;
      update();
    });
    form.addEventListener("click", (event) => {
      const index = event.target.dataset?.forget;
      if (index === undefined) return;
      earlier = earlier.filter((_, i) => i !== Number(index));
      history();
    });
    this._onDelete(form.querySelector("[data-delete]"), () =>
      run(() => this._hass.callWS({ type: "sparlupe/delete_device", device_id: device.id })));
    list();
    history();
    update();
  }

  _editPrices() {
    const { t } = this;
    const r = this._report;
    const factor = this._cents ? 100 : 1;
    const unit = this._cents ? this._centUnit : esc(r.currency);
    const shown = (value) => (value === null || value === undefined ? "" : Number((value * factor).toFixed(4)));
    const field = (name, label, value, hint = "") => `<label><span>${label}</span><input name="${name}" type="number" min="0" step="any" inputmode="decimal" value="${value}">${hint && `<small>${hint}</small>`}</label>`;
    this._open(`<form novalidate><h2>${t.pricesTitle}</h2>${field("price", t.tariffIn(unit), shown(r.price))}
      ${r.has_solar ? field("feed", t.feedInIn(unit), shown(r.feed_in)) + field("kwp", t.solarSizeIn, r.pv_kwp ?? "", t.solarSizeHint) : ""}
      <p class="err" role="alert"></p>
      <div class="end"><button type="button" class="btn plain" data-cancel>${t.cancel}</button><button class="btn">${t.save}</button></div></form>`,
    async (f) => {
      const { price, feed, kwp } = f.elements;
      if (!(Number(price.value) > 0)) throw { code: "tariff" };
      const data = { price: Number(price.value) / factor };
      if (feed) Object.assign(data, { feed_in: Number(feed.value) / factor, pv_kwp: Number(kwp.value) || null });
      return this._hass.callWS({ type: "sparlupe/save_prices", ...data });
    });
  }

  _editOption(deviceId = null, optionId = null) {
    const { t } = this;
    const devices = this._report.devices;
    const device = devices.find((d) => d.id === deviceId);
    const option = device?.alternatives.find((a) => a.id === optionId);
    const usual = (id) => (devices.find((d) => d.id === id)?.kind === "cooling" ? 16 : 0);
    const cooling = devices.filter((d) => d.kind === "cooling");
    const start = deviceId || (cooling[0] || devices[0]).id;
    const { form, run } = this._open(`<form novalidate><h2>${t.compare}</h2>
      <label><span>${t.oldDevice}</span><select name="device"${option ? " disabled" : ""}>${devices.map((d) => `<option value="${esc(d.id)}"${d.id === start ? " selected" : ""}>${esc(d.name)}</option>`).join("")}</select></label>
      <label><span>${t.newName}</span><input name="name" maxlength="80" value="${esc(option?.name)}"></label>
      <label><span>${t.newKwh}</span><input name="kwh" type="number" min="0" step="any" inputmode="decimal" value="${option?.kwh ?? ""}"></label>
      <label><span>${t.newPrice(esc(this._symbol))}</span><input name="price" type="number" min="0" step="any" inputmode="decimal" value="${option?.price ?? ""}"><small>${t.newPriceHint}</small></label>
      <details><summary>${t.extraOptions}</summary><label class="gap"><span>${t.extra}</span><input name="extra" type="number" min="-90" max="300" step="any" value="${option?.extra ?? usual(start)}"><small>${t.extraHint}</small></label></details>
      <p class="err" role="alert"></p>
      <div class="end">${option ? `<button type="button" class="btn danger" data-delete>${t.del}</button>` : ""}<button type="button" class="btn plain" data-cancel>${t.cancel}</button><button class="btn">${t.save}</button></div></form>`,
    async (f) => {
      const { name, kwh, price, extra } = f.elements;
      if (!name.value.trim() || kwh.value === "" || price.value === "") throw { code: "numbers" };
      const data = this._plain(devices.find((d) => d.id === f.elements.device.value));
      const entry = { ...(option ? { id: option.id } : {}), name: name.value.trim(), kwh: Number(kwh.value), price: Number(price.value), extra: Number(extra.value || 0) };
      data.alternatives = option ? data.alternatives.map((a) => (a.id === option.id ? entry : a)) : [...data.alternatives, entry];
      const report = await this._hass.callWS({ type: "sparlupe/save_device", device: data });
      this._tab = "swap";
      return report;
    });
    form.elements.device.addEventListener("change", (event) => {
      form.elements.extra.value = usual(event.target.value);
    });
    this._onDelete(form.querySelector("[data-delete]"), () => run(() => {
      const data = this._plain(device);
      data.alternatives = data.alternatives.filter((a) => a.id !== option.id);
      return this._hass.callWS({ type: "sparlupe/save_device", device: data });
    }));
  }
}

if (!customElements.get("sparlupe-panel")) customElements.define("sparlupe-panel", SparlupePanel);
