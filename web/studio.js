// The Studio trial over web/viewer.html: select a thing, read its record, change a field (docs/Studio.md, section 8).
//
// Inspect, with any HTTP server: a click on a thing of the page selects it and opens its record in the panel on the right:
// its kind and ID, its fields, what it refers to and what refers to it (each a link that selects the other thing), what
// the deriver wrote of it, and the findings that name it.
// Edit, through tools/studio.py: a field in the table FIELDS below has a control with its allowed values. Save sends the
// changes to the server, which runs tools/derive_model.py and keeps the result as a working copy, and the page shows the
// design again, with what changed in the findings. A button writes the working copy over the file that was opened.
//
// Build, through tools/studio.py: a new place; in a place, a new switch of one of the four kinds, a derail, an insulated
// joint, a section or an edge; at an insulated joint, a mast; on a section, a track circuit with its block. A new thing
// lands with its ends open (docs/Studio.md, section 6). An open end is joined to another open end from a list, or by a
// click on the thing that it meets, and a joined end can be opened again. A thing can be deleted, which opens the ends
// that met it. Each of these is saved and derived at once, with the changes of fields that wait.
//
// A thing of a place can be given another ID, and every reference to it changes in the same step (File Form 3.0).
//
// The page saves no position: the view lays the plan out from the file. It moves nothing to another place.
//
// FIELDS follows the tables of docs/FileForm.md section 3, as tools/derive_model.py checks them. A field that is not
// in it is shown and cannot be changed here.
"use strict";

