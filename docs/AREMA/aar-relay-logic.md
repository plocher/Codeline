# AAR "Typical Circuits" (1971): relay logic notes

**Working notes, kept here and refined as the manual is read further.** Part 1 and
Part 2 are an agent's first reading (2026-12-10). Most of it comes from the typed
addendum pages; only 16 drawing sheets were looked at, and no drawing was traced contact
by contact. Part 3 holds the owner's rulings on it and the circuits written as
Structured Text. The two PDFs are the owner's copies, in this folder of his checkout,
and are not in the repository.

Source: `docs/AREMA/AAR. Typical circuits representing current practice for railway signaling. 1971.pdf` (425 PDF pages) and `docs/AREMA/AREMA-16.6.6-ElectricSwitchLocks.pdf` (5 pages).

Marks: **READ** = read off the drawing, its notes, or the printed addendum text for that drawing. **INFERRED** = my reading of a circuit I could not fully trace. **NOT FOUND** = looked, not in what I read.

"p" always means the 1-based PDF page, not a printed page number.

## How the book is built (matters for citing)

- Each drawing is normally two or more PDF pages: a typed **"ADDENDUM TO A.A.R. SIG. SEC. 80xx"** prose page describing the circuit, followed by the drawing sheet(s). The addenda OCR well and state most rules in words. The drawings are images.
- Several drawings are present in **two generations**. 8055 and 8058 exist as the 1950-52 "A" issue and as a later re-drawn issue reprinted from "C&S Division, AAR, Committee Reports & Technical Papers 1983", some with a reader's handwritten annotations. The annotations are not the manual's text. 8048A sheet 1 is present clean (p177) and as an annotated poor copy (p181).
- I read the addenda for about 30 drawings and looked at these sheets visually: 8010B sh1 (p45), 8019A (p68), 8027A sh1 (p102), 8048A sh1 (p177, p181), 8055A sh3 and sh4 (p211, p212), 8055 revised sh1, 2, 3, 5, 6 (p215, 216, 217, 219, 220), 8058 revised (p240), 8066A sh1 (p269). Everything else is from addendum text only. **Not looked at visually:** 8010 sh2-4, 8025, 8036, 8037, 8043, 8071, 8074, 8076, 8081, 8082, 8086 drawings.

## Index of relevant drawings

| Drawing | Title (as the contents / title block gives it) | PDF pages (addendum; sheets) |
| :--- | :--- | :--- |
| 8010B | Relay type interlocking, local control, functions individually controlled, no levers in track diagram, semi-automatic stick signals | add. p43-44; sheets p45-48 |
| 8018A | Lever control of electric switch lock within interlocking limits | add. p65; sheet p66 |
| 8019A | Electric switch lock: time locking only; time locking with releasing track section | add. p67; sheet p68 |
| 8026A | Traffic circuits between attended offices (FR relay) | add. p99; sheet p100 |
| 8027A | Three-aspect automatic signals, track signaled in both directions, three wire HD control (6 sheets) | add. p101 (OCR damaged; repeated p110); sheets p102-107 |
| 8029A | Three and four aspect, both directions, polar line relays; directional stick | add. p115; sheets p116-117 |
| 8030A/8031A | Remote control switch and signal, direct wire, single switch, schemes 1 and 2 | add. p118-119 (repeat p122-123); sheets about p120-132 |
| 8036A | Remote control relay interlocking, direct wire | add. p142; sheets p143-145 |
| 8037A | Electric switch lock, automatically released, time and approach locking, one direction | add. p146; sheet p147 |
| 8043A | Relay interlocking, local control, signal levers in track diagram (4 sheets) | add. p158-159; sheets p160-163 |
| 8044A | Three-aspect color light, both directions, two wire polarized HD | add. p164; sheet p165 |
| 8045A | Three-aspect searchlight, both directions, two wire direct | add. p166; sheets p167-168 |
| 8048A | Electric switch lock: sh1 automatic, time and approach locking, releasing section, both directions (4 schemes); sh2 manual control with overlay | add. p175-176 (repeat p179-180); sh1 p177 (annotated copy p181); sh2 p178, p182 |
| 8055A | Relay interlocking, **coded remote control**, functions individually controlled (1950-51 issue, 4 sheets) | add. p208; sheets p209-212 |
| 8055 (revised) | Same title, 9 sheets, adds electrically locked hand-operated switch inside interlocking | add. p213-214; sheets p215-223 |
| 8058A / 8058 (revised) | Remote control switch and color light signals, code control, single switch, both directions | add. p236 (A), p239 (revised); sheets p237-238 (A), p240 (revised) |
| 8059A | Normally de-energized coded track, traffic control without line wires (8 sheets) | add. p241-245; sheets about p246-253 |
| 8066A | Traffic control using 2-wire HD line control, end of siding (sh1-2) and control machine (sh3) | add. p267-268; sh1 p269, sh2 p270, sh3 p271 |
| 8067A | Spring switch, both directions, manual clearing of siding signal | add. p272 |
| 8071A | Route type interlocking (7 sheets) | add. p281-284 |
| 8074A | Traffic control, normally energized coded track (12 sheets), incl. electric lock locations | add. p313-316; sheets about p317-327 |
| 8076B | Electric switch locks for crossover between main tracks, time and approach locking | add. p331-332; sheets about p333 |
| 8081A | Traffic control, alternately reversing polar coded track (9 sheets); **has a relay nomenclature list** | add. p344-357 |
| 8082A | Modified traffic control, two-wire line, spring/power ends of siding (7 sheets); step-by-step operating sequence | add. p367-373; sheets p374-380 |
| 8086A | Automatic interlocking, single track between ends of double track | add. p400-401 |
| 8089A | Checking position of dual selector lever of power switch machine | add. p409; sheet p410 |

Drawing-to-page mapping was built from the OCR'd title blocks; the "about" ranges were not all confirmed sheet by sheet.

## 1. Nomenclature

**There is no drawing or page that defines general relay nomenclature for the whole book. NOT FOUND.** Names are used without a legend. The only explicit lists are inside two addenda:

**8081A addendum, "list of relay nomenclature and functions", p349-351 (READ, quoted):**

- `AR` "The SERIES APPROACH RELAY is a code responsive relay which is connected in series with the track feed." It "picks up the directional (APB stick) relay on the approach of a train."
- `BKR` "The BLOCK INDICATION RELAY is a neutral repeater of the D and H relays."
- `CPR` "The CODE PULSE RELAY".
- `DR` "The DISTANT RELAY is a biased neutral relay which is used at signal locations to provide a green signal."
- `FSR` "The TRAFFIC STICK RELAY is a quick pick-up neutral relay located at controlled locations. It checks that code is being received in the block before allowing the signal to clear. Once picked up, it prevents a code from being transmitted to the opposite end of block". "FSR releases when HR picks up".
- `HR` "The HOME RELAY is a biased neutral relay operated from a decoding unit."
- `PLR` "The PULSE LENGTH RELAY".
- `SR` "The STICK RELAY is a neutral directional (APB stick) relay. It is picked up by the AR on the approach of a train." It has "an 8-second release time".
- `TDR` "The TRANSFER DELAY RELAY".
- `TR` "The TRACK RELAY"; `TFR` (sic; the text also uses TPR/TFPR) "The TRACK REPEATER RELAY".

So: **H and D are called "home" and "distant" in the manual's own words** (HR = HOME RELAY, DR = DISTANT RELAY), in the 8081A list only. READ, p350.

**8059A addendum, "Nomenclature and function of relay", p245 (READ):** `CHR` control cycle start relay; `ACHR` automatic control cycle start relay; `LCR` control code make-up relay; `LFSR` "left traffic relay. Once established it holds until block is clear in the field."; `RFSR` right traffic relay. (OCR renders these CRR/ACRR/LOR/IFSR; the body text uses CHR, ACHR, LCR.)

**Names as used, with the meaning the addenda give in passing (READ unless marked):**

| Name | Stated meaning or use | Where |
| :--- | :--- | :--- |
| `HSR` | Signal stick relay, one per signal and direction (`2RHSR`, `2LHSR`). "equivalent to signal lever repeater relays" (8055); "equivalent to a signal lever repeater at an attended interlocking" (8058A). In 8010 "A relay is provided for each lever in the route check circuits ... designated HSR" with "a holding circuit". | p43, p142, p208, p213, p236 |
| `HSPR` | Route check relay in the older issues (`2RHSPR`): repeater of HSR through the route check network. | p208, p236 |
| `RCR` | Route check relay in the revised issues (`2RRCR`, `4RCR`): "provide a check that a route is available before de-energizing the ASR relay". | p213, p239 |
| `GZR` / `GZPR` | Coded signal control relay (`3RGZR`; note 5 on 8066A sh1: "Z = CODE CONTROL") and its route-proving repeater. "The purpose of 3GZPR is to insure a route is lined before locking becomes effective." | p268, p269 |
| `HR`, `AHR`, `BHR` | Signal control relay per signal head (`6RAHR`, `6RBHR`). | p215 |
| `HDR` | Line relay combining H (neutral contacts) and D (polar contacts); `HPR` slow-release neutral repeater. | p102, p115 |
| `RGPR` | Signal "at stop" repeater: energized through back contacts of all the signal's HRs, double break. (Addenda call it "signal repeating relay".) | p217 |
| `ASR` | Called "approach locking relay", "approach and time locking relay", "approach stick relay", "time stick locking relay" in different addenda. One per signal direction (`2RASR`). | p43, p208, p236, p242, p268 |
| `TER` (coil symbol `TE`), `TEPR` | Time element relay and its repeater. | p211, p216, p269 |
| `AR` | Approach relay (front = approach unoccupied) in interlocking drawings; note 2 on 8055 sh2: "VITAL AR CIRCUITS USED WHERE APPROACH LOCKING IS DESIRABLE." | p216 |
| `LR` | Switch lock relay, named for the switches it locks (`3-5LR`, `1-7LR`, `4LR`). 8010 uses `LSR` "switch locking relays"; 8071 `LSR` "switch locking stick relays". | p43, p211, p216, p283 |
| `ELSR`, `WLSR` | Eastward / westward route locking stick relay (`3ELSR`, `3WLSR`). | p211 |
| `NWCR`, `RWCR` | Normal / reverse switch correspondence relay ("checks that the switch control and switch machine are in correspondence"). | p236, p239 |
| `NWSR`, `RWSR`, `WSR` | Switch function (control stick) relay set by code. | p208, p213 |
| `NWPR` | Normal switch repeater at an electric lock (checks circuit controller, door contact, lock normal, TER down). | p68, p175 |
| `WL`, `WLR`, `WLSR` | Lock magnet coil; lock relay; lock control stick relay. | p68, p176, p177 |
| `EHPR`, `WHPR` | East / west approach relays at an electric lock, energized by the diverted HD line. | p175, p177 |
| `TR`, `TPR` | Track relay; track repeater (slow pick-up, "momentary loss of shunt protection"). | p214, p239 |
| `FR` | Traffic relay (8026A; 8066A `3RFR`, machine `1-3FR`). | p99, p267-268 |
| `SR` (`22SR`) | Directional stick relay in APB. | p102, p115 |
| `COR`, `COSR` | Call-on relay / call-on stick relay. | p43, p158 |
| `NLPR` | Slow release repeater of signal lever normal (8010, 8036). | p43, p142 |

