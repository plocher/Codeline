# Simulation: Running a Layout Without Hardware

A simulated layout is the real Vital Field Logic and the real Smart Appliance cores, with simulated drivers below them. One **station host** process runs each station. An on-screen office and field view talk to the hosts through an MQTT broker, exactly as a real office and real appliances would.

This document covers what is specific to the simulation: the launcher, the page, the simulation channel (the physical world), the simulation clock, and the debug channel. None of these are part of the [**Code Line Interface**](codeline/README.CodeLine.md) or the [**Smart Appliance Interface**](SmartAppliances.md). A real layout has none of them.

---

## 1. Starting a Layout

```bash
uv run python tools/run_layout.py
```

The launcher starts these, all on `127.0.0.1`, and stops them again on Ctrl-C:

- **A broker** (`mosquitto`) with a temporary configuration: an MQTT listener for the hosts and command-line tools, and a WebSockets listener for the page. It is anonymous and keeps nothing on disk.
- **One station host** (`build/codeline_host`) for each station of the project file. A station that does not derive or does not start is reported and skipped.
- **An HTTP server** for the page. It serves `/web/` and the panel files `/build/*.json`, and nothing else of the repository.

Whatever is missing or out of date is built first through `make`. A stop is clean: each host is told to stop first, so every retained topic of the layout reads `UNAVAILABLE` before the broker goes.

| Option | Default | Meaning |
| :--- | :--- | :--- |
| `--stations A,B,...` | every station | The stations to run. |
| `--port N` | `1883`, or a free port if that is taken | The broker's MQTT port. |
| `--ws-port N` | `9001` | The broker's WebSockets port, for the page. |
| `--http-port N` | `8080` | The page's HTTP port. |
| `--time-locking-ms N` | each station's own value | Time-locking duration for every host. A short value suits a demonstration. |
| `--lock-close refuse\|restore` | `refuse` | What happens when a crew closes an electric lock over a switch that is not normal (§3.2). |

**The broker is anonymous. Anyone who can reach it can operate the layout.** Keep it on `127.0.0.1`, or put it behind a proxy that controls who gets in.