const Studio = (() => {
  const SIDE = {words: ["left", "right"]}, MPH = {whole: [0]}, YES_NO = {yesNo: true};
  const CEILING = {words: ["CLEAR", "MEDIUM_CLEAR", "APPROACH", "RESTRICTING", "STOP"]};
  const FAMILY = {words: ["COLOR_LIGHT", "POSITION_LIGHT"]};
  const MACHINE = {                                     // File Form 3.8, 3.9
    "follows": {ref: ["switch"]},
    "switch.authorization": {words: ["DISPATCHER", "DUAL", "LOCKED", "CREW"]},
    "switch.operation": {words: ["POWER", "SPRING", "AUTOMATIC", "VARIABLE", "MANUAL"]},
    "switch.hand": {words: ["LH", "RH", "EQ", "LHC", "RHC"]},
    "switch.retries": {whole: [0, 255]}, "switch.distance": {number: true, name: true}, "switch.size": {words: ["TINY", "SMALL", "DEFAULT", "MEDIUM", "LARGE"]},
    "switch.speed.normal": MPH, "switch.speed.reverse": MPH, "switch.freight.normal": MPH, "switch.freight.reverse": MPH,
    "switch.ceiling.normal": CEILING, "switch.ceiling.reverse": CEILING,
  };
  const FIELDS = {
    "station": {"service": {words: ["passenger", "freight", "both"]}},                                                                       // 3.3
    "place": {"control point": YES_NO, "operator": {words: ["DISPATCHER", "TOWER"]}},                      // 3.6
    "section": {"length": {whole: [0]}, "track class": {whole: [1, 9]}},                                    // 3.7
    "switch": MACHINE, "derail": MACHINE,
    "track circuit": {"detector": {words: ["current-sensing", "optical"]}},                                 // 3.13
    "signal": {"signal.time": {whole: [0]}},                                                                // 3.14
    "mast": {"kind": {words: ["CONTROLLED", "ABSOLUTE", "PERMISSIVE"]}, "direction": SIDE, "heads": {whole: [1]},
             "mast family": FAMILY, "form": {text: true}, "grade plate": YES_NO},                           // 3.15
    "sign": {"kind": {words: ["SPEED_LIMIT"]}, "direction": SIDE},                                          // 3.29
  };
  const NAMED = {"name": {text: true}, "tags": {list: true}};      // every record with an ID (3.0)
  // The ends of a thing, and what an end may meet (File Form 4.2). A crossing is not built here.
  const ENDS = {"section": ["a", "b"], "switch": ["common", "normal", "reverse"], "derail": ["common", "reverse"],
                "irj": ["left", "right"], "joint": ["left", "right"], "edge": ["track"]};
  const MEETS = {"section": ["irj", "joint", "switch", "derail", "section", "edge"], "switch": ["irj", "joint", "section"],
                 "derail": ["irj", "joint", "section"], "edge": ["section"], "irj": ["section", "switch", "derail"],
                 "joint": ["section", "switch", "derail"]};
  const SECTION_OF = {"place": "3.6", "station": "3.3", "section": "3.7", "switch": "3.8", "derail": "3.9", "crossing": "3.10",
                      "irj": "3.11", "joint": "3.11", "edge": "3.12", "track circuit": "3.13", "block": "3.13", "signal": "3.14",
                      "mast": "3.15", "maintainer call": "3.16", "house": "3.17", "office": "3.18", "field unit": "3.19",
                      "processor": "3.20", "train order": "3.26", "ladder": "3.27", "sign": "3.29"};
  // A field whose text is the ID of a thing: the kinds that it can name.
  const NAMES = {"masts": ["mast"], "track circuits": ["track circuit"], "signal": ["signal"], "follows": ["switch", "derail"],
                 "interlockings": ["place"], "house": ["house"], "blocks": ["block"], "protects": ["block"], "approach": ["block"]};

  let design = null, ctx = null, selected = null, also = [], lastResult = null, errors = "", joining = null;
  const pending = new Map();                            // the path of a field, as text -> the edit

  const node = (tag, attrs = {}, ...kids) => {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) if (k === "class") e.className = v; else if (k in e) e[k] = v; else e.setAttribute(k, v);
    e.append(...kids.filter(k => k !== null && k !== undefined));
    return e;
  };
  const parts = key => { const [place, kind, id] = key.split("|"); return {place, kind, id}; };
  // A thing is called by its name, with its ID beside it where the deriver gave it another (Data Model 3.4).
  const title = key => {
    const {place, kind, id} = parts(key), name = place ? nameOf(design, place, kind, id) : id;
    return name === id ? `${kind} ${id}` : `${kind} ${name} (${id})`;
  };
  const link = (key, text, here) => {
    const {place} = parts(key);
    return node("a", {href: "#", "data-thing": key}, (text || title(key)) + (place && place !== here ? ` at ${place}` : ""));
  };

  // A string that names a thing by the field it is in.
  const named = (field, id, here) => {
    for (const kind of NAMES[field] || []) {
      const key = PLACE_KINDS.includes(kind) ? `${here}|${kind}|${id}` : `|${kind}|${id}`;
      if (locate(design, key)) return key;
    }
    return null;
  };

  // A value of the file as people read it: a reference is a link, a list is its members, a record its fields.
  function value(v, here, field) {
    if (Array.isArray(v)) {
      if (!v.length) return node("span", {class: "none"}, "an empty list");
      const simple = v.every(x => x === null || typeof x !== "object" || keyOf(design, x, here));
      const out = node(simple ? "span" : "div");
      v.forEach((x, i) => out.append(simple ? (i ? ", " : "") : "", simple ? value(x, here, field) : node("div", {class: "sub"}, value(x, here, field))));
      return out;
    }
    if (v !== null && typeof v === "object") {
      const key = keyOf(design, v, here);
      if (key) {
        const rest = Object.entries(v).filter(([k, x]) => !["at"].includes(k) && !(typeof x === "string" && title(key).endsWith(" " + x) && k !== "end" && k !== "in" && k !== "face"));
        const more = rest.map(([k, x]) => k === "end" ? `its ${x} end` : k === "in" ? `in the ${x}` : `${k} ${x}`).join(", ");
        return node("span", {}, link(key, null, here), more ? `, ${more}` : "");
      }
      const t = node("table", {class: "sub"});
      for (const [k, x] of Object.entries(v)) t.append(node("tr", {}, node("td", {class: "f"}, k), node("td", {}, value(x, here, k))));
      return t;
    }
    if (typeof v === "string") {
      const key = named(field, v, here);
      return key ? link(key, null, here) : document.createTextNode(v);
    }
    return document.createTextNode(v === null ? "null" : v === true ? "yes" : v === false ? "no" : String(v));
  }

  // Every reference of the stated part, turned around: the key of a thing -> who refers to it, and in which field.
  function referrers() {
    const to = new Map();
    const walk = (v, here, owner, field) => {
      if (Array.isArray(v)) return v.forEach(x => walk(x, here, owner, field));
      const key = v !== null && typeof v === "object" ? keyOf(design, v, here) : typeof v === "string" ? named(field, v, here) : null;
      if (key && key !== owner.key) {
        const list = to.get(key) || [];
        if (!list.some(r => r.key === owner.key && r.label === owner.label && r.field === field)) list.push({...owner, field});
        to.set(key, list);
      }
      if (v !== null && typeof v === "object" && !key) for (const [k, x] of Object.entries(v)) walk(x, here, owner, field || k);
    };
    for (const [place, rec] of Object.entries(design.places || {}))
      for (const kind of PLACE_KINDS)
        for (const [id, r] of Object.entries(rec[kind] || {}))
          for (const [k, x] of Object.entries(r)) walk(x, place, {key: `${place}|${kind}|${id}`}, k);
    for (const [kind, part] of Object.entries(PARTS))
      for (const [id, r] of Object.entries(design[part] || {}))
        for (const [k, x] of Object.entries(r)) walk(x, undefined, {key: `|${kind}|${id}`}, k);
    for (const sub of Object.values((design.layout || {}).subdivision || {}))
      for (const [lname, line] of Object.entries(sub.line || {})) {
        for (const [id, r] of Object.entries(line.stations || {})) walk(r, undefined, {key: `|station|${id}`}, "");
        for (const [list, bands] of Object.entries(line))
          if (bands && typeof bands === "object" && !Array.isArray(bands) && !["stations"].includes(list))
            for (const [id, r] of Object.entries(bands)) walk(r, undefined, {label: `band ${id} of \`${list}\`, line ${lname}`}, "");
      }
    return to;
  }

  // A route of the derived part, as a sentence (File Form 6.4).
  function route(mastKey, r, here) {
    const out = node("div", {class: "sub"}, "from ", link(mastKey, null, here), ": ");
    (r.sections || []).forEach((s, i) => {
      const at = s.at === undefined ? parts(mastKey).place : s.at;
      if (i) out.append(", then ");
      out.append(value(s.signal, at, "signal"));
      for (const [sw, pos] of Object.entries(s.switches || {})) {
        const key = ["switch", "derail"].map(k => `${at}|${k}|${sw}`).find(k => locate(design, k));
        out.append(", ", key ? link(key, sw, at) : sw, " ", pos);
      }
      if ((s.blocks || []).length) out.append(" over ", value(s.blocks, at, "blocks"));
    });
    for (const [k, x] of Object.entries(r)) if (k !== "sections") out.append(`; ${k}: `, value(x, parts(mastKey).place, k));
    return out;
  }

  // What the deriver wrote of a thing: its own records, and the routes that pass over it.
  function derivedOf(key) {
    const {place, kind, id} = parts(key), out = [], dp = (design.derived || {}).places || {};
    const mine = dp[place] || {};
    if (kind === "mast") {
      for (const r of (mine.route || {})[id] || []) out.push(route(key, r, place));
      if ((mine.automatic || {})[id]) out.push(node("div", {}, "As an automatic signal:", value(mine.automatic[id], place)));
    }
    if (kind === "track circuit" && (mine["track circuit"] || {})[id])
      out.push(node("div", {}, "It covers: ", value(mine["track circuit"][id].covers, place)));
    if (["switch", "derail", "signal", "block"].includes(kind))
      for (const [p, rec] of Object.entries(dp))
        for (const [mast, routes] of Object.entries(rec.route || {}))
          for (const r of routes)
            if ((r.sections || []).some(s => (s.at === undefined ? p : s.at) === place
                  && (kind === "signal" ? s.signal === id : kind === "block" ? (s.blocks || []).includes(id) : id in (s.switches || {}))))
              out.push(route(`${p}|mast|${mast}`, r, place));
    return out;
  }

  function control(path, spec, now) {
    const at = JSON.stringify(path), edit = pending.get(at);
    const shown = edit ? (edit.remove ? undefined : edit.value) : now;
    const set = v => {
      if (JSON.stringify(v) === JSON.stringify(now)) pending.delete(at);
      else pending.set(at, v === undefined ? {path, remove: true} : {path, value: v});
      errors = "";
      render();
    };
    if (!ctx.studio) return shown === undefined ? node("span", {class: "none"}, "not stated") : value(shown);
    if (spec.list) {
      const input = node("input", {type: "text", placeholder: "not stated"});
      input.value = (shown || []).join(", ");
      input.onchange = () => { const l = input.value.split(",").map(t => t.trim()).filter(Boolean); set(l.length ? l : undefined); };
      return input;
    }
    if (spec.words || spec.yesNo || spec.ref) {
      const here = path[1], ids = spec.ref ? spec.ref.flatMap(k => Object.keys(((design.places || {})[here] || {})[k] || {})).filter(i => i !== path[3]) : [];
      const words = spec.ref ? (ids.includes(shown) || shown === undefined ? ids : [...ids, shown]) : spec.yesNo ? [true, false] : spec.words.includes(shown) || shown === undefined ? spec.words : [...spec.words, shown];
      const sel = node("select", {}, node("option", {value: ""}, "(not stated)"),
                       ...words.map((w, i) => node("option", {value: String(i)}, spec.yesNo ? (w ? "yes" : "no") : String(w))));
      sel.value = shown === undefined ? "" : String(words.indexOf(shown));
      sel.onchange = () => set(sel.value === "" ? undefined : words[Number(sel.value)]);
      return sel;
    }
    const numeric = spec.whole || spec.number;
    const input = node("input", numeric ? {type: "number", step: spec.whole ? "1" : spec.name ? String(nudge()) : "any"} : {type: "text"});
    if (spec.whole) { input.min = spec.whole[0]; if (spec.whole[1] !== undefined) input.max = spec.whole[1]; }
    if (spec.name && tempo()) input.min = evens() ? "0" : "0.1";         // the arrows step through the numbers of its kind
    input.value = shown === undefined ? "" : shown;
    input.placeholder = "not stated";
    input.onchange = () => {
      const t = input.value.trim();
      set(t === "" ? undefined : numeric ? Number(t) : t);
    };
    return input;
  }

  // ---- building: what a change of structure writes -----------------------------------------------------------

  const recordOf = key => (locate(design, key) || {}).record;
  const lineId = () => {                                // the first line of the first subdivision, as the view uses it
    const [s, sub] = Object.entries((design.layout || {}).subdivision || {})[0] || [];
    const [l, line] = Object.entries((sub || {}).line || {})[0] || [];
    return line ? {id: l, line, path: ["layout", "subdivision", s, "line", l]} : null;
  };
  const lineOfPlace = place => (((design.places || {})[place] || {}).location || {}).line || (lineId() || {}).id;
  const freeId = (place, kind, prefix) => {
    const have = ((design.places || {})[place] || {})[kind] || {};
    for (let n = 1; ; n++) if (!(`${prefix}${n}` in have)) return `${prefix}${n}`;
  };
  // The location of a place on the line: its record in `locations`, and the index of that record.
  const locationOf = place => {
    const L = lineId(), rec = (design.places || {})[place] || {};
    const at = (rec.location || {}).location || (rec.location || {}).station || place;
    const i = (L ? L.line.locations || [] : []).findIndex(l => l.id === at);
    return i < 0 ? null : {L, i, record: L.line.locations[i]};
  };
  const tenths = d => Math.round(d * 10);
  const tempo = () => ((design.layout || {}).preferences || {})["switch names"] !== undefined;
  const evens = () => ((design.layout || {}).preferences || {})["switch names"] === "milepost, even";
  // The least change of a distance that a switch is named by: two tenths where the layout names its switches odd or
  // even, so that a number keeps its kind, else one tenth (docs/Studio.md, section 7).
  const nudge = () => tempo() ? 0.2 : 0.1;
  // A dispatcher's switch has a number from the distance of its place, in tenths, odd or even as the layout names its
  // switches: the first that no switch of the place has (docs/Studio.md, section 7).
  const switchId = place => {
    const rec = (design.places || {})[place] || {}, at = locationOf(place);
    if (!at || at.record.distance === undefined) return "";
    const used = new Set(Object.entries({...rec.switch, ...rec.derail}).flatMap(([id, r]) => [id, r["switch.distance"] === undefined ? id : String(tenths(r["switch.distance"]))]));
    let n = Math.floor(at.record.distance * 10 + 1e-6);
    if (n % 2 !== (evens() ? 0 : 1)) n++;
    while (used.has(String(n))) n += 2;
    return String(n);
  };
  // A crew's switch has the least odd number that the place has not used (File Form 3.1).
  const crewId = place => {
    const rec = (design.places || {})[place] || {};
    for (let n = 1; ; n += 2) if (!(String(n) in (rec.switch || {})) && !(String(n) in (rec.derail || {}))) return String(n);
  };
  function askId(what, place, kind, proposal) {
    const id = (prompt(`The ID of the new ${what} at ${place}:`, proposal) || "").trim();
    if (!id) return null;
    if (id.includes("|")) { alert("An ID with | in it cannot be selected on this page."); return null; }
    if (locate(design, `${place}|${kind}|${id}`)) { alert(`${place} already has ${kind} ${id}.`); return null; }
    return id;
  }
  // A reference to an end, as the record of a thing at `here` writes it (File Form 4.1).
  const endRef = (key, end, here) => {
    const {place, kind, id} = parts(key);
    return {...(place !== here ? {at: place} : {}), [kind]: id, ...(end !== "track" ? {end} : {})};
  };
  const openEnds = key => (ENDS[parts(key).kind] || []).filter(e => recordOf(key)[e] === undefined);
  // Every open end that an end may meet, those of its own place first.
  function meetable(key) {
    const {place, kind} = parts(key), out = [];
    for (const [p, rec] of Object.entries(design.places || {}))
      for (const k of MEETS[kind] || [])
        for (const id of Object.keys(rec[k] || {})) {
          const other = `${p}|${k}|${id}`;
          if (other !== key) for (const e of openEnds(other)) out.push({key: other, end: e});
        }
    return out.sort((a, b) => (parts(b.key).place === place) - (parts(a.key).place === place));
  }
  const joinEdits = (a, ea, b, eb) => [
    {path: [...locate(design, a).path, ea], value: endRef(b, eb, parts(a).place)},
    {path: [...locate(design, b).path, eb], value: endRef(a, ea, parts(b).place)}];
  function unjoinEdits(key, end) {
    const {place} = parts(key), ref = recordOf(key)[end], edits = [{path: [...locate(design, key).path, end], remove: true}];
    const other = keyOf(design, ref, place), far = other && (ref.end || (parts(other).kind === "edge" ? "track" : undefined));
    if (other && far && keyOf(design, recordOf(other)[far], parts(other).place) === key && ((recordOf(other)[far] || {}).end || "track") === end)
      edits.push({path: [...locate(design, other).path, far], remove: true});
    return edits;
  }
  // Taking a record away: where it is the last of its kind at its place, the kind goes with it.
  const removal = key => {
    const {place, kind} = parts(key), path = locate(design, key).path;
    return {path: place && Object.keys(design.places[place][kind]).length === 1 ? path.slice(0, 3) : path, remove: true};
  };
  // Deleting a thing: its record, and every mention of it in the things of the places. An end that met it is open.
  function deleteEdits(key) {
    const by = referrers().get(key) || [], held = by.filter(r => !r.key || !parts(r.key).place);
    if (held.length) {
      alert(`${title(key)} is not deleted: ${held.map(r => r.key ? title(r.key) : r.label).join(", ")} refer${held.length === 1 ? "s" : ""} to it.`);
      return null;
    }
    const edits = [removal(key)];
    for (const from of new Set(by.map(r => r.key))) {
      const at = locate(design, from), here = parts(from).place;
      const names = (x, f) => (x !== null && typeof x === "object" ? keyOf(design, x, here) : typeof x === "string" ? named(f, x, here) : null) === key;
      for (const [f, v] of Object.entries(at.record)) {
        if (Array.isArray(v)) {
          const kept = v.filter(x => !names(x, f));
          if (kept.length < v.length) edits.push(kept.length ? {path: [...at.path, f], value: kept} : {path: [...at.path, f], remove: true});
        } else if (names(v, f)) edits.push({path: [...at.path, f], remove: true});
      }
    }
    return edits;
  }

  // Another ID for a thing of a place: its record under the new ID, and every reference of the stated part rewritten.
  function renameEdits(key, to) {
    const {place, kind, id} = parts(key), edits = [];
    const rewrite = (v, here, field) => {
      if (Array.isArray(v)) return v.map(x => rewrite(x, here, field));
      if (v !== null && typeof v === "object") {
        if (keyOf(design, v, here)) {
          if (keyOf(design, v, here) !== key) return v;
          const word = Object.keys(v).find(w => v[w] === id && (CONTROL_OF[w] || [w]).includes(kind));
          return {...v, [word]: to};
        }
        return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, rewrite(x, here, field || k)]));
      }
      return typeof v === "string" && named(field, v, here) === key ? to : v;
    };
    const visit = (path, record, here) => {
      const now = Object.fromEntries(Object.entries(record).map(([k, x]) => [k, rewrite(x, here, k)]));
      if (path.join("|") === locate(design, key).path.join("|")) edits.push({path: [...path.slice(0, -1), to], value: now}, {path, remove: true});
      else if (JSON.stringify(now) !== JSON.stringify(record)) edits.push({path, value: now});
    };
    for (const [p, rec] of Object.entries(design.places || {}))
      for (const k of PLACE_KINDS) for (const [i, r] of Object.entries(rec[k] || {})) visit(["places", p, k, i], r, p);
    for (const part of Object.values(PARTS)) for (const [i, r] of Object.entries(design[part] || {})) visit([part, i], r, undefined);
    for (const [s, sub] of Object.entries((design.layout || {}).subdivision || {}))
      for (const [l, line] of Object.entries(sub.line || {}))
        for (const [list, bands] of Object.entries(line))
          if (bands && typeof bands === "object" && !Array.isArray(bands))
            for (const [i, r] of Object.entries(bands)) if (r && typeof r === "object") visit(["layout", "subdivision", s, "line", l, list, i], r, undefined);
    return edits;
  }
  function rename(key) {
    const {place, kind, id} = parts(key);
    const to = (prompt(`Another ID for ${kind} ${id} at ${place}:`, id) || "").trim();
    if (!to || to === id) return;
    if (to.includes("|") || locate(design, `${place}|${kind}|${to}`)) return alert(`${place} already has ${kind} ${to}, or the ID has | in it.`);
    send(renameEdits(key, to), `${place}|${kind}|${to}`);
  }

  // A place that moves on the line carries its switches: each distance changes by what the milepost changed by.
  // The location that a station or a place is at, for the milepost in its panel.
  const locationById = id => {
    const L = lineId(), i = (L ? L.line.locations || [] : []).findIndex(l => l.id === id);
    return i < 0 ? null : {L, i, record: L.line.locations[i]};
  };
  function movePlace(place) {
    const at = locationOf(place);
    if (!at || at.record.distance === undefined) return alert(`${place} has no distance on the line.`);
    const all = at.L.line.locations, was = at.record.distance;
    const d = (prompt(`Move ${place} and its switches to this distance on the ${at.L.id} line (now ${was}):`, was) || "").trim();
    if (d === "" || !Number.isFinite(Number(d)) || Number(d) === was) return;
    const same = all.find(l => l !== at.record && l.distance === Number(d));
    if (same) return alert(`${same.id} is at ${d}. Two locations with one distance are one point.`);
    // The list of the locations is in the order of the line: a place that passes another takes its new position in it.
    const rest = all.filter(l => l !== at.record), before = rest.findIndex(l => l.distance > Number(d));
    rest.splice(before < 0 ? rest.length : before, 0, {...at.record, distance: Number(d)});
    const edits = [{path: [...at.L.path, "locations"], value: rest}];
    // Its switches move by the change of the number that the milepost gives, so that two moves of the place move them
    // as one move over the whole way does.
    const number = x => { const n = Math.floor(x * 10 + 1e-6); return tempo() ? n - (((n - (evens() ? 0 : 1)) % 2) + 2) % 2 : n; };
    const by = (number(Number(d)) - number(was)) / 10;
    for (const [p, rec] of Object.entries(design.places || {})) {
      if ((locationOf(p) || {}).i !== at.i) continue;
      for (const kind of ["switch", "derail"])
        for (const [id, r] of Object.entries(rec[kind] || {}))
          if (by && r["switch.distance"] !== undefined)
            edits.push({path: ["places", p, kind, id, "switch.distance"], value: Math.round((r["switch.distance"] + by) * 10) / 10});
    }
    send(edits, selected);
  }
  function newPlace() {
    const L = lineId();
    if (!L) return alert("The design has no line to put a place on.");
    const name = (prompt(`The name of the new place, on the ${L.id} line:`) || "").trim();
    if (!name) return;
    if (name.includes("|") || (design.places || {})[name]) return alert(`The design already has a place ${name}, or the name has | in it.`);
    const edits = [];
    let record = {};
    if (!(name in (L.line.stations || {}))) {             // a place that is at no station has a location of its own
      const locations = [...(L.line.locations || [])];
      if (!locations.some(l => l.id === name)) {
        const d = (prompt(`Its distance on the ${L.id} line (the stations: ${locations.filter(l => l.distance !== undefined).map(l => `${l.id} ${l.distance}`).join(", ")}):`) || "").trim();
        if (d === "" || !Number.isFinite(Number(d))) return alert("A new place needs a distance, a number.");
        const before = locations.findIndex(l => l.distance > Number(d));
        locations.splice(before < 0 ? locations.length : before, 0, {id: name, distance: Number(d)});
        edits.push({path: [...L.path, "locations"], value: locations});
      }
      record = {location: {line: L.id, location: name}};
    }
    send([...edits, {path: ["places", name], value: record}], `|place|${name}`);
  }

  // What the palette places in a place: the label, the kind, a proposal for the ID, and the record.
  const PALETTE = [
    // A switch that the dispatcher sees is named by its distance: a number that is typed for it is that distance in tenths.
    ...["DISPATCHER", "DUAL", "LOCKED"].map(a => ({label: `${a} switch`, kind: "switch", id: p => freeId(p, "switch", "SW"), number: switchId,
      record: (line, id, n) => ({"switch.authorization": a, "switch.operation": "POWER", ...(/^\d+$/.test(n) ? {"switch.distance": Number(n) / 10} : {}), tags: [line]})})),
    {label: "CREW switch", kind: "switch", id: crewId, record: line => ({"switch.authorization": "CREW", "switch.operation": "MANUAL", tags: [line]})},
    {label: "Derail", kind: "derail", id: p => freeId(p, "derail", "D"), record: line => ({"switch.operation": "POWER", tags: [line]})},
    {label: "Insulated joint", kind: "irj", id: p => freeId(p, "irj", "J"), record: () => ({})},
    {label: "Section", kind: "section", id: p => freeId(p, "section", "S"), record: line => ({tags: [line]})},
    {label: "Bumper", kind: "edge", id: p => freeId(p, "edge", "B"), record: line => ({"leads to": null, tags: [line]})},
    {label: "End of the layout", kind: "edge", id: p => freeId(p, "edge", "E"), record: line => ({tags: [line]}), name: "What lies beyond it, as the plan writes it (it may stay empty):"},
  ];
  function addThing(item, where) {
    // A switch that is named by its distance is asked for its number, and has an ID that says nothing.
    const number = item.number ? prompt(`The number of the new ${item.label.toLowerCase()} at ${where} (it may stay empty):`, item.number(where)) : undefined;
    if (number === null) return;
    const id = item.number ? item.id(where) : askId(item.label.toLowerCase(), where, item.kind, item.id(where));
    if (id === null) return;
    const record = item.record(lineOfPlace(where), id, (number || "").trim()), name = item.name ? (prompt(item.name) || "").trim() : "";
    send([{path: ["places", where, item.kind, id], value: name ? {name, ...record} : record}], `${where}|${item.kind}|${id}`);
  }
  function addMast(joint, kind, direction) {
    const {place: where, id: jid} = parts(joint);
    const id = askId(`${kind.toLowerCase()} mast`, where, "mast", "");
    if (id === null) return;
    const record = {kind, direction, heads: 1}, edits = [];
    if (kind === "CONTROLLED") {
      const signal = (prompt("The ID of its signal:", (id.match(/^\d+/) || [""])[0]) || "").trim();
      if (!signal) return;
      record.signal = signal;
      if (!locate(design, `${where}|signal|${signal}`)) edits.push({path: ["places", where, "signal", signal], value: {}});
    }
    edits.push({path: ["places", where, "mast", id], value: record},
               {path: ["places", where, "irj", jid, "masts"], value: [...(recordOf(joint).masts || []), id]});
    send(edits, `${where}|mast|${id}`);
  }
  function detect(section) {
    const {place: where, id: sid} = parts(section);
    const id = askId("track circuit", where, "track circuit", "");
    if (id === null) return;
    if (locate(design, `${where}|block|${id}`)) return alert(`${where} already has block ${id}.`);
    send([{path: ["places", where, "track circuit", id], value: {on: {section: sid}, detector: "current-sensing"}},
          {path: ["places", where, "block", id], value: {"track circuits": [id]}}], `${where}|track circuit|${id}`);
  }
  const button = (label, act, attrs = {}) => { const b = node("button", attrs, label); b.onclick = act; return b; };

  // The row of an end: what it meets, with a way to open it; or the open ends that it can meet.
  function endCell(key, end) {
    const {place} = parts(key), now = recordOf(key)[end];
    if (now !== undefined) return node("span", {}, value(now, place, end), " ", ctx.studio ? button("open it", () => send(unjoinEdits(key, end), key), {class: "small"}) : "");
    if (!ctx.studio) return node("span", {class: "none"}, "open");
    const can = meetable(key), sel = node("select", {}, node("option", {value: ""}, "open: join it to…"));
    can.forEach((c, i) => sel.append(node("option", {value: String(i)}, `${title(c.key)}${parts(c.key).place !== place ? " at " + parts(c.key).place : ""}${c.end === "track" ? "" : `, its ${c.end} end`}`)));
    if (MEETS[parts(key).kind].includes("section")) sel.append(node("option", {value: "new"}, "a new section"));
    sel.onchange = () => {
      if (sel.value === "new") {
        const id = freeId(place, "section", "S");
        return send([{path: ["places", place, "section", id], value: {a: endRef(key, end, place), tags: [lineOfPlace(place)]}},
                     {path: [...locate(design, key).path, end], value: endRef(`${place}|section|${id}`, "a", place)}], key);
      }
      const c = can[Number(sel.value)];
      if (c) send(joinEdits(key, end, c.key, c.end), key);
    };
    return node("span", {}, sel, " ", button("or click it", () => { joining = {key, end}; render(); }, {class: "small"}));
  }

  function render() {
    const panel = document.getElementById("panel");
    for (const e of document.querySelectorAll(".sel")) e.classList.remove("sel");
    document.body.classList.toggle("inspecting", selected !== null);
    panel.style.display = selected === null ? "none" : "block";
    banner();
    if (selected === null) return;
    for (const e of document.querySelectorAll("[data-thing]"))
      if (!panel.contains(e) && (e.dataset.thing === selected || (e.dataset.sections || "").split("\n").includes(selected))) e.classList.add("sel");
    const {place, kind, id} = parts(selected), at = locate(design, selected);
    const close = node("button", {class: "close", title: "Close"}, "\u00d7");
    close.onclick = () => { selected = null; render(); };
    panel.replaceChildren(close, node("h2", {}, title(selected)));
    const where = node("div", {class: "where"});
    if (place) where.append("at ", link(`|place|${place}`, place), " \u00b7 ");
    where.append(`File Form ${SECTION_OF[kind] || "3"}`);
    panel.append(where);
    if (!at) { panel.append(node("p", {class: "none"}, "The design no longer has it.")); return; }
    const rec = at.record, table = {...NAMED, ...(FIELDS[kind] || {})};      // a station has its name from its location

    // Its fields as the file states them, each with a control where it can be changed here. Then the fields of its table
    // that it does not state, which can be stated here.
    const fields = node("table"), unstated = node("table");
    const row = (t, name, cell, changed) => t.append(node("tr", changed ? {class: "changed"} : {}, node("td", {class: "f"}, name), node("td", {}, cell)));
    const editable = kind === "station" ? FIELDS.station : table, isChanged = name => pending.has(JSON.stringify([...at.path, name]));
    const holds = kind === "place" ? [...PLACE_KINDS, "field", "office"] : [];
    const ends = place ? ENDS[kind] || [] : [];
    for (const end of ends) row(fields, end, endCell(selected, end));
    for (const [name, v] of Object.entries(rec)) {
      if (holds.includes(name) || ends.includes(name)) continue;
      row(fields, name, name in editable ? control([...at.path, name], editable[name], v) : value(v, place || (kind === "place" ? id : undefined), name), isChanged(name));
    }
    const more = Object.keys(editable).filter(name => !(name in rec));
    for (const name of more) row(isChanged(name) ? fields : unstated, name, control([...at.path, name], editable[name], undefined), isChanged(name));
    panel.append(node("h3", {}, "Its fields"), fields);
    if (unstated.rows.length && ctx.studio)
      panel.append(node("details", {}, node("summary", {class: "none"}, `${unstated.rows.length} more that it can state`), unstated));

    if (kind === "place") {
      panel.append(node("h3", {}, "What it holds"));
      const t = node("table");
      for (const k of PLACE_KINDS) {
        const ids = Object.keys(rec[k] || {});
        if (!ids.length) continue;
        const cell = node("td");
        ids.forEach((x, i) => cell.append(i ? ", " : "", link(`${id}|${k}|${x}`, x, id)));
        t.append(node("tr", {}, node("td", {class: "f"}, k), cell));
      }
      panel.append(t);
      if (ctx.studio) {
        const bar = node("div", {class: "palette"});
        for (const item of PALETTE) bar.append(button(item.label, () => addThing(item, id)));
        bar.append(button("Move it, with its switches\u2026", () => movePlace(id)));
        panel.append(node("h3", {}, "Add to it"), bar);
      }
    }
    if (kind === "irj" && ctx.studio) {
      const dir = (design.layout || {}).directions || {}, way = side => dir[side] ? `${dir[side].toLowerCase()}ward` : `to the ${side}`;
      const bar = node("div", {class: "palette"});
      for (const k of ["CONTROLLED", "PERMISSIVE"]) for (const side of ["left", "right"])
        bar.append(button(`${k === "CONTROLLED" ? "Controlled" : "Permissive"}, ${way(side)}`, () => addMast(selected, k, side)));
      panel.append(node("h3", {}, "Add a mast here, for trains"), bar);
    }
    if (kind === "section" && ctx.studio && !Object.values(design.places[place]["track circuit"] || {}).some(t => (t.on || {}).section === id))
      panel.append(node("h3", {}, "Detection"), node("div", {class: "palette"}, button("Add a track circuit on it, with its block", () => detect(selected))));
    const main = kind === "section" ? mainOf(design, selected) : null;
    // The milepost of a row of the timetable: one number, and nothing follows it (docs/Studio.md, section 7).
    const spot = kind === "station" ? locationById(id) : kind === "place" ? locationOf(id) : null;
    if (spot && ctx.studio) {
      const t = node("table"), at = [...spot.L.path, "locations", spot.i, "distance"];
      row(t, spot.record.id, control(at, {number: true}, spot.record.distance), pending.has(JSON.stringify(at)));
      panel.append(node("h3", {}, "Milepost"), t);
    }
    if (main) {                                         // File Form 3.4: the band states it, for the main track of this section
      const t = node("table"), at = [...main.path, "current of traffic"];
      row(t, `main track ${main.track.id}`, control(at, SIDE, main.track["current of traffic"]), pending.has(JSON.stringify(at)));
      panel.append(node("h3", {}, "Current of traffic"), t);
    }
    if (also.length > 1 && also.includes(selected)) {
      const line = node("div", {}, "Drawn as one track with: ");
      also.filter(k => k !== selected).forEach((k, i) => line.append(i ? ", " : "", link(k, null, place)));
      panel.append(node("h3", {}, "On the plan"), line);
    }

    const by = referrers().get(selected) || [];
    if (by.length) {
      panel.append(node("h3", {}, "What refers to it"));
      for (const r of by)
        panel.append(node("div", {}, r.key ? link(r.key, null, place) : r.label, r.field ? node("span", {class: "none"}, ` (${r.field})`) : ""));
    }

    const derived = derivedOf(selected);
    if (derived.length) panel.append(node("h3", {}, kind === "mast" ? "Derived: its routes" : kind === "track circuit" ? "Derived" : "Derived: the routes over it"), ...derived);

    const mine = ctx.found.filter(f => f.key === selected || (kind === "place" && f.place === id));
    panel.append(node("h3", {}, `Findings (${mine.length})`));
    if (!mine.length) panel.append(node("div", {class: "none"}, "None."));
    for (const f of mine) panel.append(node("div", {class: "finding"}, f.key === selected ? f.says : f.text));

    if (ctx.studio) {
      const n = pending.size, box = node("div", {class: "save"});
      const save = node("button", {disabled: !n}, n ? `Save and derive (${n} change${n === 1 ? "" : "s"})` : "Save and derive");
      save.onclick = () => send();
      const undo = node("button", {disabled: !n}, "Undo the changes");
      undo.onclick = () => { pending.clear(); errors = ""; render(); };
      box.append(save, undo);
      if (n) {
        const list = node("div", {class: "none"});
        for (const e of pending.values()) list.append(node("div", {}, `${e.path.slice(-3).join(" ")}: ${e.remove ? "not stated" : e.value}`));
        box.append(list);
      }
      if (errors) box.append(node("div", {class: "errors"}, errors));
      panel.append(box);
      const empty = kind === "place" && ![...PLACE_KINDS, "field", "office"].some(k => k in rec);
      if (place || empty)
        panel.append(node("div", {class: "palette"}, place ? button("Give it another ID…", () => rename(selected), {class: "rename"}) : "", button(`Delete this ${kind}`, () => {
          const edits = deleteEdits(selected);
          if (edits && confirm(`Delete ${title(selected)}${place ? " at " + place : ""}?`)) send(edits, place ? `|place|${place}` : null);
        }, {class: "danger"})));
    } else panel.append(node("p", {class: "none"}, "To change a field, open the page through tools/studio.py."));
  }

  function banner() {
    const b = document.getElementById("studio");
    if (!ctx.studio) { b.style.display = "none"; return; }
    b.style.display = "block";
    b.className = ctx.working ? "working" : "";
    b.replaceChildren(ctx.working ? `You see the working copy, build/studio/${ctx.file}, with your saved changes. ${ctx.file} itself is as it was.`
                                  : `You see ${ctx.file} as it is. A save keeps the result as a working copy and leaves this file alone.`);
    if (ctx.working) {
      const drop = node("button", {}, "Discard the working copy");
      drop.onclick = async () => {
        if (!confirm(`Discard every saved change to the working copy of ${ctx.file}?`)) return;
        await post("/studio/discard", {file: ctx.file});
        pending.clear(); errors = ""; lastResult = "The working copy is discarded.";
        await ctx.reload();
      };
      const keep = node("button", {}, `Write it to ${ctx.file.split("/").pop()}`);
      keep.onclick = async () => {
        if (!confirm(`Write the working copy over ${ctx.file}? The file then holds every saved change.`)) return;
        const answer = await post("/studio/keep", {file: ctx.file, of: (design.derived || {}).of});
        lastResult = answer.ok ? `${ctx.file} is written, and the working copy is gone.` : `Nothing was written: ${answer.errors}.`;
        await ctx.reload();
      };
      b.append(keep, drop);
    }
    const choose = node("select", {}, node("option", {value: ""}, "Go to a place…"), ...Object.keys(design.places || {}).map(pl => node("option", {value: pl}, pl)));
    choose.onchange = () => { if (choose.value) select(`|place|${choose.value}`); };
    b.append(node("div", {class: "tools"}, choose, button("New place…", newPlace)));
    if (joining)
      b.append(node("div", {class: "joining"}, `Click the thing that the ${joining.end === "track" ? "" : joining.end + " end of "}${title(joining.key)} meets.`,
                    button("Cancel", () => { joining = null; render(); })));
    if (lastResult) b.append(node("span", {class: "result"}, lastResult));
  }

  async function post(url, body) {
    const r = await fetch(url, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)});
    return {status: r.status, ...(await r.json())};
  }

  // Saves the changes of fields that wait, with the edits of a change of structure after them, and derives.
  async function send(extra = [], then) {
    const before = ctx.found.map(f => f.text);
    joining = null;
    let answer;
    try {
      answer = await post("/studio/edit", {file: ctx.file, of: (design.derived || {}).of, edits: [...pending.values(), ...extra]});
    } catch (e) {
      errors = `The server did not answer: ${e}`;
      return render();
    }
    if (answer.status === 409) {
      pending.clear(); errors = ""; lastResult = `Nothing was saved: ${answer.errors}.`;
      return ctx.reload();
    }
    if (!answer.ok) {
      errors = `Nothing was saved. The deriver refuses the file:\n${answer.errors}`;
      if (selected === null) lastResult = errors;
      return render();
    }
    pending.clear(); errors = "";
    await ctx.reload();
    if (then !== undefined) { selected = then && locate(design, then) ? then : null; also = []; }
    const after = ctx.found.map(f => f.text);
    const gone = before.filter(t => !after.includes(t)), come = after.filter(t => !before.includes(t));
    lastResult = `Saved and derived. Findings: ${before.length} before, ${after.length} now.`
      + (come.length ? "\nNew:\n" + come.map(t => "  " + t).join("\n") : "") + (gone.length ? "\nGone:\n" + gone.map(t => "  " + t).join("\n") : "")
      + (!come.length && !gone.length ? " No finding changed." : "");
    render();
  }

  function select(key, sections) {
    selected = key;
    also = sections || [];
    render();
    const drawn = [...document.querySelectorAll("[data-thing]")].find(e => e.classList.contains("sel") && e.getClientRects().length);
    if (drawn) drawn.scrollIntoView({block: "nearest", inline: "nearest"});
  }

  document.addEventListener("click", e => {
    const t = e.target.closest && e.target.closest("[data-thing]");
    if (!t || !design) return;
    e.preventDefault();
    if (joining && !document.getElementById("panel").contains(t)) {
      const from = joining, can = meetable(from.key).filter(c => c.key === t.dataset.thing);
      joining = null;
      if (can.length === 1) return send(joinEdits(from.key, from.end, can[0].key, can[0].end), from.key);
      lastResult = can.length ? `${title(t.dataset.thing)} has ${can.length} open ends that it can meet: choose one from the list.`
                              : `${title(t.dataset.thing)} has no open end that ${title(from.key)} can meet.`;
      return render();
    }
    select(t.dataset.thing, t.dataset.sections ? t.dataset.sections.split("\n") : []);
  });

  return {
    // The page calls this each time it has drawn a design: the first time, and again after a save.
    attach(d, c) {
      design = d; ctx = c;
      if (selected !== null && !locate(design, selected)) selected = null;
      render();
    },
  };
})();