`NWP/RWP`, `NWKR/RWKR`, `RGKR` appear only as office indication relays (`...KR`) in machine circuits (8082 addendum p367-370). `LS` as a relay name: NOT FOUND. A relay called "stick" for the signal per direction is `HSR`; the manual does not expand the letters. The expansion of "HSR" as "home stick relay": **NOT FOUND**.

## 2. Clearing a home signal (CTC field / interlocking)

The clearing is in two stages in every coded-control drawing: a **route check relay** proves the route, then the **HR** picks only after locking is proven in effect.

### 8058 revised, single switch, PDF p240 (drawing) and p239 (addendum)

- `4RCR` (one route check relay for both directions) pick circuit, **READ** off p240: `B` - own `4RHSR` front (code relay, marked NV) - opposing `4LHSR` back - opposing `4LASR` front - `4RHDR` front (line relay toward the block) - `3TPR` front (track between home signals) - `3NWCR` or `3RWCR` front (crossed contacts: either position, in correspondence) - coil - `N`. For the L direction: `4LHSR` front - `4RHSR` back - `4RASR` front - (`4LHDR` front, by-passed by `3RWCR`) - same `3TPR` and correspondence contacts.
- `4RAHR` / `4RCHR` pick circuit, READ for the members of the chain, **INFERRED** for which ASR contact is back and which is front (the two directions share one chain and the armature symbols are small): `B` - `4RHSR` - own `4RASR` back - `4TER` check contact (marked "CK") - `3LR` back - `4RCR` front - opposing `4LASR` front - `3NWCR` (selects head) - coil.
- Addendum p239 (READ): "A back contact of the ASR relay is included in the signal control to provide a check that time locking is in effect before allowing a signal to clear." and "The signal control network checks switch correspondence relay energized, the switch locking relay de-energized, also that the opposing ASR relay is energized."

### 8055 revised, two crossovers / four switches, p215 (sh1), p216 (sh2), addendum p213

- Route check network (sh1, p215), READ: `6RRCR` picks from own `6RHSR` (NV) through back contacts of the opposing `6LRCR` / `2LRCR`, the switch correspondence relays along the route (`5NWCR`, `3RWCR`/`3NWCR`), the track repeater `3TPR`, and a front contact of the opposing `6LASR`. Addendum p213: "The route check network checks switch correspondence relays in the proper position, Interlocking track relays energized, opposing RCR de-energized and opposing ASR energized."
- HR (sh1, p215), READ: `6RAHR` = `N` - `6RRCR` front - switch correspondence selection of the head - own `6RASR` back - `6TER` check contact - `1-7LR` back (by-passed by `3NWCR`+`5NWCR` front) - `3-5LR` back - `B`. `2RAHR` = `2RRCR` front - `2RASR` back - `2TER` check - `1-7LR` back - `3-5LR` back - `B`.
- Dashed `2RHDR` / `6LHDR` contacts (block ahead) and `COSR` are "NOTE 2: CALL ON CIRCUITS AS REQUIRED" (READ, p215).

### 8066A, end of siding with 2-wire HD line, p269 (sh1), addendum p267-268

- Searchlight mechanism feed, READ for the members, INFERRED for own-back / opposing-front: `B` - `3RGZR` front - own `3RASR` back - `3GZPR` front - `4LR` back - `3TEPR` back - `3TER` check - opposing `3LASR` front - polar contacts of `3RHDR` - mechanism, head selected by `4NWCR`/`4RWCR`.
- `3GZPR` (slow pick-up), READ: `B` - (`3RGZR` front and `3RHDR` front) or (`3LGZR` front and `3LHDR` front), the HDR contact by-passed by `4RWCR` - `4TR` front - `4NWCR` or `4RWCR` - coil.
- Addendum p268 (READ): "Selecting the signal control through the back contact of its own approach stick relay provides a check that time or approach locking is in effect before allowing the signal to clear." "Selecting the signal controls through the check contact of the time relay prevents a signal from being cleared if time relay fails to restore, but will permit switch operation."

### What picks D

- In the line-wire schemes D is not a separate pick circuit at the home signal: **H and D ride one polar line relay `HDR`**. Neutral contact up = H (not red); polar position = D (green versus yellow). READ, 8027A sh1 p102 (signal light circuit `B - 11HDR front - 11HDR polar - 11DG / 11HG`, back contact `11RG`), 8066A sh1 p269 (mechanism fed through `3RHDR` polar contacts).
- The polarity is set at the signal ahead by its own "signal clear" repeater: 8082A addendum p368 (READ): "The signal mechanism clear picks up 4RADGPR [OCR: 4RAOOPR] which pole-changes the line circuit to the approach signal 22, clearing it from yellow to green". 8066A sh1 p269 shows `3LA HDGPR` pole-changing the `1-3RHD` line feed (READ).
- Coded track: "The H relay will respond any time a track relay is coding. The D relay is operated from the output of electrically tuned decoding units" (8059A addendum p241, READ).

### Other interlocking drawings (addendum text only)

- 8010 (p43, READ): the route check network insures "that switches in the route correspond in position to levers controlling them, that opposing signal levers are not in a position to clear opposing [signals] and that opposing signals are in the stop position." Signal control networks "check all the switch repeating relays in the route energized, the switch locking and approach locking relays de-energized, also that the opposing approach locking relay is energized."
- 8036 (p142) and 8043 (p158) say the same in the same words.
- 8071 (p283, READ): "It is also necessary to check that all switches in the route are electrically locked. This condition is represented by back contacts of switch locking stick relays".

## 3. Approach and time locking (ASR)

### 8055A (1950-51), sheet 3, p211. READ off the drawing.

`2RASR` (approach locking with release): `B` - `2RHSPR` back - `2RRGPR` front - then any of:
1. `2RAR` front and `1NWCR` front (approach unoccupied, switch 1 normal);
2. `1TR` back (train on the first track section);
3. `2RTER` front (time run);
4. its own front contact (stick);
then coil - `N`.

`2RTER`: fed from the same point through a **back** contact of `2RASR` and a front contact of `1TR`.

`2LASR` and `6RASR` (time locking only): `B` - `HSPR` back - HRs back or `RGPR` front - (`1TR` / `3TR` back, or the thermal `2LTER` / `6RTER`) - coil, with stick. `6LASR` adds `6LAR`.

So, in this issue:
- **Drops** when the route check relay `HSPR` picks (route proven, signal called) or the signal leaves stop. The stick path runs through the same `HSPR` back and `RGPR` front contacts.
- **Picks back** only with the route check relay down and the signal proven at stop, and then by: approach clear; train accepted the signal (first track section down); or time.
- **Time is per signal**: `2RTER`, `2LTER`, `6RTER`, `6LTER`.

### 8055 revised, sheet 2 (p216; same circuit repeated on sh5, p219). READ.

`6RASR`: `B` - `6RRGPR` front - `6RRCR` back - then `6TER` front, or (`1TR` back by-passed by `5NWCR`, and `3TR` back), or stick. `2RASR` adds the dashed `2RAR` - `1NWCR` path (note 2, approach locking optional) and switch-selected track contacts (`3TR`/`3NWCR`, `2TR`/`3RWCR`/`7RWCR`, `1TR`).

Addendum p214 (READ): "Two track restoring of ASR is provided for all train movements, except straight through movements against the normal direction of traffic and for signals 2R and 2L when routing into non-track circuited track."

`6TER`: energized through a back contact of `6RASR` **or** of `6LASR`, then `3TR` front. `2TER` likewise for `2RASR` / `2LASR` through `1TR` front. **One time element per signal lever number, shared by its two directions.** Note 3 (READ): dashed `RGPR` front and HR back contacts in the TER feed are "USED WHEN TER IS AN ELECTRONIC TIMER". The TER check contact is in every HR circuit (section 2).

### 8058 revised (p240) and 8066A sh1 (p269). READ.

- 8058: `4RASR` = `B` - (`4RHSR` back **or** `4RCR` back) - `4RAHR` back - `4RCHR` back - then `4TER` front, or (`3NWCR` and `4RAR`, note 2), or (`3TPR` back and `4RTR` back), or stick. One `4TER` for both `4RASR` and `4LASR`, fed through `3TR` front.
- 8066A: `3RASR` = `B` - (`3RGZR` back or `3GZPR` back) - `3RRGPR` front - then `3TEPR` front, or (`4NWCR` and `3LHDR` front), or `3RTR` back, or stick. Addendum p268: "The 3LHDR provides approach locking for 3RASR in place of a separate approach relay." One `3TER` / `3TEPR` for the location.
- Because the ASR feed is "HSR back **or** RCR back", the ASR drops only when both are up: the signal is called **and** the route is proven. 8059A addendum p242 (READ): the route check relay "is slow pick-up to prevent dropping the time locking relay before the new route is established if a composite switch and signal control is sent out."

### What ASR contacts lock (READ)

- **Switch lock relays**: front contacts of every ASR governing over the switch are in its LR (section 4).
- **Opposing signals**: opposing ASR front in the route check relay and in the HR chain (section 2).
- **Own signal**: own ASR back in the HR.
- **Route locking stick relays** (8055A p211): `3ELSR` = `B` - `6RASR` front - `6RTER` check - (`3TR` front, or own stick contact) - coil. `3WLSR` = `B` - `6LASR` front - (`3TR` front or stick) - coil.
- **Line circuit to the block**: 8066A sh1 p269, the `1-3RHD` feed passes a front contact of `3RASR` and of `4TR`. 8082A addendum p368: "4RHSR reverse releases 4RASR which releases 4RARR and 3LR. 4RARR down opens the battery feed to the line circuit ... to prevent clearing an opposing or converging signal".
- **Electric lock release**: 8018A addendum p65: the lock relay `7WR` is energized "providing the approach and route locking relays controlled by the signals governing movements over route established are energized". 8055 revised addendum p213: immediate unlock "when all signals governing train movement over this switch are at stop, time locking is not in effect, and Interlocking track circuits in the route are unoccupied, or when the track circuit in which the switch is located is occupied".