**One office at a time on a code line.** A layout can have several offices at once: this page, a second page, a lever machine on the same topics. Only one of them may send controls on a code line at a time. Nothing enforces it, and nothing will (owner, 2026-12-06; [Codeline 21](https://github.com/plocher/Codeline/issues/21)): the field unit obeys the last well-formed frame, so two offices working one code line overwrite each other. Do not use two at once.

### 1.1 An appliance that two stations share

A track circuit between two stations is one appliance on the wire. The first station's host simulates it. The launcher starts each later host with `--remote` for that appliance: that host binds its vital logic to the appliance's topics and simulates nothing for it.

### 1.2 The station host by itself

`build/codeline_host --station FILE --broker HOST:PORT` runs one station. It takes `--time-locking-ms` and `--lock-close` as above, and also:

| Option | Meaning |
| :--- | :--- |
| `--initial ROLE/ID=PAYLOAD` | Apply a simulation payload before power-on: the plant as found at start (`--initial turnout/829=REVERSE`). The lock ties of §3.2 do not apply to these. |
| `--simulation-channel TOPIC` | Use this simulation channel, not the station file's. |
| `--remote ROLE/ID` | Another host simulates this appliance (§1.1). |

---

## 2. The Page

Open `http://127.0.0.1:8080/web/`. Add `?ws=ws://HOST:PORT` to name a different broker. The page has three parts, and each has its own MQTT connections:

| Part | Speaks on | Shows |
| :--- | :--- | :--- |
| **Office** | The code line channel only | The CTC machine (levers, lamps, CODE), the model board, and the code line traffic. |
| **Field view**, one tab per station | The appliance channel, the simulation channel, and the station's debug topics | The station as it stands on the ground: each appliance's state, the controls of a train and a local crew, and the debug pane. |
| **Clock** | The simulation clock topics | Pause, step and rate (§4). |

`?view=office` or `?view=field` builds only that half, so the two can run in separate windows. Nothing passes between the windows except through the broker.

Everything on the page comes from the panel files (`tools/panel_file.py`). Nothing about a station is written in `web/`.

### 2.1 What the office derives for display

The office holds no model of the plant and computes no logic. It derives three things for display, each from indications only:

- **The signal lever's STOP lamp.** The code line carries no `STOP` indication. The red middle lamp is lit steadily while neither `LEFT` nor `RIGHT` is indicated for the lever, and it flashes while `TIME` is indicated.
- **Masts on the model board.** The code line carries no per-mast function. A mast drawn on the board shows only stop or not stop, taken from the indication of the signal lever that the mast's name gives. It is an aid for the person watching; the true aspect is in the field view.
- **Out of correspondence.** A lever is marked when its position and its lamp disagree. The office shows this and never corrects it.

---

## 3. The Simulation Channel: The Physical World

A train, a local crew and a power cut reach the hosts on the simulation channel `{simulation}` (`/layout/SPCoast/simulation`). `{id}` is the appliance's id on the appliance channel (`Corporal:829T1`).

| Topic | Payload | Meaning |
| :--- | :--- | :--- |
| `{simulation}/sensor/{id}` | `SHUNT` \| `(SHUNT)` | A wheelset bridges the track circuit, or leaves it. |
| `{simulation}/turnout/{id}` | `NORMAL` \| `REVERSE` | The crew puts its lever for this switch there. For a turnout with no crew lever: the points are forced by hand. |
| `{simulation}/control/{id}` | `SW<k>` \| `(SW<k>)` | A contact closes or opens. On an electric lock, `SW1` opens the lock and `(SW1)` closes it. |
| `{simulation}/control/{id}` | `BTN<k>` \| `(BTN<k>)` | A button is pressed or released. On an electric lock, `BTN1` is the crew's request for a release. |
| `{simulation}/{role}/{id}` | `(POWER)` \| `POWER` | The appliance loses power, or gets it back. While it is without power its `/state` reads `UNAVAILABLE`, as its last will would say. |

A turnout that the layout file binds to pins runs on the real bit driver (`BitTurnoutDriver`), on in-memory stand-ins for its I/O chips, with a simulated stall-motor machine behind the pins ([Building Appliances §2](BuildingAppliances.md#2-hardware-bindings--legacy-layout-import)). A turnout with nothing bound is simulated whole.

The field unit drives every switch that has a motor ([Codeline §4](Codeline.md#kinds-of-switches-who-asks-and-who-drives)). So the simulation does not move the points of a switch that a crew works: it moves the crew's lever, and the field unit drives the turnout, and its derail with it. Three things follow:

- A switch with a motor is on one held output. Given as an `--initial`, `REVERSE` means it was left there by its last command, and its appliance remembers that. Its crew's lever, if it has one, is found at the same end.
- `NORMAL` | `REVERSE` for a turnout with no crew lever (a follower, or a switch the dispatcher controls) forces the points against the field unit's demand. For points with a motor that is a **fault injection**, not a move a crew could make: a motor holds its points. The field unit repeats its command up to three times and then gives up ([Codeline §4](Codeline.md#kinds-of-switches-who-asks-and-who-drives)). A turnout that is simulated whole obeys the first repeat and goes back. The simulated machine behind a held motor pin stays: the repeat writes the same level to a pin that never changed, as on real hardware with a broken machine, and its appliance raises `FEEDBACK_UNCHANGED` after the watchdog time.
- A derail has no topic of its own to move it. Put the lever of its switch.

A lamp has no physical input, so `{simulation}/lamp/{id}` takes `(POWER)` | `POWER` only. Retained simulation messages are dropped, as retained commands are.

### 3.1 What the host says back

| Topic (retained) | Payload | Meaning |
| :--- | :--- | :--- |
| `{simulation}/turnout/{id}/lever` | `NORMAL` \| `REVERSE` | Where the crew's lever for this switch stands. Said only for a switch that has one. It can differ from the points (§3.2). |
| `{simulation}/control/{id}/closing` | `refuse` \| `restore` | Which closing rule is in force for this lock. |

### 3.2 The electric lock and its switch

An electric lock locks **one** switch, together with that switch's derail if it has one. A siding with a locked switch at each end has two locks. The crew cannot work the switch without authority. Rules 1 and 3 are the lock's mechanics, which the simulation stands in for. Rule 2 is the field unit's own:

1. **The lock opens only under a release.** `SW1` does nothing unless the lock's release lamp is lit.
2. **The lever is a demand only while the crew holds the lock.** The crew can move the lever at any time, and `{simulation}/turnout/{id}/lever` follows it. The field unit drives the points to it only while the lock is released and open, and only while nothing else locks them (a car on the switch).
3. **The switch should be normal when the lock closes.** What `(SW1)` does over a switch that is not normal is the layout's choice, `--lock-close`:

| `--lock-close` | Closing the lock over a switch that is not normal |
| :--- | :--- |
| `refuse` | Nothing happens: the lock does not close. The crew puts the lever to normal, the field unit restores the switch and its derail, and then the lock closes. |
| `restore` | The lock closes, and the field unit drives the switch to normal. The crew's lever stays reversed, out of correspondence with the points. At the next unlock the points do not follow the lever until the crew first puts it to `NORMAL`. |

The full sequence between crew and dispatcher, as the field view and the panel show it:

1. The crew presses **Request unlock**. The dispatcher's panel shows the request (`REQUEST`).
2. The dispatcher moves the lock lever to release and presses CODE. If the release is safe, the field lights the release lamp, and the panel's lamp shows the lock not proven locked (`RELEASED`).
3. The crew opens the lock, puts the lever to reverse, does its work, puts the lever to normal, and closes the lock. The field unit moves the switch and its derail each time.
4. *Not built yet: in the code a release is for one opening of the lock, so the field view does not show this step ([plocher/Codeline#44](https://github.com/plocher/Codeline/issues/44)).* The release stands while the lock is closed. The crew can open the lock again, and the signals over the switch stay at stop. When the crew puts its lock plate back to locked, `REQUEST` drops and the dispatcher sees the lamp change. The dispatcher may then choose to take the release back, and the crew may also report by voice.
5. The dispatcher restores the lever and presses CODE. The release ends, the release lamp goes out, and `RELEASED` drops when the lock is proven locked.

Steps 4 and 5 are a rule of the Vital Field Logic, not of the simulation: see [**Code Line Interface §5.1**](codeline/README.CodeLine.md#51-the-control-transaction--stored-demand-lifecycle), rule 4.

---

## 4. The Simulation Clock

Plant time is the time the vital logic and the appliances run on. A person can pause it, step it and slow it down. It never goes back and never jumps: real time that passes during a pause is dropped, so no timer leaps on resume.

Every host listens on one command topic, so all stations pause and step together.

| Command on `{simulation}/clock` (not retained) | Meaning |
| :--- | :--- |
| `PAUSE` | Plant time stands still. A step under way ends. |
| `RUN` | Plant time runs. |
| `STEP <ms>` | Only while paused or stepping: run for `<ms>` of plant time (1 to 3600000) at the current rate, then pause. |
| `RATE <permille>` | 1 to 10000. `1000` is real time; `100` is ten times slower. |

Each host states its own clock, retained, on `{simulation}/clock/{station}`:

```text
RUNNING RATE <permille> T <plant ms>
PAUSED RATE <permille> T <plant ms>
```

A command that is not understood, a `STEP` while running, and a value out of range change nothing. A stopped host leaves `UNAVAILABLE` there.

---

## 5. The Debug Channel

Each station says what its vital logic did and why, as text for a person. `{station}` is the station's code line topic (`/layout/SPCoast/codeline/Corporal`).

| Topic | Content |
| :--- | :--- |
| `{station}/debug` | One line per event, not retained: `<plant ms> <text>`. |
| `{station}/debug/plant` | The plant now, retained: one line per route, switch, lock, signal lever, mast, track circuit, contact and maintainer call. Published again only when its text changes. A stopped host leaves `UNAVAILABLE` there. |

The events cover control packets (applied, vital controls ignored with the hazard, malformed, out of sync), dropped signal and switch demands with the reason, route state changes (time locking starts and expires here), switch travel, lock states, track circuits, maintainer calls, and appliance health.

**The debug channel is informative only.** No office and no field logic may read it, and nothing on it feeds back into the plant. Every reason it gives is the vital logic's own, recorded where the logic refused. If the channel's connection is lost, the station runs on.
