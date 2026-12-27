// The Studio trial over web/viewer.html: select a thing, read its record, change a field (docs/Studio.md, section 8).
//
// Inspect, with any HTTP server: a click on a thing of the page selects it and opens its record in the panel on the right:
// its kind and ID, its fields, what it refers to and what refers to it (each a link that selects the other thing), what
// the deriver wrote of it, and the findings that name it.
// Edit, through tools/studio.py: a field in the table FIELDS below has a control with its allowed values. Save sends the
// changes to the server, which runs tools/derive_model.py and keeps the result as a working copy, and the page shows the
// design again, with what changed in the findings. A button writes the working copy over the file that was opened.
//
// The page changes fields only. It places and deletes nothing, changes no ID and no connection, and saves no position:
// the view lays the plan out from the file.
//
// FIELDS follows the tables of docs/FileForm.md section 3, as tools/derive_model.py checks them. A field that is not
// in it is shown and cannot be changed here.
"use strict";

const Studio = (() => {
  const SIDE = {words: ["left", "right"]}, MPH = {whole: [0]}, YES_NO = {yesNo: true};
  const CEILING = {words: ["CLEAR", "MEDIUM_CLEAR", "APPROACH", "RESTRICTING", "STOP"]};
  const FAMILY = {words: ["COLOR_LIGHT", "POSITION_LIGHT"]};
  const MACHINE = {                                     // File Form 3.8, 3.9
    "switch.authorization": {words: ["DISPATCHER", "DUAL", "LOCKED", "CREW"]},
    "switch.operation": {words: ["POWER", "SPRING", "AUTOMATIC", "VARIABLE", "MANUAL"]},
    "switch.hand": {words: ["LH", "RH", "EQ", "LHC", "RHC"]},
    "switch.retries": {whole: [0, 255]}, "switch.frog": {number: true},
    "switch.speed.normal": MPH, "switch.speed.reverse": MPH, "switch.freight.normal": MPH, "switch.freight.reverse": MPH,
    "switch.ceiling.normal": CEILING, "switch.ceiling.reverse": CEILING,
  };
  const FIELDS = {
    "station": {"passenger": YES_NO},                                                                       // 3.3
    "place": {"control point": YES_NO, "operator": {words: ["DISPATCHER", "TOWER"]}},                      // 3.6
    "section": {"length": {whole: [0]}, "track class": {whole: [1, 9]}},                                    // 3.7
    "switch": MACHINE, "derail": MACHINE,
    "track circuit": {"detector": {words: ["current-sensing", "optical"]}},                                 // 3.13
    "signal": {"signal.time": {whole: [0]}},                                                                // 3.14
    "mast": {"kind": {words: ["CONTROLLED", "ABSOLUTE", "PERMISSIVE"]}, "direction": SIDE, "heads": {whole: [1]},
             "mast family": FAMILY, "form": {text: true}, "grade plate": YES_NO},                           // 3.15
    "sign": {"kind": {words: ["SPEED_LIMIT"]}, "direction": SIDE},                                          // 3.29
  };
  const NAMED = {"name": {text: true}};                 // every record with an ID (3.0)
  const SECTION_OF = {"place": "3.6", "station": "3.3", "section": "3.7", "switch": "3.8", "derail": "3.9", "crossing": "3.10",
                      "irj": "3.11", "joint": "3.11", "edge": "3.12", "track circuit": "3.13", "block": "3.13", "signal": "3.14",
                      "mast": "3.15", "maintainer call": "3.16", "house": "3.17", "office": "3.18", "field unit": "3.19",
                      "processor": "3.20", "train order": "3.26", "ladder": "3.27", "sign": "3.29"};
  // A field whose text is the ID of a thing: the kinds that it can name.
  const NAMES = {"masts": ["mast"], "track circuits": ["track circuit"], "signal": ["signal"], "follows": ["switch", "derail"],
                 "interlockings": ["place"], "house": ["house"], "blocks": ["block"], "protects": ["block"], "approach": ["block"]};

  let design = null, ctx = null, selected = null, also = [], lastResult = null, errors = "";
  const pending = new Map();                            // the path of a field, as text -> the edit

  const node = (tag, attrs = {}, ...kids) => {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) if (k === "class") e.className = v; else if (k in e) e[k] = v; else e.setAttribute(k, v);
    e.append(...kids.filter(k => k !== null && k !== undefined));
    return e;
  };
  const parts = key => { const [place, kind, id] = key.split("|"); return {place, kind, id}; };
  const title = key => { const {kind, id} = parts(key); return `${kind} ${id}`; };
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
      if (v === undefined ? now === undefined : v === now) pending.delete(at);
      else pending.set(at, v === undefined ? {path, remove: true} : {path, value: v});
      errors = "";
      render();
    };
    if (!ctx.studio) return shown === undefined ? node("span", {class: "none"}, "not stated") : value(shown);
    if (spec.words || spec.yesNo) {
      const words = spec.yesNo ? [true, false] : spec.words.includes(shown) || shown === undefined ? spec.words : [...spec.words, shown];
      const sel = node("select", {}, node("option", {value: ""}, "(not stated)"),
                       ...words.map((w, i) => node("option", {value: String(i)}, spec.yesNo ? (w ? "yes" : "no") : String(w))));
      sel.value = shown === undefined ? "" : String(words.indexOf(shown));
      sel.onchange = () => set(sel.value === "" ? undefined : words[Number(sel.value)]);
      return sel;
    }
    const numeric = spec.whole || spec.number;
    const input = node("input", numeric ? {type: "number", step: spec.whole ? "1" : "any"} : {type: "text"});
    if (spec.whole) { input.min = spec.whole[0]; if (spec.whole[1] !== undefined) input.max = spec.whole[1]; }
    input.value = shown === undefined ? "" : shown;
    input.placeholder = "not stated";
    input.onchange = () => {
      const t = input.value.trim();
      set(t === "" ? undefined : numeric ? Number(t) : t);
    };
    return input;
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
    for (const [name, v] of Object.entries(rec)) {
      if (holds.includes(name)) continue;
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
    if (lastResult) b.append(node("span", {class: "result"}, lastResult));
  }

  async function post(url, body) {
    const r = await fetch(url, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)});
    return {status: r.status, ...(await r.json())};
  }

  async function send() {
    const before = ctx.found.map(f => f.text);
    let answer;
    try {
      answer = await post("/studio/edit", {file: ctx.file, of: (design.derived || {}).of, edits: [...pending.values()]});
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
      return render();
    }
    pending.clear(); errors = "";
    await ctx.reload();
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
