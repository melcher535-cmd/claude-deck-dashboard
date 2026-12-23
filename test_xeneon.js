// Tests fuer die Logik des Xeneon-Edge-Widgets. Aufruf: node test_xeneon.js
const assert = require("assert");
const { stufe, kurz, dollar, dauer, folge, SCHLUESSEL } = require("./xeneon-widget/widget.js");
const test = (name, fn) => { fn(); console.log("ok  ", name); };

test("wrong_key_stops_polling", () => assert.deepStrictEqual(folge(401, 1), { lage: "schluessel", pause: null }));
test("lost_connection_retries_with_growing_pauses_up_to_30_seconds", () =>
  assert.deepStrictEqual([1, 2, 3, 9].map(n => folge(0, n).pause), [2000, 4000, 8000, 30000]));
test("server_errors_count_as_lost_connection", () => assert.strictEqual(folge(502, 1).lage, "weg"));
test("half_typed_keys_are_never_sent", () => {
  assert.ok(SCHLUESSEL.test("a".repeat(43)));
  for (const s of ["", "a".repeat(42), "a".repeat(42) + " ", "a".repeat(44)]) assert.ok(!SCHLUESSEL.test(s));
});
test("durations_read_naturally", () => assert.deepStrictEqual([-5, 59e3 * 5, 134 * 60e3, 76 * 3600e3].map(dauer), ["0 Min", "4 Min", "2 Std 14 Min", "3 Tg 4 Std"]));
test("limits_change_level_at_80_and_95_percent", () => assert.deepStrictEqual([79, 80, 95].map(stufe), ["", "knapp", "voll"]));
test("large_numbers_are_shortened", () => assert.deepStrictEqual([999, 103722, 1250000].map(kurz), ["999", "104 Tsd", "1,3 Mio"]));
test("costs_show_cents_only_below_100_dollars", () => assert.deepStrictEqual([0, 7.5, 99.994, 99.996, 1234.4].map(dollar), ["0,00 $", "7,50 $", "99,99 $", "100 $", "1234 $"]));
