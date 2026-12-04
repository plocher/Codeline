# Draft issue for `plocher/FieldUnit-Subdivision`

Status: draft, not filed. The owner reviews this text before it is filed.
A second issue, for `plocher/FieldUnit`, is written only if that path stays alive.

**Title:** Switch taxonomy: replace `Style` on switches with `Authorization` and `Operation`

**Context.** `Style` on a switch answers two questions with one word: who has authority
over the points, and how the points move. Its words mislead: `powered` means "the field
unit may move the points", not "has a motor"; `manual` means "nothing connected"; `local`
means "worked by the crew, with a motor". The owner has ruled that the drawings and the
data model carry the railroad's own taxonomy, stored at the source and not derived.

**Before.** One property, seven words, grouped in `tools/layout_model/grammar.py`:
`powered`, `dual`, `local` (POWERED); `lock` (LOCKED); `manual`, `manual_sensed`, `spring`
(by hand). Symbols: `Switch_Powered` (+ `_Small`, `_Diag`, `_NO_TC`),
`Switch_Powered_Spring`, `Switch_Lock`, `Switch_Dual`, `Switch_Local`,
`Switch_Manual_Sensed`, `Switch_Manual`; `Derail`, `Derail Dual`, `Derail Local`,
`Derail Manual`, `Derail Manual Sensed`.

**After.** Two properties on every switch and independent derail:

| Property | Values |
| :--- | :--- |
| `Authorization` | `controlled` (the dispatcher controls the points) · `dual` (the dispatcher controls; the crew takes over if the code line fails) · `locked` (the dispatcher releases; the crew works the points as routine) · `uncontrolled` (the dispatcher has no part) |
| `Operation` | `power` · `spring` (returns to NORMAL by itself once the train is clear) · `automatic` (returns only on a trigger) · `variable` (never returns) · `manual` (thrown by hand, no motor) |

- Not valid: `controlled` / `manual`, `dual` / `manual`.
- Symbols: `Switch_<Authorization>_<Operation>`, all 18 valid combinations, both properties
  preset; drawing variants stay as suffixes. New combinations start as copies of the
  closest symbol; the owner corrects the graphics by hand.
- Derails: `Derail` follows its switch (`relations.switch`) and states neither property.
  Independent derails: `Derail_Uncontrolled_Manual` (was `Derail Manual` and
  `Derail Manual Sensed`), `Derail_Uncontrolled_Power` (was `Derail Local`). `Derail Dual`
  is removed.
- `Style` leaves the switch symbols; derails keep `Style` = `derail`.
- The `Style` list on `Device-Switch`, `Device-Switch-OS` and `Device-Lock` is removed.
- Feedback (N, R) and fascia plates are not taxonomy words. They are read from the
  bindings. "Sensed" is no longer a kind.

| Today | After |
| :--- | :--- |
| `Switch_Powered`, `powered` | `Switch_Controlled_Power` |
| `Switch_Powered_Spring`, `powered, spring` | `Switch_Controlled_Spring` |
| `Switch_Dual`, `dual` | `Switch_Dual_Power` |
| `Switch_Lock`, `lock` | `Switch_Locked_Power` |
| `Switch_Local`, `local` | `Switch_Uncontrolled_Power` |
| `Switch_Manual`, `Switch_Manual_Sensed` | `Switch_Uncontrolled_Manual` |

**Effect on the JSON data model.** In each switch record, `given.Style` goes and two keys
arrive:

```text
Corporal 829   before  "Style": "powered, spring"
               after   "Authorization": "controlled", "Operation": "spring"
Corporal 827   before  "Style": "lock"
               after   "Authorization": "locked", "Operation": "power"
Corporal 1     before  "Style": "local"
               after   "Authorization": "uncontrolled", "Operation": "power"
```

**Effect on the generator.**

- `grammar.py`: `POWERED`, `LOCKED`, `UNPOWERED`, `REGIMES`, `HAND` and `regime_word()`
  are replaced by reads of the two properties. Today `regime_word()` wants exactly one
  word, so 829's `powered, spring` yields none; and `spring` sits in the by-hand group,
  the opposite of 829.
- Design checks: fascia controls are required for `dual`, `locked`, and `uncontrolled`
  with a motor; N and R are required for an `uncontrolled` switch in a controlled regime
  and optional in yard, industry and dark regimes.
- Behaviour per value (dual fallback, spring, automatic and variable cycles) is the field
  unit's remit and schedule; this issue asks only for the vocabulary and the checks.
- `derive.py`, `tools/railroad/ladders.py`, `tools/contract/lint_symbol_fields.py` and
  their tests read the same words.

**Order of work.** Library; drawings by a dated edit script with the netlist gate (SPCoast,
the four testbeds, Tutorial: 56 switch and derail symbols, 155 machine devices); generator;
regenerated layout files; Codeline (`tools/station_file.py`, engine names, docs).

The same dated edit of the library and drawings also adds `Kind` = `SERVO` | `PWM` to the
two PCA9685 driver symbols and their placed instances (owner, 2026-12-04;
[FieldUnit-Subdivision issue 159](https://github.com/plocher/FieldUnit-Subdivision/issues/159)).

**Open.**

- Where the territory's control regime is drawn, and its values (yard, industry, dark,
  DTC, TWC, CTC).
- "Regime" names the switch word in ADR 0013 §4 and the territory in the owner's use. The
  switch word goes away with this change, which frees "regime" for the territory.
- Tutorial places `Switch_Powered` with `Style` `lock` on two sheets.