8043 (p158, READ, text only): "Signals 6, 8, 12 and 14 have time locking only without automatic release. Signals 4 and 10 have approach locking with automatic release. Signal 2 has time locking only with automatic release."

## 4. Switch control and locking

### Lock relay circuits (READ off drawings)

- 8058 revised p240: `3LR` = `B` - `4RASR` front - `4LASR` front - `3TPR` front - coil - `N`.
- 8066A sh1 p269: `4LR` = `B` - `3LASR` front - `3RASR` front - `4TPR` front - coil. (INFERRED that the third contact is `4TPR`; it is drawn on the dashed armature line of `4TPR`.)
- 8055 revised sh2 p216: `3-5LR` = `B` - `6RASR` - `6LASR` - `2RASR` - `2LASR` - `1TPR` - `3TPR` - coil. `1-7LR` = `B` - `6RASR` - `6LASR` - `3TR` (this group by-passed by `3NWCR`+`5NWCR`) - `2RASR` - `2LASR` - `1TPR` - coil.
- 8055A sh3 p211: `3-5LR` = `B` - `1TR` - `2LTER` check - `2LASR` - `2RASR` - `3ELSR` - `3WLSR` - `3TR` - coil. `1-7LR` = same first four, then (`3NWCR`+`5NWCR`) or (`3ELSR`+`3WLSR`) - coil.

So a switch is free to move when: every ASR of a signal that can govern over it is up (no signal called, proven at stop, not in time), its detector track(s) are clear, and (older issue) the route locking stick relays are up and the time element is proven back at normal.

### How LR is used (READ)

- Switch control is carried through an LR **front** contact: 8055 sh2 p216 (`3NW`/`3RW` wires through `3-5LR` and the `3NWSR`/`3RWSR` code relay contacts); 8066A sh2 p270 note 2: "TO PREVENT STORAGE OF SWITCH CONTROL CODE, SELECT OVER FRONT CONTACT OF LR".
- 8055 addendum p213: "The NWSR or RWSR is energized by a code pulse received from the field code unit, providing lock relay LR is energized. ... In this scheme, storage of a switch control or pre-conditioning is not permitted. If any Interlocking track circuit in the route lined is de-energized while the switch is in transit, the switch machine will stop operating."
- The HR requires LR **back** (locked): section 2.
- 8010 p43-44: with the agreement circuit "if a switch lever is moved when its locking relay is de-energized, the relay will not pick up until switch lever has been restored to its initial position to agree with the position of switch".
- 8043 p159: "The lock stick circuits insure that switch will complete its movement after the lock relay is de-energized by pick-up of relay HSR".
- 8071 p283: the lock stick relay "will not be released while the switch is in transit".

### Correspondence relays (READ)

- `NWCR`/`RWCR` energize from the switch indication wires through a contact of the matching control relay `NWSR`/`RWSR` (8055 sh2 p216). Addendum p213: "A contact of the NWSR or RWSR is checked in the NWCR or RWCR to insure that switch control and switch position are in [correspondence]".
- 8089A p409: the dual-control selector lever's power position is put in the correspondence circuit; operating by hand de-energizes "both 4NWCR and 4RWCR", which "will prevent the signals from clearing, or if a signal is clear, will cause this signal to assume a [stop position]". Alternate: `4NJPR` contacts in the overlap of the HD circuits "will establish absolute block protection by preventing opposing signals at the other end of the block from being cleared, or if they have been cleared, cause them to assume a stop position".

## 5. Electric switch locks on hand-throw switches

### The claim: "unlocking the switch puts the block's signals to stop in both directions until relocked normal"

**Supported, as an interruption of the signal line controls, with one stated exception. Track shunting: NOT FOUND.**

