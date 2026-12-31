# Handoff, 2026-12-31: the Smart Appliance data model

For the session that takes this work over. Read `AGENTS.md` first, then this note.

Branch `claude/appliance-model-33ad9c`, pull request 35.

## 1. The four tasks

Codeline and its Studio reach their first milestone through four tasks. `docs/Roadmap.md`
section 4, "The four tasks", states them; this is their state on 2026-12-31.

| Task | State |
| :--- | :--- |
| 1. A robust layout data model, proven by representing a large railroad | Reached. `tools/coast.design.json` is the Southern Pacific's Coast line of 1992 from San Jose to Castroville, stated and checked at levels 0 to 3. |
| 2. The Smart Appliance data model, proven by representing its four instantiations | Partly done. **The scope of this handoff.** |
| 3. A data model editor: a simple proof of concept, the KiCad importer, a CATS, JMRI and C/MRI importer, the Studio application | The proof of concept is partly done and parked (`docs/Studio.md` section 8). The KiCad importer is done. The CATS importer is a spike on `main`. |
| 4. A layout simulator | Exists on `main` for the as-built chain. It reads nothing of the new data model. |

The same section states the milestones M4 and M5 and their bars.

## 2. Task 2: the Smart Appliance data model

A Smart Appliance carries one object of the data model behind a typed interface
(`docs/SmartAppliances.md`). The data model states an appliance in each of four
instantiations:

| | Instantiation | What answers behind the appliance |
| :--- | :--- | :--- |
| 2A | Simulated | A simulated machine in the program that runs the logic. |
| 2B | Stand-alone | A product with its own processor that speaks the appliance interface, such as Dave's Smart Signal Mast. |
| 2C | Proxied | Distributed inputs and outputs that a host reaches for the appliance: CMRInet, LocoNet, LCC, JMRI over MQTT. |
| 2D | Local | Sensors and actuators on the pins, I2C chips and boards of the processor that runs the logic. |

The task is done when the data model represents all four, each proven on a worked case, and
the logic above the Smart Appliance seam is the same for all of them.

## 3. The first piece of work

An analysis for the owner. It comes before any design and before any code.

1. **Where task 2 stands.** For each of 2A to 2D: what the documents state, what a design
   file can say, what the code builds, and what is missing. Read from the repository.
2. **The problem, stated.** What the data model must say of an appliance so that one design
   holds all four instantiations, and what proves each of them.
3. **The questions for the owner**, in the order in which they must be ruled.

## 4. Where to read

| Read | For |
| :--- | :--- |
| `docs/SmartAppliances.md`, `docs/appliances/README.Appliances.md`, `docs/clusters/README.Clusters.md` | The appliance model, the catalog and the clusters. |
| `docs/DataModel.md` 3.5 and 3.6, `docs/DataModelObjects.md` | Levels 3 and 4: offices, field units, processors, transports, elements and devices. A design is complete at level 3, and an appliance that states nothing below it is simulated. |
| `docs/Parts.md` | Elements, devices, chips and boards: the vocabulary of 2D. |
| `docs/FileForm.md` 3.20 to 3.25 | How a design file states level 4. |
| `docs/examples/corporal.design.json` | The one worked case of level 4: Corporal and Sargent, local over I2C, with wiring that is made up. |
| `uv run python tools/expand_layout.py tools/coast.design.json` | Every appliance of the Coast, by derivation. |
| `src/codeline/appliance/`, `drivers/`, `io/`, `sim/`, `mqtt/` | What the code has of cores, drivers, a C/MRI node image, simulated machines and the MQTT binding. |
| `docs/Roadmap.md` section 6, item 30 | Three things that only level 4 states today: the plant of a place with no interlocking, the processor in each line of the expander, and the transport of the code line. |
| Issues 20, 40, 57, 61, 62, 63, 68 and 74 of `plocher/Codeline` | The open work on appliances, parts and the expander. |

## 5. The owner's thought for this work

One appliance for the joint of an intermediate signal: two automatic block masts, a
current-sensing track circuit and an optical detector (owner, 2026-12-30). The Coast has
eleven such joints.
