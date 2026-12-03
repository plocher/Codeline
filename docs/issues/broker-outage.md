# Draft issue for the Codeline repository

Status: draft, not filed. The owner reviews this text before it is filed.

**Title:** A broker outage must have a deterministic and benign effect on the layout

**Context.** Every Smart Appliance, every field unit and the office reach each other
through one MQTT broker. A C/MRI frame drop touches one node, and the CMRInet library
either heals it quickly or declares the node offline within several seconds. A broker
drop touches everything at once. The effect of that drop on a running layout is not yet
designed as a whole. It is the sum of what each proxy, adapter and engine object does on
its own.

**What exists today.**

- An appliance that loses its broker does nothing to its outputs. Its inputs keep being
  read. When the link returns it registers its will again, subscribes again, and
  republishes its current retained `/state`. It never acts on a retained or earlier
  command. (`scenarios/broker_outage.cpp`, cases A to E.)
- Proxies and adapters reconnect by themselves: first after 1 s, then doubling to 16 s,
  with a per-client skew. (`schema/bindings/mqtt.json`, `reconnect`.)
- A proxy that loses its own link keeps its last state for `reconnect.hold_ms` (10 s). If
  the retained `/state` and a fresh `ATTRIBUTES` answer arrive in that time, the logic
  above the proxy sees nothing. (Cases F and G.)
- If the hold runs out, the proxy reports its restrictive state and `UnavailableEvent`.
  The engine then marks the appliance unhealthy and substitutes the fail-safe value. For
  a power switch, `engine::Switch::sample()` forgets its demand; on re-admission it adopts
  the proven position and sends nothing. So an outage never causes an unrequested throw.

**What is not known.**

1. How long a real broker (mosquitto) takes to restart, and how long a dropped TCP
   session takes to be noticed and re-made, on the layout's own network. The 10 s hold is
   a guess. This needs measurement.
2. What an outage longer than the hold does to the plant as a whole: cleared signals,
   routes in progress, a switch in transit, a lock that was released, time locking that
   was running. The switch case above is traced. The others are not.
3. What the dispatcher sees during and after the outage, and what the dispatcher must do
   again by hand. A layout-wide "everything went to stop and every request was forgotten"
   may be correct, but it should be a stated rule, not an accident.
4. Whether the order in which appliances come back matters. After a restart without
   persistence each `/state` returns when its appliance reconnects, and the backoff skew
   spreads these over seconds.
5. Commands sent during the hold are lost, because the client is not connected. The
   engine's own travel timeout then covers a switch. Whether every other command has such
   a cover is not checked.
6. The code line between the office and a field unit has its own link handling. How its
   outage behaviour fits with the appliance side is not written in one place.

**Wanted.**

- Measurements for item 1, and a hold time chosen from them.
- One written rule for the state of the plant after an outage longer than the hold, and
  for how it is re-admitted. Scenarios that run a whole station through such an outage,
  not one appliance at a time.
- A statement of the worst case: how stale the vital logic's view can be, for how long,
  and why that is acceptable.

**Not in scope.** A second broker, broker clustering, or a transport other than MQTT.