- 8019A p68 (READ off drawing): `NWPR` is energized through the switch circuit controller (X, normal), a contact on the lock magnet armature, the padlock/keeper (or door / push button) contact and the TE check contact. Two `NWPR` front contacts are drawn in wires labelled "SIGNAL CONTROLS"; in the lower circuit `B22TR` front contacts are in the same wires. Addendum p67: "When the padlock is removed from the keeper, contacts are actuated in the lock which closes the TE circuit and opens the NWPR circuit. After a time interval, the lock magnet coil is energized". On relocking "an additional check is provided that the lock magnet armature is in the de-energized position before the normal switch repeating relay is energized."
- 8048A sh1 p177 (READ): in schemes 1-3 both line circuits (`11HD`/`N11HD` and `22HD`/`N22HD`) pass `NWPR` front contacts and `B22TR` front contacts; with `NWPR` down the line energy is transferred to `WHPR` and `EHPR`. Scheme 4 does the same on the two-wire `11-22HD` line. Addendum p175: "The NWPR checks the switch circuit controller, door contact and lock normal, and TER down. Actuating the door or latch contact releases the NWPR, which transfers the signal control energy to EHPR and WHPR (with the exception to Scheme 2). When both approach relays are picked up, the lock coil WL is energized ... If either approach relay is down, time element TER is energized, and after expiration of predetermined time, the lock coil is energized." Note 3 on the drawing: "DIRECTIONAL STICK RELAYS FOR ADJACENT AUTOMATIC SIGNALS SHOULD BE SELECTED AS SHOWN WHERE REQUIRED BY OPERATING CONDITIONS" (the `11S`/`22S` wires pass `NWPR` contacts).
- 8076B p331 (READ): "Relay NWPR when released ... transfers line controls of adjacent signals on both main tracks to the HPR relays causing the adjacent signals to display a Stop indication."
- 8055 revised sh6 p220 (READ): the hand-throw switch 7 inside the interlocking has `7NWCR` energized through `7RWSR` back, the circuit controller and the lock contact `7WL`; the lock coil `7WL` = `B` - `7RWSR` front - (`1-7LR` front or `1TR` back) - coil. `7NWCR` is in the route check and signal circuits of sh4 (INFERRED from sh1, where `7NWCR` is in `2R`'s circuits).
- **Exception**, 8074A addendum p314 and p316 (READ): "The circuits as shown are so [arranged that] the removal of the padlock or opening of the door will not result in putting an established signal to [stop with a tr]ain approaching. This feature is obtained by making an initial check that steady energy is present ... before permitting the switch repeater relay to become de-energized." (OCR lost the line starts; bracketed words are mine.)
- 8019A addendum p67 also allows a variant: "if it is desired not to open the NWPR control when the padlock is removed until the block station releases the lock, the circuits would have to be modified."
- **Track circuit shunted or opened by the lock: NOT FOUND** in 8019A, 8048A, 8055 or the addenda of 8037A, 8059A, 8074A, 8076B. A handwritten "NO SHUNTING?" on the annotated copy of 8048A (p181) and "SHUNTING? SEE 8048A!" on 8055 sh6 (p220) are a reader's notes.
- "until relocked normal": READ in the sense that `NWPR` needs switch normal, lock normal, door/padlock restored and TER down (p68, p175).

### How unlocking is gated (READ)

- Leaving the main track: short releasing track section occupied gives immediate release (8019A lower circuit p68; 8037A p146; 8048A p175; 8059A p241; 8076B p331).
- Entering the main track: both approaches clear (`EHPR` and `WHPR` up) gives immediate release; otherwise time (8048A p175; 8037A p146: "opening of door or actuating stick push button will initiate time").
- Office-controlled: 8059A p241-244 (unlock lever sends coded energy from both ends; "when coded track is detected from both ends, picking up both FPR relays, the lock will be released"); 8048A sh2 p176 (`WLSR` at the control point, `WLR` at the switch over an audio overlay).
- 8059A p245: "If a switch unlock is attempted after a signal control has been sent out the switch lock relays will not respond and no unlock can be given."

### AREMA 16.6.6 (text, all READ; page numbers of that PDF)

- D.1.a (p2): "the lock shall not release until the controlled signals governing main track movements over the hand operated switch are verified at Stop and not in time, and no train is in the block (exception - a train detected as traveling away from the switch). This method of release is called Approach Locking."
- D.1.b: "When a block is occupied, a time release of the electric lock may be provided."
- D.1.c: leaving the main track needs no signal check; "A releasing track circuit may be provided".
- D.1.d: "The switch points and fouling circuits at an electrically locked switch must interrupt the signal control circuits when the switch points are out of position or the fouling track is occupied."
- D.1.e: "A means must be provided to interrupt the signal circuits and initiate the lock release sequence after permission has been given to enter the main track. This interruption and initiation may take place when the padlock has been removed, when the door to the electric lock housing is opened, or by a pushbutton."
- D.2.a-e (p2-3): door open picks `DPBR`; "The DPBR relay energizing causes the NWPR relay to de-energize. This interrupts the control circuits to the adjoining Control Points."; back contacts of `NWPR` let the HD lines energize `EAR` and `AR` "if the adjoining Control Points are at stop and not in time and no tracks are occupied. In this case the WLR relay will energize"; "The front contacts of the NWPR interrupt the signal line circuits that provide block information to the protecting signals."; "If either approach is occupied, the Time Release (TER) will begin operation."
- D.2.f: `TRUPR` releasing track relay; "This circuit shall not extend behind the switch points."
- D.2.h: "An electric lock may employ time locking rather than approach locking. Where time locking is in effect, the lock will always run time".
- D.3: with coded track "a timer may be employed to delay the energizing of the AR relay. This timer allows the tumbledown to cascade".
- Figures 1666-1 and 1666-2 are images; not read.

## 6. Automatic block / APB single track

- **HD line** (8027A sh1 p102, READ): each signal has one line relay `HDR` on a line that passes front contacts of the track relays of its block (`22HD` through `22TR`, `11TR`). The feed polarity is set by contacts of the `HDR` at the signal ahead, by-passed by the directional stick relay. The signal lights read H from the neutral contact and D from the polar contact.
- **Directional stick relay** (8027A sh1 p102): `22SR` circuit contains a back contact of the opposing `21SR`, a back contact of a track relay, a contact of `22HDR`, and its own stick contact. **INFERRED**; I did not trace which track relay picks it and which holds it. Notes on the sheet (READ): note 2 "ALTERNATE STICK CIRCUIT FOR USE WHEN 2 TRACK CIRCUIT PICK UP IS DESIRED"; note 3 "APPLICATION OF STICK RELAYS SHOWN PREVENTS SIGNAL CLEARING IN REAR OF TRAINS"; note 4 "OVERLAP OF 'CLEAR' CONTROL IN HD CIRCUIT IS OPTIONAL".
- 8029A addendum p115 (READ): "the stick relay is held over back contacts of either the HDR or the HPR relay"; "Circuits should be checked to avoid the possibility of opposing stick relays being energized simultaneously due to track circuit failures, the operation of hand-throw switches, etc."
- 8044A addendum p164 (READ): "Pick-up of the stick relay as the train passes the signal necessitates the use of a quick pick-up stick relay to insure it is energized before relay H opens. The stick relays are also selected over the opposite stick relay de-energized". "This circuit is only usable where some form of manual control is available for establishing, maintaining and changing direction of traffic."
- 8027A sheet 6 title (contents p4, READ): "approach pick up of directional stick relay".
- **Tumble-down**: the word is in 8059A addendum p241 (READ): "This circuit provides the means for tumbling down the signal control through the entire block in case a train overruns an absolute signal with traffic set up in the opposite direction. This is accomplished by the use of code following series approach and approach repeater relays ... to pick the directional stick relays." In the line-wire APB drawings the term: NOT FOUND. The 8027A addendum (p101 / p110) is too damaged by OCR to quote and I did not re-read it from the image.
- **Traffic stick and its lamp on the machine** (8059A addendum p243-244, READ): "Picking the 4RBKR will pick the 4-6RFSR to establish and maintain the direction of traffic as 4 signal lever is turned to the right. (Indicated by 4-6RFE being illuminated.) The 4-6RFSR is then stuck up as long as 4R signal is clear." It then holds while the train is on the OS section and while the block indication is down, and drops when `4RBKR` (clear block indication) picks again with lever 4 not to the right. In this drawing `FSR` and the lamp `FE` are at the control machine, picked from the indications `RGKR` and `BKR`; the field has the traffic relays `TFZR`. Codeline does the same (owner, 2026-12-12): each interlocking knows only its side of the track between two interlockings, so the stick is an equation of the office, held by the block lamp. Other schemes have a polar `FR` at both ends that keeps the last direction after the block clears. Codeline has none: with no train and no cleared signal no direction is in use, and fleeting is what keeps one in use from train to train.
- 8081A p347 (READ): when a controlled signal is cleared, FS picks and "puts all the opposing signals in block to stop almost simultaneously."

## 7. How a field station treats control codes

- **Each function relay is gated by itself.** READ:
  - Switch: stored only if LR is up (section 4). 8055A addendum p208: "back contacts of switch locking relays also open the control to switch function relays ... Thus an inadvertent sending of a code calling for a switch in an opposite position would not interfere with a previously cleared signal." 8082A p368: "3LR dropping opens the circuit from the line coding unit to relay 3NRWSR preventing a change in the position of the relay due to coding action".
  - Signal: 8055A p208: "Field circuits prevent storage of switch control. Storage of signal control is permitted." On 8055A sh4 p212 the pick circuits of the `HSR` function relays pass contacts of conflicting signals (`6RHSR` through `2LBHR`, `2LAHR` by-passed by `5NWCR`; `6LHSR` through `2RRGPR` by-passed by `3NWCR`): INFERRED as "conflicting signal at stop, unless the switch between them is normal".
  - 8030/8031 p118: "In either scheme the subsequent operation of the switch lever will not affect the signal control once it has been established, even though the signal itself has not yet cleared."
  - A rule stated as "an unsafe control is refused alone and the rest of the frame is obeyed": **NOT FOUND** in those words; the two quotations above are the nearest.
- **Direction change without stop and time: no.** READ from circuits: the route check relay of one direction needs the opposing `HSR` down and the opposing `ASR` up (8058 p240; 8055 p215), and the opposing ASR picks back only with its signal proven at stop and then approach clear, train accepted, or time (section 3). Where approach locking (note 2 `AR`) is not fitted this is time locking: the time always runs unless a train took the signal.
  - 8058A addendum p236: the HSR holding circuit "may only be released when the interlocking track circuit is de-energized or the signal lever is moved to another position."
  - Office side, 8082A p367: the signal stick relay in the machine checks "that no conflicting signal is being cleared or is time locked".
  - 8066A p267: "any attempt to clear an opposing signal will result in an incomplete control cycle".
  - 8059A p244: "instantaneous lockout of opposing signal levers, also between the switch unlock and signal levers."

## Answers to the specific questions

### a. Which relay starts the time, and where is it measured?

- The **ASR's back contact** starts the time element `TER`, and only once the signal's route check / stick relay is down and the signal is proven at stop (`RGPR` front or HR backs), with the first track section unoccupied (`TR` front in the TER feed). READ: 8055A sh3 p211; 8055 revised sh2 p216; 8058 revised p240; 8066A sh1 p269.
- The time is measured **at the field location, per signal lever**: one `TER` named for the lever and shared by its two directions (`6TER` for `6RASR` and `6LASR`; `4TER`; `3TER`) in 8055 revised, 8058 revised and 8066A. In the 1950-51 issue 8055A it is **per signal direction** (`2RTER`, `2LTER`, `6RTER`, `6LTER`). READ, same sheets.
- Not per route and not per approach. Whether a train is on the approach only decides if time is needed (the `AR` path), and that path is optional (note 2, p216).

### b. Two sets of switches close together, no intermediate signal

- 8055 (both issues) is this case: crossover 3-5 and switches 1-7 between one pair of home signals, tracks `1T` and `3T`.
- Signal control: the HR of a signal needs the lock relay of **every** switch group **back**, the second group by-passed when the switches that could lead to it are normal: `6RAHR` needs `3-5LR` back and (`1-7LR` back or `3NWCR`+`5NWCR`). READ, 8055 sh1 p215.
- Locking: each LR contains the ASRs of **all four** signals, and the detector track of the other group either outright (`3-5LR` has `1TPR` and `3TPR`) or conditionally (`1-7LR` has `1TPR`, and `3TR` unless `3NWCR`+`5NWCR`). READ, 8055 sh2 p216. Older issue: through route locking stick relays `3ELSR`/`3WLSR`, same by-pass. READ, 8055A sh3 p211.
- The route check relay runs through the correspondence relays of every switch in the route and the track repeaters. READ, p215.

### c. Does the stick / demand relay drop when the signal goes to stop for another reason?

- **Train passing: yes.** READ. 8055 p213: HSR contacts "remain closed until the Interlocking track circuit between home signals is de-energized or signal is coded to stop". 8055A p208: the HSR is reset by "an impulse from a back contact of the track relay and a front contact of the slow releasing track repeater relay". 8010 p43: released "by restoring the lever ... or by a train passing the signal and shunting the track relay". 8082A p368: `3TKSR` down "places 4RHSR normal".
- **Not everywhere.** 8036 p142: the holding circuit "may only be released by restoring the signal lever". 8043 p158: signals 2, 6, 8, 12, 14 release only by the lever; signals 4 and 10 "by pulling the signal lever, or by a train passing the signal".
- **Anything else (block relay, a track beyond the first, loss of correspondence): the stick relay stays up.** INFERRED from the circuits: on 8058 p240 and 8055 p215 those contacts are in the route check relay and the HR, not in the HSR. The only releases the addenda name are the lever / stop code and the interlocking track circuit. The stated purpose (8010 p43): "This prevents changing a cleared signal to 'stop' indication should an operator inadvertently move a switch lever in route or the opposing signal lever."

### d. Opposing signals: proven at stop, or only excluded by lever / stick relays?

- **Both.** READ.
- Excluded by stick relay: opposing `HSR` / `RCR` **back** contact in the route check relay (8058 p240; 8055 sh1 p215).
- Proven at stop: opposing `ASR` **front** contact in the route check relay and again in the HR chain; that ASR is up only with its own signal's HRs down / `RGPR` up and no time running (p216, p240, p269). The proof is therefore indirect, through the ASR, not a bare opposing `RGPR` contact in the HR circuit.
- Addenda: "opposing RCR de-energized and opposing ASR energized" (8055 p213); "opposing signals are at stop and not in time" (8055A p208); "that opposing signals are in the stop position" (8010 p43).
- Direct signal-at-stop contacts of conflicting signals also gate the function relay itself on 8055A sh4 p212 (INFERRED, section 7).

## Gaps and cautions

- No general nomenclature page exists in this book; the 8081A list is specific to that coded-track scheme.
- The own-back / opposing-front orientation of the two ASR contacts in the shared signal chain (8058 p240, 8066A p269) is INFERRED from the addenda plus the drawing; a human should confirm on the image at high zoom.
- 8027A's directional stick circuit was not traced contact by contact, and its addendum is OCR-damaged.
- Sheets not looked at visually are listed at the top; statements about them rest on addendum text.
- 8055 revised and 8058 revised carry a 1983 reprint header: they are later than the 1971 title of the book.


---

# Part 2: complete index of the manual

Added on the coordinator's request. Part 1 above is unchanged.

Sources: the contents page with dates (PDF p2, 1967 list; p1 is the same list headed 1971), the subject index (p3-10), each addendum's heading, and the title blocks. 92 entries. **8017 and 8062 are not in the contents and I found no such drawing.** The word "derail" does not occur anywhere in the OCR text, and neither does "maintainer".

Dates are the contents page's; where the book holds an older issue next to the listed one, both are named. Page ranges come from OCR of headings and title blocks; where a block of sheets was not opened the split between issues is not confirmed.

Coverage words, used exactly:

- **READ**: addendum read in full and at least one sheet looked at.
- **READ (addendum text only)**: addendum prose read in full or nearly; no sheet image opened.
- **SKIMMED**: only the first 500-800 characters of the addendum (or keyword hits) and the title block; no sheet image opened.
- **NOT READ**: title only.

No drawing had every sheet examined contact by contact.

| Dwg | Issue in book | Date (contents) | Sheets | PDF pages | What it is a circuit for | Tags | Coverage |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 8000 | A and B | B: Oct. 1967 | 1 | A p11-12; B p13-14 | Three and four aspect color light automatic signals, retained neutral polarized HD line relay, slow release D relay; AER approach lighting relay in series with the line. | ABS, SL | READ (addendum text only); 8000A addendum in full; 8000B opening; no sheet |
| 8001 | A and B | B: "Rev. 1947 A.M." | 1 | A p15-16; B p17-18 | Same, with biased neutral D line relay and a non-biased HR fed through a full-wave rectifier. | ABS | SKIMMED |
| 8002 | A and B | B: Oct. 1967 | 1 | A p19-20; B p21-22 | Same, with ordinary polarized line relay HDR and slow release neutral repeater. | ABS | SKIMMED |
| 8003 | A and B | B: Oct. 1967 | 1 | A p23-24; B p25-26 | Three and four aspect with relayed cut sections; neutral and retained neutral polar D relays; AE/AER approach and advance lighting. | ABS, SL, TC | SKIMMED |
| 8004 | A | Sept. 1947 | 1 | p27-28 | Four aspect color light, retained neutral polar HD and neutral BH relays; line shunt check. | ABS | SKIMMED |
| 8005 | A in book (contents lists B, Sept. 1966) | Sept. 1966 | 1 | p29-30 | Four aspect color light, biased neutral D with AH / BH relays, and polar HD variant. | ABS | SKIMMED |
| 8006 | A | Sept. 1947 | 1 | p31-32 | Searchlight automatic signals, polarized line taken directly to the mechanism; HDGPR repeats mechanism contacts and pole-changes the line to the rear. | ABS, MECH | SKIMMED |
| 8007 | A and B | B: Oct. 1967 | 1 | A p33-34; B p35-36 | Searchlight automatic signals with local control relays (biased neutral line relay, HR through rectifier). | ABS, MECH | SKIMMED |
| 8008 | A | Sept. 1947 | 1 | p37-38 | Coded track circuit with line wire for distant control, three aspect; continuously coding track, code transmitter and decoding. | TC, ABS | SKIMMED |
| 8009 | A and a later issue (letter illegible, "8009C"?) | Oct. 1967 | 1 | p39-40; p41-42 | Coded track circuits without line wires, three and four aspect; code following AR and neutral APR for approach lighting; HDGPR, ADR/BDR. | TC, ABS, SL | READ (addendum text only); p41 addendum in full; no sheet |
| 8010 | B | sh1, sh4 Sept. 1947; sh2-3 Sept. 1966 | 4 | add. p43-44; sheets p45-48 | Relay interlocking, local control, individual functions: route check network (HSR), signal control, approach locking, switch locking (LSR), call-on (COSR), lever lamps. | HS, ATL, RL, SM, SC, CO, OFF | READ; addendum in full; sheet 1 (p45) viewed at low zoom; sheets 2-4 not viewed |
| 8011 | A and B | sh1 Sept. 1966; sh2 Sept. 1947 | 2 | add. p49-52; sheets p53-54 | Highway grade crossing signals, automatic or manual; XR control relay, approach relays, receding directional stick relay. | HX | SKIMMED |
| 8012 | A | Sept. 1948 | 1 | p55-56 | Breakable dragging equipment detector with illuminated sign on approach signal; puts home signal to stop, bell and light at tower, push-button restore. | ALM | SKIMMED |
| 8013 | A | Sept. 1948 | 1 | p57-58 | Breakable dragging equipment detector without sign. | ALM | SKIMMED |
| 8014 | A in book (contents lists B, Sept. 1966) | Sept. 1966 | 1 | p59-60 | Spring switch at end of siding, one direction, normally clear signals with approach locking. | SM, ATL, ABS | SKIMMED |
| 8015 | A | "Rev. 1948 A.M." | 1 | p61-62 | Spring switch, siding signal cleared by train crew with a key-operated circuit controller; approach locking. | SM, ATL | SKIMMED |
| 8016 | A | Sept. 1948 | 1 | p63-64 | Falling rock and earth slide detector fence; detector stick relay ZDSR in signal control. | ALM | SKIMMED |
| 8018 | A | "Rev. 1948 A.M." | 1 | p65-66 | Lever control of an electric switch lock inside interlocking limits: WR lock relay, WCR correspondence relay, approach and route locking. | EL, SC, ATL | READ (addendum text only); addendum in full; no sheet |
| 8019 | A | Sept. 1948 | 1 | p67-68 | Electric switch lock with time locking only, and with time locking plus releasing track section; NWPR in signal controls. | EL, ATL | READ; addendum and sheet |
| 8020 | A | Sept. 1948 | 1 | p69-70 | Yard track indicator, direct wire: 12 indications over three wires. | YARD, OFF | SKIMMED |
| 8021 | A | "Rev. 1948 A.M." | 2 pages | add. p71-72; sheet p73 | Yard track indicator, code control (all-relay counting code). | YARD, CTC | SKIMMED |
| 8022 | A | Sept. 1948 | 4 | add. p74; sheets p75-78 | Electric interlocking machine with mechanical locking, dynamic switch indication; switch repeater relays, signal network checks opposing approach locking relay. | HS, SM, SC, ATL, OFF | SKIMMED |
| 8023 | A | sh1 Sept. 1948; sh2-4 "Rev. 1948" | 4 | add. p79-80; sheets p81-84 | Power interlocking (electric and electro-pneumatic) with mechanical locking, battery switch indication; lever lock magnets give approach / time locking and indication / detector locking. | HS, SM, SC, ATL, OFF | SKIMMED |
| 8024 | A | "Rev. 1948 A.M." | 2 | add. p85-86; sheets p87-88 | Coded track without line wires, direct code for three aspects and reverse code for full-block approach lighting and approach controls. | TC, ABS, SL | SKIMMED |
| 8025 | A | Sept. 1950 | 6 | add. p89-92; sheets p93-98 | Route type (entrance-exit push button) relay interlocking with line-of-light indication; automatic route release behind train. | HS, RL, ATL, CO, OFF | SKIMMED; p89 opening and keyword lines only |
| 8026 | A | Sept. 1948 | 1 | p99-100 | Two-wire traffic circuit between attended offices, relay type; FR traffic relay, block occupancy lights, bell. | TL, OFF | READ (addendum text only); addendum in full; no sheet |
| 8027 | A | sh1 Sept. 1948; sh2-4 Sept. 1949; sh5-6 Sept. 1950 | 6 | add. p101 (damaged); sheets p102-107 | Three aspect automatic signals, track signaled both directions (APB), three wire HD control; directional stick relays; sh6 approach pick-up of stick. | ABS | READ; sheet 1 (p102) viewed; addendum unreadable in OCR; sheets 2-6 not viewed |
| 8028 | C (two sheets of an earlier copy at p108-109) | Sept. 1957 | 3 | add. p110-111; sheets p112-114 (and p108-109) | Automatic interlocking, single track crossing single track; first train releases ASR to take the route; time releases. | XB, ATL, HS | SKIMMED |
| 8029 | A | sh1 Sept. 1948; sh2 Sept. 1949 | 2 | add. p115; sheets p116-117 | Three and four aspect, both directions, polar HD and slow release HP relays; directional stick held over HDR / HPR back contacts. | ABS | READ (addendum text only); addendum in full; no sheet |
| 8030 | A | Sept. 1950 | 2 | add. p118-119 (again p122-123); sheets within p120-132 | Remote control of one switch and its signals by direct wire, four wires (scheme 1); lock relay 3LSR prevents storage of switch control. | CTC, HS, SM, SC, OFF | READ (addendum text only); addendum in full; no sheet |
| 8031 | A | Sept. 1950 | 2 | same addendum; sheets within p120-132 | Same, five wires (scheme 2); lock relays checked down in signal control; 3WK correspondence light. | CTC, HS, SM, SC, OFF | READ (addendum text only); addendum in full; no sheet |
| 8032 | A | Sept. 1948 | 1 | p133-134 | Self-restoring dragging equipment detector with illuminated "DE" sign. | ALM | SKIMMED |
| 8033 | A | Sept. 1949 | 1 | p135-136 | Power distribution at a signal location and at a location with low-voltage switch machines; split battery; polarity checking relay for vital polar circuits. | PWR | SKIMMED |
| 8034 | A | Sept. 1949 | 2 | add. p137; sheets p138-139 | Relay type interlocking for a movable bridge: signals interlocked with rail locks / bridge devices. | XB, HS | SKIMMED |
| 8035 | A | Sept. 1949 | 1 | p140-141 | Traffic locking between attended offices using electric lever locks on the traffic levers. | TL, OFF | SKIMMED |
| 8036 | A | Sept. 1949 | 3 | add. p142; sheets p143-145 | Remote control relay interlocking, direct wire: HSR and NLPR in the machine, WR / WLPR switch control, route locking stick relays with sectional release, CO / COS. | CTC, HS, ATL, RL, SM, SC, CO, OFF | READ (addendum text only); addendum in full; no sheet |
| 8037 | A | Sept. 1949 | 1 | p146-147 | Electric switch lock, automatic release, time and approach locking, one direction; releasing track circuit, door contact or stick push button. | EL, ATL | READ (addendum text only); addendum in full; no sheet |
| 8038 | A | Sept. 1949 | 1 | p148-149 | Coded cab signal control superimposed on d.c. track circuits, one direction (75 / 120 / 180 code). | CAB, TC | SKIMMED |
| 8039 | A | Sept. 1949 | 1 | p150-151 | Same, both directions; approach energization of cab signal energy. | CAB, TC | SKIMMED |
| 8040 | A | Sept. 1949 | 1 | p152-153 | Bridge alignment detector (BDR), high water detector (DSR stick), fire detector; contacts in signal control. | ALM, XB | SKIMMED |
| 8041 | A | Sept. 1949 | 1 | p154-155 | OS-ing devices: non-directional with time cut-out (TER, TESR), and directional for non-signaled territory; tone on telephone line. | OS | SKIMMED |
| 8042 | A | Sept. 1949 | 1 | p156-157 | Trap circuits for dead sections: center track stick relay XTSR that cannot re-energize unless an outside track is occupied. | TC | SKIMMED |
| 8043 | A | Sept. 1950 | 4 | add. p158-159; sheets p160-163 | Relay interlocking, local control, signal levers in the track diagram: HSR, COSR, approach and time locking, route locking, LSR / lock stick, switch call relay CWR. | HS, ATL, RL, SM, SC, CO, OFF | READ (addendum text only); addendum in full; no sheet |
| 8044 | A | Sept. 1950 | 1 | p164-165 | Three aspect color light, both directions, two-wire polarized HD line; quick pick-up stick relays; needs traffic control. | ABS | READ (addendum text only); addendum in full; no sheet |
| 8045 | A | Sept. 1950 | 1 | p166-167 | Three aspect searchlight, both directions, two-wire direct line to mechanisms; HDGPR. | ABS, MECH | READ (addendum text only); addendum in full; no sheet |
| 8046 | A | Sept. 1950 | 1 | p168 (no addendum found) | Approach lighting circuits, full block, for plans 8044A and 8045A (AER). | SL | NOT READ; title block only |
| 8047 | A | Sept. 1950 | 4 | add. p169-170; sheets p171-174 | Coded track for four aspect searchlight signals, rectified a.c. operation, one direction. | TC, ABS | SKIMMED |
| 8048 | A | sh1 Sept. 1950; sh2 Oct. 1960 | 2 | add. p175-176 (again p179-180); sh1 p177 (annotated copy p181); sh2 p178, p182 | Electric switch lock: sh1 automatic with time and approach locking and releasing section, four line-transfer schemes (NWPR, EHPR, WHPR, TER, WL); sh2 manual control over an audio overlay (WLSR, WLR). | EL, ATL | READ; both addenda and sheet 1; sheet 2 not viewed |
| 8049 | A | Sept. 1950 | 1 | p183-184 | Spring switch at end of siding, one direction, semi-automatic signals by direct wire lever; 21ZR lever repeater, A21TPSR stick, 21RASR approach and time locking. | SM, ATL, HS | SKIMMED |
| 8050 | A | Sept. 1950 | 1 | p185-186 | Spring switch at end of siding, approach-cleared signals; 21AR gives approach clearing and approach locking. | SM, ATL | SKIMMED |
| 8051 | A | Sept. 1950 | 1 | p187-188 | Four-indication coded cab signal superimposed on d.c. track circuits at an interlocking. | CAB | SKIMMED |
| 8052 | original, B and C | B: Oct. 1959 | 2 | add. p189, p191-193, p196-197; sheets p190, p194-195, p198-199 | Highway crossing signals, selective speed control: timing section and timing relay give separate starts for fast and slow trains; time and switch cut-out. | HX | SKIMMED; page split between issues not confirmed |
| 8053 | B and C (an earlier sheet at p200) | B: Sept. 1953 | 1 | add. p201, p203; sheets p200, p202, p204 | Automatic highway crossing gates with flashing lights; XTPR control relay, directional stick relays, gate relay XGNPR. | HX | SKIMMED |
| 8054 | A | Sept. 1950 | 1 (two pages) | add. p205; sheets p206-207 | Train order signals: searchlight, unit light and electric semaphore; light-out relay LOR; indication lamps from mechanism contacts. | MECH, SL, OFF | SKIMMED |
| 8055 | A | Sept. 1951 | 4 | add. p208; sheets p209-212 | Relay interlocking by coded remote control: HSR function relays, HSPR route check, ASR and per-signal TER, route locking stick relays, LR, WSR. | CTC, HS, ATL, RL, SM, SC, CO | READ; addendum; sheets 3 and 4 viewed; sheets 1-2 not viewed |
| 8055 (revised) | no letter; 1983 reprint | not in 1967 contents | 9 | add. p213-214; sheets p215-223 | Re-drawn 8055: RCR route check, ASR, shared TER, LR; sheets 4-9 add an electrically locked hand-operated switch inside the interlocking (RWSR unlock, WL). | CTC, HS, ATL, SM, SC, EL, CO | READ; addendum; sheets 1, 2, 3, 5, 6 viewed; 4, 7, 8, 9 not viewed |
| 8056 | A | Sept. 1951 | 4 | add. p224-225; sheets p226-229 | Relay interlocking for a railroad crossing at grade, local control; route check network. | XB, HS, ATL, OFF | SKIMMED |
| 8057 | A | Sept. 1951 | 3 | add. p230-232; sheets p233-235 | Movable bridge interlocking, electric with mechanical locking: signals with smashboards, rail locks, bridge locks; sequence to lock span and clear signals. | XB, HS, ATL, OFF | SKIMMED |
| 8058 | A | Sept. 1951 | 2 | add. p236; sheets p237-238 | Remote control of one switch and color light signals, code control, three-wire HD line (continues 8027A). | CTC, HS, ATL, SM, SC | READ (addendum text only); addendum in full; sheets not viewed |
| 8058 (revised) | no letter; 1983 reprint | not in 1967 contents | 1 | add. p239; sheet p240 | Re-drawn 8058 on one sheet: HSR, RCR, AHR, ASR, TER, LR, NWSR / RWSR, NWCR / RWCR. | CTC, HS, ATL, SM, SC | READ; addendum and sheet |
| 8059 | A | Sept. 1951 to Sept. 1956 | 8 | add. p241-245; sheets p246-253 | Normally de-energized coded track, traffic control without line wires: H / D decoding, FPR, directional stick tumble-down, switch lock location, end of siding, machine circuits (TFZR, FSR). | CTC, TC, ABS, EL, TL, OFF, NOM | READ (addendum text only); addendum in full; no sheet |
| 8060 | A | Sept. 1951 | 1 | p254-255 | Three and four aspect color light, biased neutral D, retained neutral H, slow release AD relays; two-wire double break HD without line shunt. | ABS | SKIMMED |
| 8061 | A | sh1-2 Sept. 1951; sh3 Sept. 1953 | 3 | add. p256; sheets p257-259 | Light-out protection so that a less restrictive aspect is not displayed: two-unit searchlight and color light signals, double coil light-out relay, approach lighting. | SL, MECH | SKIMMED |
| 8063 | A | Sept. 1952 | 1 | add. p260-261; sheet p262 | Control and indication of a remote block signal by coded carrier over a telephone line. | CTC | SKIMMED |
| 8064 | A | Sept. 1952 | 1 | p263-264 | Traffic control between an attended and a direct-wire remote interlocking: FR, FPR, lever lock. | TL | SKIMMED |
| 8065 | A | Sept. 1952 | 1 | p265-266 | Same, to a coded remote interlocking. | TL, CTC | SKIMMED |
| 8066 | A | sh1-2 Sept. 1952; sh3 Oct. 1955 | 3 | add. p267-268; sh1 p269, sh2 p270, sh3 p271 | CTC end of siding on a two-wire HD line: GZR, GZPR, ASR, TER / TEPR, LR, HDR, FR; sh2 function control and indication; sh3 machine traffic locking. | CTC, HS, ATL, SM, SC, TL, OFF, ABS | READ; addendum and sheet 1; sheets 2-3 title and notes only |
| 8067 | A | Sept. 1952 | 1 | p272-273 | Spring switch, both directions, siding signal cleared by push button; 3TESR, clockwork release 3TE, directional stick 2SR. | SM, ATL, ABS | READ (addendum text only); addendum in full; no sheet |
| 8068 | A | Sept. 1952 | 1 | p274-275 | Spring switch, both directions, siding signal normally clear. | SM, ABS | SKIMMED |
| 8069 | A | Sept. 1952 | 1 | p276-277 | Coded selective OS-ing device (stepping switch code on telephone line). | OS | SKIMMED |
| 8070 | B | Sept. 1957 | 2 | add. p278; sheets p279-280 | Automatic interlocking, single track crossing, using route relays RR as a preliminary route check. | XB, HS, ATL | SKIMMED |
| 8071 | A | Sept. 1953 | 7 | add. p281-284; sheets p285-290 | Route type interlocking with movable point route indicators: GZR, AHR, LSR switch locking stick, LR, preliminary lock relay, ASR, route locking. | HS, RL, ATL, SM, SC, CO, OFF | SKIMMED; p283 in full, other pages by keyword |
| 8072 | A | Sept. 1953 to Sept. 1956 | 16 in contents, 19 in index | add. p291; sheets p292-310 | Classification yard: hump and trimmer signals, retarder control, switch control and indication. | YARD, SM, SC | SKIMMED |
| 8073 | A | Sept. 1953 | 1 | p311-312 | Remote block signal by coded carrier, indication by inverse coded carrier. | CTC | SKIMMED |
| 8074 | A | Sept. 1953 to Sept. 1956 | 12 | add. p313-316; sheets p317-327 | Traffic control on normally energized coded track: end of siding, intermediates, electric lock locations (sh6, sh10), cut sections, machine circuits. | CTC, TC, ABS, EL, TL, OFF | READ (addendum text only); addendum in full (OCR lost line starts on p314, p316); no sheet |
| 8075 | A | Sept. 1953 | 2 | add. p328; sheets p329-330 | Wayside circuits for intermittent inductive train stop: inductor closed for proceed. | CAB | SKIMMED |
| 8076 | B | Jan. 1961 | 1 | add. p331-332; sheet p333 | Electric switch locks on a crossover between two main tracks: time and approach locking, releasing sections, NWPR, HPR, TER. | EL, ATL | READ (addendum text only); addendum in full; no sheet |
| 8077 | A | Oct. 1954 | 1 | p334-335 | Spring switch at end of siding, single track, all signals normally clear, approach and time locking, directional stick. | SM, ATL, ABS | SKIMMED |
| 8078 | A | Oct. 1954 | 2 | add. p336-338; sheets p339-340 | Continuous cab signal with speed control, one direction. | CAB | SKIMMED |
| 8079 | A | Sept. 1956 | 1 | add. p341-342; sheet p343 | Approach signal fourth aspect by coding a two-wire polarized line with a flasher relay. | ABS | SKIMMED |
| 8080 | B | Oct. 1959 | 3 in contents, 6 in index | add. p344-345; sheets p346-348 | Automatic signal protection of a movable bridge without mechanical locking; bridge tender levers; 3TPSR. | XB, ABS | SKIMMED |
| 8081 | A | Sept. 1958 | 9 | add. p349-357; sheets p358-366 | Traffic control on alternately reversing polar coded track, slow code: AR, CPR, PLR, TDR, HR, DR, FSR, SR, BKR; includes the nomenclature list. | CTC, TC, ABS, TL, NOM | READ (addendum text only); p349-355 read; p356-357 not; no sheet |
| 8082 | A | Sept. 1958 | 7 | add. p367-373 (1984 re-issue p384-386); sheets p374-380 (re-drawn p381-383) | Modified traffic control, two-wire line, power switch one end and spring switch the other: full operating sequence with office relays (GR, GSAR, KR) and field HSR, ASR, LR, NRWSR. | CTC, HS, ATL, SM, OFF, ABS | READ (addendum text only); p367-370 read; p371-373 and p384-386 not; no sheet |
| 8083 | A | Sept. 1958 | 1 | add. p387-388; sheet p389 | Interconnection of highway crossing signals with highway traffic signals. | HX | SKIMMED |
| 8084 | A | Sept. 1958 | 1 | add. p390; sheets p391-392 | Highway crossing: time cut-outs, receding cut-out, meeting trains; time element check repeater stick relays. | HX | SKIMMED |
| 8085 | A | Sept. 1958 | 4 | add. p393-395; sheets p396-399 | Automatic interlocking with automatically timed route selection and re-clearing. | XB, HS, ATL | SKIMMED |
| 8086 | A | Oct. 1959 | 2 | add. p400-401; sheets p402-403 | Automatic control of signals and switches for single track between ends of double track: RSR, ASR, NTEPR, SR hold-out, CSR manual release. | HS, SM, ATL, ABS | SKIMMED; keyword lines only |
| 8087 | A | Oct. 1960 | 1 | p404-405 | Block indication to the office by audio overlay on the two-wire signal line. | OS, CTC | SKIMMED |
| 8088 | A | sh1 Nov. 1960; sh2 Oct. 1960 | 2 | add. p406; sheets p407-408 | Remote control and indication of electric switch heaters and gas / oil snow blowers. | OTHER, SM | SKIMMED |
| 8089 | A | Oct. 1960 | 1 | p409-410 | Dual-control power switch machine: selector lever position in the correspondence circuit (NWCR / RWCR, NJPR). | SM, SC | READ (addendum text only); addendum in full; no sheet |
| 8090 | A and B | sh1-2 Oct. 1962; sh3 Oct. 1963 | 3 | add. p411-412, p419-420; sheets p413-418, p421-423 | Highway crossing protection with audio frequency overlay track circuits for island and approach. | HX, TC | SKIMMED |
| 8091 | new drawing, 1985 reprint | not in 1967 contents | 1 | p424-425 | Highway crossing warning devices with stick release timer and test switch. | HX | SKIMMED |

Tag key: `TC` = track circuit / detection; `SM` = switch machine control (power, dual-control, spring, hand-throw); `SC` = switch correspondence and indication; `EL` = electric switch lock; `DR` = derail; `SL` = signal lighting and lamp-out / light-out protection; `MECH` = signal mechanism (semaphore, searchlight) and stop-proving; `HS` = home signal control; `ATL` = approach and time locking; `RL` = route and sectional release locking; `TL` = traffic locking between control points; `ABS` = automatic block / APB; `CTC` = CTC or remote-control code / field station circuits; `OFF` = office or machine circuits; `CO` = call-on / restricting; `XB` = crossings at grade and movable bridges; `HX` = highway crossing warning; `PWR` = power supply, power-off and battery; `ALM` = maintainer call, alarms, fire / slide / high-water / dragging detectors; `NOM` = nomenclature and symbols; `CAB` = cab signal, train stop, speed control (added tag); `YARD` = classification yard and yard track indicators (added tag); `OS` = OS-ing, annunciation and block indication to an office (added tag); `OTHER` = other.

## Coverage by subject

| Subject | Count | READ | READ (addendum text only) | SKIMMED | NOT READ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| track circuit / detection | 12 | - | 8009, 8059, 8074, 8081 | 8003, 8008, 8024, 8038, 8039, 8042, 8047, 8090 | - |
| switch machine control (power, dual-control, spring, hand-throw) | 25 | 8010, 8055, 8055 (revised), 8058 (revised), 8066 | 8030, 8031, 8036, 8043, 8058, 8067, 8082, 8089 | 8014, 8015, 8022, 8023, 8049, 8050, 8068, 8071, 8072, 8077, 8086, 8088 | - |
| switch correspondence and indication | 16 | 8010, 8055, 8055 (revised), 8058 (revised), 8066 | 8018, 8030, 8031, 8036, 8043, 8058, 8089 | 8022, 8023, 8071, 8072 | - |
| electric switch lock | 8 | 8019, 8048, 8055 (revised) | 8018, 8037, 8059, 8074, 8076 | - | - |
| derail | 0 | - | - | - | - |
| signal lighting and lamp-out / light-out protection | 7 | - | 8000, 8009 | 8003, 8024, 8054, 8061 | 8046 |
| signal mechanism (semaphore, searchlight) and stop-proving | 5 | - | 8045 | 8006, 8007, 8054, 8061 | - |
| home signal control | 23 | 8010, 8055, 8055 (revised), 8058 (revised), 8066 | 8030, 8031, 8036, 8043, 8058, 8082 | 8022, 8023, 8025, 8028, 8034, 8049, 8056, 8057, 8070, 8071, 8085, 8086 | - |
| approach and time locking | 30 | 8010, 8019, 8048, 8055, 8055 (revised), 8058 (revised), 8066 | 8018, 8036, 8037, 8043, 8058, 8067, 8076, 8082 | 8014, 8015, 8022, 8023, 8025, 8028, 8049, 8050, 8056, 8057, 8070, 8071, 8077, 8085, 8086 | - |
| route and sectional release locking | 6 | 8010, 8055 | 8036, 8043 | 8025, 8071 | - |
| traffic locking between control points | 8 | 8066 | 8026, 8059, 8074, 8081 | 8035, 8064, 8065 | - |
| automatic block / APB | 29 | 8027, 8066 | 8000, 8009, 8029, 8044, 8045, 8059, 8067, 8074, 8081, 8082 | 8001, 8002, 8003, 8004, 8005, 8006, 8007, 8008, 8014, 8024, 8047, 8060, 8068, 8077, 8079, 8080, 8086 | - |
| CTC or remote-control code / field station circuits | 17 | 8055, 8055 (revised), 8058 (revised), 8066 | 8030, 8031, 8036, 8058, 8059, 8074, 8081, 8082 | 8021, 8063, 8065, 8073, 8087 | - |
| office or machine circuits | 19 | 8010, 8066 | 8026, 8030, 8031, 8036, 8043, 8059, 8074, 8082 | 8020, 8022, 8023, 8025, 8035, 8054, 8056, 8057, 8071 | - |
| call-on / restricting | 7 | 8010, 8055, 8055 (revised) | 8036, 8043 | 8025, 8071 | - |
| crossings at grade and movable bridges | 8 | - | - | 8028, 8034, 8040, 8056, 8057, 8070, 8080, 8085 | - |
| highway crossing warning | 7 | - | - | 8011, 8052, 8053, 8083, 8084, 8090, 8091 | - |
| power supply, power-off and battery | 1 | - | - | 8033 | - |
| maintainer call, alarms, fire / slide / high-water / dragging detectors | 5 | - | - | 8012, 8013, 8016, 8032, 8040 | - |
| nomenclature and symbols | 2 | - | 8059, 8081 | - | - |
| cab signal, train stop, speed control (added tag) | 5 | - | - | 8038, 8039, 8051, 8075, 8078 | - |
| classification yard and yard track indicators (added tag) | 3 | - | - | 8020, 8021, 8072 | - |
| OS-ing, annunciation and block indication to an office (added tag) | 3 | - | - | 8041, 8069, 8087 | - |
| other | 1 | - | - | 8088 | - |

A drawing with several tags is counted under each. "Count" for derail and for a general nomenclature / symbols page is zero: the manual has none. The two `NOM` entries are lists inside the 8059A and 8081A addenda.

## Pointers for a later pass (subjects outside the original seven items; nothing here was traced)

All from addendum openings or keyword hits; treat as SKIMMED.

- **Light-out protection and approach lighting** (8061A p256-259, 8046A p168, 8054A p205-207, 8000-8009 addenda): relays named `LOR` (light out relay, in series with the lamp; "double coil light out relay"), `AER` / `AE` (approach lighting relay in series with the HD line, slow release), `APR`. 8061's stated purpose: "to prevent display of less restrictive aspects". 8054: a `LOR` contact makes the office indication lights dark when the signal lamp is burned out.
- **Signal mechanism and stop-proving** (8006A p31, 8045A p166, 8054A, 8055 sh3 p217): `HDGPR` "repeat the signal mechanism contacts" and pole-change the line to the rear, so that a signal that fails to clear holds the one behind at approach; `RGPR` proves a signal at stop from HR back contacts (color light) or the mechanism's RG contact (searchlight, 8066A sh1 p269).
- **Switch machines**: dual control selector lever in correspondence (8089A p409-410); spring switches with signal protection (8014, 8015, 8049, 8050, 8067, 8068, 8077; 8082 for a spring switch end of a CTC siding); power machine control and indication with overload reference "SEE PLAN 8023A, SHEET 4" (8055A sh3 p211; 8023A p79-84 mentions indication and detector locking); switch heaters and snow blowers with remote control and indication (8088A p406-408).
- **Electric lock as an appliance**: contacts named on the drawings are the door contact or latch / padlock keeper contact, the lock armature contact (lock normal), the switch circuit controller (X, NB), and an "unlock indication lamp" at the lock (8019A p67-68).
- **Power-off**: a `POR` relay appears in indication circuits (8055A sh4 p212: "POR" in the indication code starting and indication circuits) and on p109, p136 (8033A power distribution), p231, p258, p375. Not read beyond the name.
- **Detectors** (8012, 8013, 8016, 8032, 8040): each is a normally energized detector (stick) relay whose front contact is in a signal control, with an indication and bell at the tower and a manual restore (push button) for the breakable types.
- **Track circuit details**: slow pick-up `TPR` for "momentary loss of shunt protection" (p214, p239, p268); trap circuit stick relay `XTSR` (8042A p156); polarity rules at insulated joints (8059A p241-242).
- **Office indications**: 8055A sh4 p212 lists what a field station reports (track, switch N / R correspondence, signal clear / stop via `RGPR`, time running via `TEKR`, approach `AR`, `POR`); addenda p214 and p239 list them in words.

# Part 3: rulings and refinements

## Rulings of the owner on these notes (2026-12-10)

| Subject | Ruling |
| :--- | :--- |
| Opposing signals | They are terms of a route. The logic makes no assumption from the opposing masts' own equations; it verifies them at stop and not in time in its own circuit (8055A p208). |
| A time element that runs | One time element belongs to a signal, whether the signal has one direction or two. While it runs the direction does not matter: the signal is at stop, and that part of the interlocking is locked until the time has run. |
| An unlocked hand-thrown switch | Both: unlocking interrupts the signal line controls through the switch's normal repeater `NWPR` (section 5), and the track circuit that covers the switch reads occupied, until the switch is locked again at normal. |
| A switch in a route whose point lock is not home, or that is out of correspondence or in motion | Both `NWK` and `RWK` drop. That breaks the `HR` circuit at once and puts the signal to stop. "Unlocked" here is the point lock, not the switch lock. A layout has no point lock and takes the report as the proof. |
| A switch lock released by the dispatcher | The signals over the switch are at stop because the lock is released, whatever the points do meanwhile. The release ends only when the dispatcher puts the lever back to locked and codes it; a crew relocking in the field does not end it. |
| Names | `LR` is the relay that says the points are free. The letters `WL` belong to the switch lock alone (`WLS`, `WLK`, `WLQK`). `docs/Codeline.md` and `docs/Background.md` used `WLR` for the first and are corrected. |
| What the catalog documents | Codeline's requirements for a layout, with a modeler's simplification, and not the prototype. These circuits settle what the behavior must be. The entries state it over Codeline's own facts, and name a relay only as a cross-reference. The switch lock is a simulated fact of the switch; there is no lock magnet and no relay that drops. |
| Where the coordination lives | The two-stage clearing, the release and the time element are the field unit's vital logic, the library that joins the objects. They do not go away; they are not the signal's, the route's or the switch's own. |
| Redundancy | The layers of locked and proven are meant to repeat each other, so that each is safe when another fails. |
| `HSR` held "until the Interlocking track circuit between home signals is de-energized or signal is coded to stop" | Possibly an indirect reference to fleeting: without it the stick drops under the train, with it the signal clears again for a following train. Not a statement about other causes of a drop. |
| Signal lighting, light-out, stop-proving | Not carried into Codeline. For a mast, shown is commanded. |
| Detectors, track circuit details | Not carried. They are inside the layout's devices (hysteresis and the like). |
| Switch machine variants | To be read, for the kinds of switch. |

## Rulings of the owner on the terms of the objects (2026-12-10)

These settle how the catalog (`docs/DataModelObjects.md`) uses the relays.

- **An object's operating state is its relays.** Each is a term of the object, under
  the relay's name without the final "R". The purpose is a tool that watches a field
  unit and draws its logic as the circuits draw it. A relay whose mechanism a layout
  lacks has no term.
- **Logical attributes and commands are admitted by one test**: their Structured Text
  uses only the object's own terms. Commands take no arguments, and a term that is
  written from outside has a pair of them.
- **Dependency runs one way.** The interlocking reads the objects. An object reads
  itself and its parts. What an object needs of another arrives as an input term that
  the interlocking writes. The interlocking holds no state about an object.
- **`LR` is the switch's gate**, as the manual has it: dropped, the control circuit of
  the switch is cut. It is not the point lock, which a layout does not have, and it is
  not the switch lock. The interlocking writes it with `enable()` and `disable()`, and
  the switch itself refuses `normal()`, `reverse()` and `unlock()` while it is dropped.
- **`WL` is the switch lock** (`WLS`, `WLK`): the dispatcher's authority for a crew.
- **The switch's proven pair is `NWC`, `RWC`** (`NWCR`, `RWCR`). `NWK` and `RWK` are
  the code line's names for them. The bare point contacts have no relay and no term.
- **A signal is cleared by two consents**: its request (`LHS`, `RHS`) and the
  interlocking's route check for one mast (`RC`, by `allow()` and `deny()`). The stick,
  the time element and `H` and `D` are the signal's own.
- **A signal that is not fleeted is a stick signal**: `fleet()` and `stick()` write
  `FL`.
- **The approach is an input of the signal** (`LAR`, `RAR`). It is wanted because the
  prototype's time elements ran for one to ten minutes.

## Corrections to Part 1

- **The nomenclature list on p349-351 belongs to coded track circuits** ("four polarity
  codes"). The owner's note: "code responsive" is said of coded track circuits, which
  carry the signal through the rails between locations instead of over line wires. The
  list's last entry is `TPR`, the track repeater relay (Part 1 gives `TFR`, an OCR
  error). Its `FSR` is the traffic stick relay and `SR` the directional (APB) stick
  relay with an 8-second release.

## Break and shunt of the HD line (2026-12-10)

The addenda of the automatic signal drawings near the front of the manual (p11, p15,
p19, p27, p29) say, in nearly the same words: "This circuit shows double break and shunt
of the HD line circuit over contacts of the track relays, illustrating a method of
checking the shunt jumper." READ from the text; the drawings were not looked at.

What it states: when a track relay drops, its contacts both open the HD line and shunt
it. The line is not only interrupted. What it does not state: that a switch or its lock
shunts the rails of the track circuit. That is still NOT FOUND in the manual.

The owner's conclusion: breaking the signal chain and shunting are used together, so
both earlier statements about an unlocked switch were right. For the model the result
for the signals is the same either way, H is lost in both directions. The one thing
that differs is whether the track circuit also reads occupied, and so indicates
occupied at the office. Ruled: it does.

## The circuits as Structured Text

A relay circuit is one assignment in Structured Text (IEC 61131-3). A relay is `TRUE`
when it is picked. A front contact is the relay's name, a back contact is `NOT` the
name, contacts in series are `AND`, and parallel paths are `OR`. A stick circuit names
its own relay on the right-hand side. A time element is a `TON` timer.

The transcriptions below are made from the chains in Part 1, section by section, and
carry the same marks. They are not checked against the drawings a second time.

### 8058 revised: one switch (3), one signal (4), both directions. p240, addendum p239.

```
(* Route check, direction R. READ. The drawing has one 4RCR for both directions;
   it is written here for each direction. *)
RCR_4R := HSR_4R AND NOT HSR_4L AND ASR_4L
          AND HDR_4R AND TPR_3 AND (NWCR_3 OR RWCR_3);

RCR_4L := HSR_4L AND NOT HSR_4R AND ASR_4R
          AND (HDR_4L OR RWCR_3) AND TPR_3 AND (NWCR_3 OR RWCR_3);

(* Signal control, head A, direction R. Members READ; which ASR contact is back and
   which is front is INFERRED from the sheet and READ in the addendum. *)
AHR_4R := HSR_4R AND NOT ASR_4R AND TER_4_at_rest AND NOT LR_3
          AND RCR_4R AND ASR_4L AND NWCR_3;

(* Approach and time locking, direction R. READ. *)
ASR_4R := (NOT HSR_4R OR NOT RCR_4R) AND NOT AHR_4R AND NOT CHR_4R
          AND (TER_4.Q
               OR (NWCR_3 AND AR_4R)              (* note 2: where approach locking is fitted *)
               OR (NOT TPR_3 AND NOT TR_4R)       (* the train has taken the signal *)
               OR ASR_4R);

(* One time element for the signal. READ: fed through a back contact of either ASR
   and a front contact of 3TR. *)
TER_4(IN := (NOT ASR_4R OR NOT ASR_4L) AND TR_3, PT := T#...);

(* Switch lock relay. READ. *)
LR_3 := ASR_4R AND ASR_4L AND TPR_3;
```

### 8055 revised: four switches (1, 3, 5, 7), signals 2 and 6. p215, p216, addendum p213.

```
(* Route check of 6R. READ as a list of members; the selection of the switch
   correspondence contacts by route is not transcribed. *)
RCR_6R := HSR_6R AND NOT RCR_6L AND NOT RCR_2L AND ASR_6L
          AND (switch correspondence relays of the route) AND TPR_3;

(* Signal control. READ. The lock relay of the second group of switches is
   by-passed when the switches that lead to it are normal. *)
AHR_6R := RCR_6R AND (head selected by switch correspondence)
          AND NOT ASR_6R AND TER_6_at_rest
          AND (NOT LR_1_7 OR (NWCR_3 AND NWCR_5)) AND NOT LR_3_5;

AHR_2R := RCR_2R AND NOT ASR_2R AND TER_2_at_rest AND NOT LR_1_7 AND NOT LR_3_5;

(* Approach and time locking. READ. *)
ASR_6R := RGPR_6R AND NOT RCR_6R
          AND (TER_6.Q
               OR ((NOT TR_1 OR NWCR_5) AND NOT TR_3)   (* two-track restoring *)
               OR ASR_6R);

(* One time element for each signal, shared by its two directions. READ. With an
   electronic timer the feed also passes RGPR front and HR back (note 3). *)
TER_6(IN := (NOT ASR_6R OR NOT ASR_6L) AND TR_3, PT := T#...);
TER_2(IN := (NOT ASR_2R OR NOT ASR_2L) AND TR_1, PT := T#...);

(* Switch lock relays. READ. *)
LR_3_5 := ASR_6R AND ASR_6L AND ASR_2R AND ASR_2L AND TPR_1 AND TPR_3;
LR_1_7 := ((ASR_6R AND ASR_6L AND TR_3) OR (NWCR_3 AND NWCR_5))
          AND ASR_2R AND ASR_2L AND TPR_1;
```

### 8055A (1950-51 issue), sheet 3: route locking stick relays. p211.

```
(* READ. HSPR is this issue's route check relay. *)
ASR_2R  := NOT HSPR_2R AND RGPR_2R
           AND ((AR_2R AND NWCR_1) OR NOT TR_1 OR TER_2R.Q OR ASR_2R);
TER_2R(IN := NOT HSPR_2R AND RGPR_2R AND NOT ASR_2R AND TR_1, PT := T#...);

ELSR_3  := ASR_6R AND TER_6R_at_rest AND (TR_3 OR ELSR_3);
WLSR_3  := ASR_6L AND (TR_3 OR WLSR_3);

LR_3_5  := TR_1 AND TER_2L_at_rest AND ASR_2L AND ASR_2R
           AND ELSR_3 AND WLSR_3 AND TR_3;
```

### Electric lock on a hand-thrown switch: 8019A p68, 8048A p175-177.

```
(* READ from the addenda. *)
NWPR := switch_normal AND lock_normal AND door_closed AND TER_at_rest;

(* Both line circuits past the switch pass a front contact of NWPR. READ. *)
HD_to_the_signal_in_rear := HD_from_the_block_in_front AND NWPR AND TR;

(* 8048A: with NWPR down the line energy goes to the approach relays of the lock. *)
WL := NOT NWPR AND ((EHPR AND WHPR) OR TER.Q);          (* entering the main track *)
```

### Switch control and the lock inside an interlocking: 8055 revised, p213, p216, p220.

```
(* READ from the addendum: a code pulse picks the stick only with LR up. *)
NWSR_3 := (code_N AND LR_3_5) OR (NWSR_3 AND NOT RWSR_3);
NWCR_3 := switch_3_indicates_normal AND NWSR_3;

(* The hand-thrown switch 7 with an electric lock. READ off sheet 6. *)
NWCR_7 := NOT RWSR_7 AND circuit_controller_normal AND lock_7_normal;
WL_7   := RWSR_7 AND (LR_1_7 OR NOT TR_1);
```

Not yet transcribed: 8066A (the `GZR` and `GZPR` scheme), the directional stick relay
of 8027A (not traced), switch control and correspondence, call-on.

