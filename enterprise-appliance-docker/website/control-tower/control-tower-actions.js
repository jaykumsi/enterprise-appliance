/* AWS Control Tower: RDS, S3, DynamoDB, DocumentDB, MSK (Kafka) and SQS actions, backed by /api (control-tower-api -> Floci). */
(function () {
  "use strict";
  var m = location.pathname.match(/\/domains\/([a-z0-9-]+)\/control-tower\.html$/);
  if (!m) return;
  var slug = m[1];
  var base = "/api";
  var api = base + "/companies/" + slug;
  var ICONS = "../../assets/aws-icons/";
  var FORMAT_LABELS = { zipped: "Zipped (CSV in .zip)", csv: "CSV", parquet: "Parquet", json: "JSON Lines", xml: "XML" };
  var NICE = [10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000, 200000, 500000, 1000000];
  var state = null, busy = {}, jobsByKey = {}, polling = {};
  var sel = { size: "small", s3Records: 1000, s3DeltaFormats: ["csv"], dynamodbSize: "small", dynamodbRecords: 100, dynamodbDeltaFormats: ["csv"],
    docdbSize: "small", docdbRecords: 1000, docdbDeltaFormats: ["csv"],
    streamSize: "small", streamDests: ["kafka", "sqs", "sqs_fifo"], streamRate: 10, streamMinutes: 5, streamCount: 25, sqsQueue: "", streamArchive: false, streamSqsArchive: false, streamKinesisArchive: false };
  try { var saved = JSON.parse(localStorage.getItem("ct-sel") || "null"); if (saved) for (var k in saved) if (k in sel) sel[k] = saved[k]; } catch (e) {}

  var anchor = document.querySelector(".panel.soon");
  if (!anchor) return;
  brand();
  var wrap = anchor.parentElement;
  wrap.innerHTML = "";
  var root = el("div", "ct");
  wrap.appendChild(root);

  // ---------- page branding ----------
  function brand() {
    var h1 = document.querySelector(".hero h1");
    if (h1) h1.textContent = "AWS Control Tower";
    var eyebrow = document.querySelector(".hero .eyebrow");
    if (eyebrow && eyebrow.lastChild && eyebrow.lastChild.nodeType === 3)
      eyebrow.lastChild.textContent = eyebrow.lastChild.textContent.replace(/Control Tower\s*$/, "AWS Control Tower");
    var icon = document.querySelector(".hero .co-head .app-icon");
    if (icon) {
      var img = new Image();
      img.src = ICONS + "AWSControlTower.svg";
      img.alt = "";
      img.className = "app-icon ct-hero-icon";
      icon.replaceWith(img);
    }
    var hero = document.querySelector(".hero p");
    if (hero) {
      hero.textContent = "";
      var strip = el("span", "ct-provider");
      var logo = new Image();
      logo.src = ICONS + "AWSCloudlogo.svg";
      logo.alt = "";
      strip.appendChild(logo);
      strip.appendChild(el("span", null, "AWS · us-east-1 · local emulator (Floci)"));
      hero.appendChild(strip);
      hero.appendChild(el("span", "ct-hero-text",
        "Build this company's data platform on AWS: databases, a data lake landing zone, an initial load, " +
        "recurring delta loads and a real-time change stream. Buttons turn off once a resource exists."));
    }
    document.title = document.title.replace(/(AWS )?Control Tower$/, "AWS Control Tower");
  }

  // ---------- helpers ----------
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function cap(s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; }
  function num(n) { return n == null ? "?" : Number(n).toLocaleString("en-US"); }
  function bytes(n) {
    if (n == null) return "";
    if (n >= 1e9) return (n / 1e9).toFixed(1) + " GB";
    if (n >= 1e6) return (n / 1e6).toFixed(1) + " MB";
    return Math.max(1, Math.round(n / 1e3)) + " KB";
  }
  function save() { try { localStorage.setItem("ct-sel", JSON.stringify(sel)); } catch (e) {} }

  function request(method, url, body) {
    return fetch(url, {
      method: method,
      headers: body ? { "Content-Type": "application/json" } : {},
      body: body ? JSON.stringify(body) : undefined
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) {
        if (!r.ok) throw new Error(typeof j.detail === "string" ? j.detail : "Request failed (" + r.status + ")");
        return j;
      });
    });
  }

  function load() {
    return request("GET", api + "/status").then(function (s) {
      state = s;
      (s.jobs || []).forEach(track);
      render();
      refreshPeeks();
    }).catch(function (e) {
      root.innerHTML = "";
      var p = el("div", "panel ct-error");
      p.innerHTML = "<b>Can't reach the Control Tower API.</b><p>" + esc(e.message) +
        "</p><p>Check that the <code>control-tower-api</code> and <code>floci</code> containers are running.</p>";
      p.appendChild(button("Try again", false, function () { root.innerHTML = ""; load(); }));
      root.appendChild(p);
    });
  }

  var noteEl = el("div", "ct-note");
  noteEl.setAttribute("role", "status");
  noteEl.setAttribute("aria-live", "polite");
  function note(text, kind) { noteEl.textContent = text; noteEl.className = "ct-note " + (kind || ""); }

  // ---------- jobs ----------
  function serviceOf(job) { return job.key.split(":")[1]; }

  function track(job) {
    jobsByKey[serviceOf(job)] = job;
    if (job.status === "running" && !polling[job.id]) poll(job.id);
  }

  function poll(id) {
    polling[id] = polling[id] || true;
    request("GET", base + "/jobs/" + id).then(function (job) {
      jobsByKey[serviceOf(job)] = job;
      if (job.status === "running") {
        updateProgress(job);
        if (serviceOf(job) === "stream" && (polling[id] = (polling[id] || 0) + 1) % 5 === 0) refreshCounts();
        setTimeout(function () { poll(id); }, 1000);
        return;
      }
      delete polling[id];
      delete jobsByKey[serviceOf(job)];
      if (job.status === "done") {
        var r = job.result || {};
        if (r.report) fetchReport(true);
        var extra = r.report ? " Kafka " + num(r.kafka_messages) + " messages · SQS " + num(r.sqs_waiting) + " waiting · Kinesis " +
            num(r.kinesis_records) + " records. Results are in 4 · Stream report."
          : r.kinesis_archive ? " Archived " + num(r.records) + " records from Kinesis in " + num(r.files) + " files to S3."
          : r.sqs_archive ? " Archived " + num(r.records) + " messages from " + r.queue + " in " + num(r.files) +
            " files to S3 and deleted them from the queue." + (r.left_in_queue ? " Left " + num(r.left_in_queue) +
            " messages that aren't change events in the queue." : "")
          : r.tombstones_skipped != null ? " Archived " + num(r.records) + " events in " + num(r.files) + " files to S3." +
            (r.tombstones_skipped ? " Skipped " + num(r.tombstones_skipped) + " tombstones." : "")
          : r.events != null ? " " + num(r.events) + " events (+" + num(r.inserts) + " · ~" + num(r.updates) + " · −" +
            num(r.deletes) + ") at " + r.actual_rate + "/s."
          : r.deleted_files != null ? " Deleted " + num(r.deleted_files) + " files" + (r.deltas_reset ? ", including the delta batches for this size." : ".")
          : r.deleted_items != null ? " Deleted " + num(r.deleted_items) + " records; you can load the initial data again."
          : r.batch ? " Batch " + r.batch + ": " + num(r.inserts) + " new rows, " + num(r.updates) + " updates."
          : r.rows != null ? " " + num(r.rows) + " records" + (r.files ? " in " + num(r.files) + " files" : "") + "." : "";
        note(job.label + ": done in " + job.elapsed + "s." + extra, "ok");
      } else note(job.label + ": " + job.error, "err");
      load();
    }).catch(function () { setTimeout(function () { poll(id); }, 3000); });
  }

  function updateProgress(job) {
    var bar = document.querySelector('[data-job="' + serviceOf(job) + '"]');
    if (!bar) return render();
    fillProgress(bar, job);
  }

  function fillProgress(box, job) {
    var text = box.querySelector(".ct-progress-text");
    if (!job.total) {   // runs until stopped
      box.classList.add("open-ended");
      box.querySelector(".ct-bar span").style.width = "100%";
      text.textContent = job.label + " · " + job.message + " · " + job.elapsed + "s";
      return;
    }
    var pct = Math.min(100, Math.round(100 * job.done / job.total));
    box.querySelector(".ct-bar span").style.width = pct + "%";
    var unit = /^(Stream at|Publish \d)/.test(job.label) ? " events (" : " records (";
    text.textContent = job.label + " · " + job.message + " · " + num(job.done) + " of " + num(job.total) + unit + pct + "%) · " + job.elapsed + "s";
  }

  function progress(service) {
    var job = jobsByKey[service];
    if (!job || job.status !== "running") return null;
    var box = el("div", "ct-progress");
    box.setAttribute("data-job", service);
    var bar = el("div", "ct-bar");
    bar.appendChild(el("span"));
    box.appendChild(bar);
    box.appendChild(el("p", "ct-progress-text"));
    fillProgress(box, job);
    return box;
  }

  // Start an action. Jobs (long loads) are polled; quick actions just reload the status.
  function run(key, label, fn) {
    busy[key] = true;
    note("Working: " + label + "…", "info");
    render();
    return fn().then(function (res) {
      if (res && res.id && res.status) {
        track(res);
        note(label + ": started. You can leave this page; the load keeps running.", "info");
      } else note(label + ": done.", "ok");
    }).catch(function (e) {
      note(label + ": " + e.message, "err");
    }).then(function () {
      delete busy[key];
      return load();
    });
  }

  // ---------- controls ----------
  function button(label, disabled, onClick, opts) {
    opts = opts || {};
    var b = el("button", "ct-btn" + (opts.secondary ? " secondary" : "") + (opts.done ? " done" : "") + (opts.small ? " small" : ""));
    b.type = "button";
    if (opts.done) b.innerHTML = '<svg class="i" aria-hidden="true"><use href="#i-check"/></svg>';
    b.appendChild(document.createTextNode(label));
    b.disabled = !!disabled;
    if (onClick) b.addEventListener("click", onClick);
    return b;
  }

  // A red text button that asks before deleting.
  function deleteButton(label, disabled, question, onConfirm) {
    var b = el("button", "ct-delete", label);
    b.type = "button";
    b.disabled = !!disabled;
    b.addEventListener("click", function () { if (window.confirm(question)) onConfirm(); });
    return b;
  }

  function link(label, href, disabled, newTab, cls) {
    if (disabled) return button(label, true, null, { secondary: true });
    var a = el("a", cls || "ct-btn secondary", label);
    a.href = href;
    if (newTab) { a.target = "_blank"; a.rel = "noopener"; } else a.setAttribute("download", "");
    return a;
  }

  function card(title, icon, sub) {
    var c = el("section", "panel ct-card");
    var h = el("div", "ct-head");
    var img = new Image();
    img.src = ICONS + icon;
    img.alt = "";
    img.className = "ct-aws-icon";
    h.appendChild(img);
    var t = el("div", "ct-title");
    t.appendChild(el("h2", null, title));
    t.appendChild(el("span", null, sub));
    h.appendChild(t);
    c.appendChild(h);
    return c;
  }

  function statusRow(ok, text) {
    var s = el("p", "ct-status " + (ok ? "ok" : "todo"));
    s.innerHTML = '<span class="ct-dot" aria-hidden="true"></span>' + esc(text);
    return s;
  }

  function sizeSelect(label, value, targets, onChange, disabled, files) {
    var w = el("label", "ct-field");
    w.appendChild(el("span", null, label));
    var s = el("select");
    state.sizes.forEach(function (o) {
      var text = cap(o) + " (~" + num(targets[o]) + " records" + (files ? ", " + files[o] + (files[o] === 1 ? " file" : " files") + " per big table" : "") + ")";
      var opt = el("option", null, text);
      opt.value = o;
      if (o === value) opt.selected = true;
      s.appendChild(opt);
    });
    s.disabled = !!disabled;
    s.addEventListener("change", function () { onChange(s.value); });
    w.appendChild(s);
    return w;
  }

  // Record-count slider for delta loads, snapping to 10, 20, 50, 100, …
  function recordSlider(label, value, max, onChange, disabled) {
    var steps = NICE.filter(function (n) { return n >= state.delta.min && n <= max; });
    var idx = steps.indexOf(value);
    if (idx < 0) idx = steps.reduce(function (best, n, i) { return Math.abs(n - value) < Math.abs(steps[best] - value) ? i : best; }, 0);
    var w = el("label", "ct-field ct-slider");
    var head = el("span", "ct-slider-head");
    head.appendChild(el("span", null, label));
    var out = el("output", null, num(steps[idx]) + " records");
    head.appendChild(out);
    w.appendChild(head);
    var input = el("input");
    input.type = "range";
    input.min = 0;
    input.max = steps.length - 1;
    input.step = 1;
    input.value = idx;
    input.disabled = !!disabled;
    input.setAttribute("aria-valuetext", num(steps[idx]) + " records");
    input.addEventListener("input", function () {
      out.textContent = num(steps[input.value]) + " records";
      input.setAttribute("aria-valuetext", out.textContent);
    });
    input.addEventListener("change", function () { onChange(steps[input.value]); });
    w.appendChild(input);
    var ticks = el("span", "ct-slider-ticks");
    ticks.appendChild(el("span", null, num(steps[0])));
    ticks.appendChild(el("span", null, num(steps[steps.length - 1])));
    w.appendChild(ticks);
    return { el: w, value: function () { return steps[input.value]; } };
  }

  function section(c, title) { c.appendChild(el("h3", "ct-sub", title)); }

  // Checkboxes for the formats a delta batch is written in. allowed[f] false = shown but can't be ticked.
  function formatPicker(legend, picked, allowed, disabled, onChange, offTitle) {
    var fieldset = el("fieldset", "ct-checks");
    fieldset.appendChild(el("legend", null, legend));
    state.formats.forEach(function (f) {
      var ok = !allowed || !!allowed[f];
      var lab = el("label", "ct-check" + (ok ? "" : " off"));
      var box = el("input");
      box.type = "checkbox";
      box.value = f;
      box.checked = ok && picked.indexOf(f) >= 0;
      box.disabled = !ok || disabled;
      box.addEventListener("change", function () {
        onChange(Array.prototype.map.call(fieldset.querySelectorAll("input:checked"), function (b) { return b.value; }));
      });
      lab.appendChild(box);
      lab.appendChild(document.createTextNode(FORMAT_LABELS[f] || f));
      if (!ok && offTitle) lab.title = offTitle;
      fieldset.appendChild(lab);
    });
    return fieldset;
  }

  // Batch history, newest first. downloadFor(batch) may return a URL for a per-batch download.
  function history(batches, downloadFor) {
    var box = el("div", "ct-history");
    if (!batches.length) {
      box.appendChild(el("p", "ct-meta", "No delta batches yet."));
      return box;
    }
    var total = batches.reduce(function (s, b) { return s + (b.inserts || 0) + (b.updates || 0); }, 0);
    box.appendChild(el("p", "ct-meta", batches.length + (batches.length === 1 ? " batch, " : " batches, ") + num(total) + " delta records in total."));
    var ul = el("ul", "ct-batches");
    batches.slice().reverse().slice(0, 6).forEach(function (b) {
      var li = el("li");
      li.appendChild(el("b", null, "Batch " + b.batch));
      if (b.size === "legacy") li.appendChild(el("span", "ct-chip", "earlier delta"));
      else if (b.records != null) li.appendChild(el("span", "ct-chip", num(b.records) + " records"));
      else if (b.size) li.appendChild(el("span", "ct-chip", cap(b.size)));
      if (b.inserts != null) li.appendChild(el("span", "ct-meta", "+" + num(b.inserts) + " inserted · " + num(b.updates) + " updated" +
        (b.deletes != null ? " · " + num(b.deletes) + " deleted" : "")));
      if (b.change_ts) li.appendChild(el("span", "ct-meta", "data date " + b.change_ts.slice(0, 10)));
      if (b.formats && b.formats.length) li.appendChild(el("span", "ct-meta", b.formats.map(function (f) { return FORMAT_LABELS[f] || f; }).join(", ")));
      var url = downloadFor && downloadFor(b);
      if (url) li.appendChild(link("Download", url, false, false, "ct-link"));
      ul.appendChild(li);
    });
    box.appendChild(ul);
    if (batches.length > 6) box.appendChild(el("p", "ct-meta", (batches.length - 6) + " older batches not shown."));
    return box;
  }

  // Initial load + recurring deltas for a database card (DynamoDB, DocumentDB).
  function loadControls(c, service, name, created, loaded) {
    var job = jobsByKey[service];
    var running = !!(job && job.status === "running");
    var targets = state.targets[service];

    section(c, "Initial load");
    var sizeKey = service + "Size";
    var size = loaded.size || sel[sizeKey];
    var row = el("div", "ct-controls");
    row.appendChild(sizeSelect("Data size", size, targets, function (v) { sel[sizeKey] = v; save(); render(); },
      loaded.initial || !created || running));
    row.appendChild(button(busy[service + "-initial"] ? "Starting…" : loaded.initial ? "Initial load done" : "Load initial data",
      !created || loaded.initial || running || busy[service + "-initial"], function () {
        run(service + "-initial", name + " " + size + " initial load", function () {
          return request("POST", api + "/" + service + "/initial", { size: size });
        });
      }, { done: loaded.initial }));
    if (loaded.initial) row.appendChild(deleteButton(busy[service + "-delete"] ? "Deleting…" : "Delete loaded data",
      running || busy[service + "-delete"],
      "Delete all data in the " + name + " tables, including " + loaded.batches.length + " delta batch(es) and their files? " +
      "The tables stay, so you can load the initial data again.", function () {
        run(service + "-delete", "Delete " + name + " data", function () { return request("DELETE", api + "/" + service + "/data"); });
      }));
    c.appendChild(row);
    if (loaded.initial && loaded.target) c.appendChild(el("p", "ct-meta", "Loaded: " + cap(loaded.size) + " (~" + num(loaded.target) + " records)."));

    section(c, "Delta loads (recurring)");
    var recKey = service + "Records";
    var next = loaded.batches.length + 1;
    var fmtKey = service + "DeltaFormats";
    var picked = sel[fmtKey].filter(function (f) { return state.formats.indexOf(f) >= 0; });
    var meta = el("p", "ct-meta");
    function describe() {
      meta.textContent = picked.length
        ? "Each batch goes into " + name + " and is also saved as files in the ticked formats (10,000 records per file), with a Download link below."
        : "Nothing ticked: the batch only goes into " + name + ", with no files to download.";
    }
    c.appendChild(formatPicker("Also export this batch as files", picked, null, !loaded.initial || running, function (v) {
      picked = v;
      sel[fmtKey] = v;
      save();
      describe();
    }));
    var slider = recordSlider("Records in the next batch", sel[recKey], state.delta.max[service],
      function (v) { sel[recKey] = v; save(); }, !loaded.initial || running);
    c.appendChild(slider.el);
    var drow = el("div", "ct-actions");
    drow.appendChild(button(busy[service + "-delta"] ? "Starting…" : "Apply delta batch " + next,
      !loaded.initial || running || busy[service + "-delta"], function () {
        var n = slider.value(), chosen = picked.slice();
        sel[recKey] = n;
        save();
        var label = chosen.length ? ", files: " + chosen.map(function (f) { return FORMAT_LABELS[f] || f; }).join(", ") : "";
        run(service + "-delta", name + " delta batch " + next + " (" + num(n) + " records" + label + ")", function () {
          return request("POST", api + "/" + service + "/delta", { records: n, formats: chosen });
        });
      }));
    c.appendChild(drow);
    describe();
    c.appendChild(meta);
    var p = progress(service);
    if (p) c.appendChild(p);
    c.appendChild(history(loaded.batches, function (b) {
      return b.formats && b.formats.length && b.files ? api + "/" + service + "/download?batch=" + b.batch : null;
    }));
  }

  // ---------- cards ----------
  function render() {
    if (!state) return;
    root.innerHTML = "";
    var grid = el("div", "ct-grid");
    grid.appendChild(rdsCard());
    grid.appendChild(dynamoCard());
    if (state.docdb) grid.appendChild(docdbCard());
    root.appendChild(grid);
    root.appendChild(s3Card());
    if (state.streaming) {
      var sgrid = el("div", "ct-grid ct-grid-2");
      sgrid.appendChild(mskCard());
      sgrid.appendChild(sqsCard());
      if (state.streaming.kinesis) sgrid.appendChild(kinesisCard());
      root.appendChild(sgrid);
      root.appendChild(streamCard());
    }
    root.appendChild(noteEl);
  }

  function rdsCard() {
    var r = state.rds;
    var c = card("Amazon RDS", "AmazonRDS.svg", "PostgreSQL · instance " + r.instance);
    var text;
    if (r.created) text = "Data model created: " + r.tables_found + " tables in " + r.database + "." + r.schema;
    else if (r.error) text = r.error;
    else if (!r.instance_status) text = "Not created. The first click also starts the shared RDS instance (can take a minute).";
    else if (r.instance_status !== "available") text = "Instance is " + r.instance_status + "…";
    else text = r.tables_found + " of " + r.tables_expected + " tables in database " + r.database;
    c.appendChild(statusRow(r.created, text));
    var row = el("div", "ct-actions");
    row.appendChild(button(busy.rds ? "Creating…" : r.created ? "Data model created" : "Create data model (DDL)",
      r.created || busy.rds, function () { run("rds", "Create RDS data model", function () { return request("POST", api + "/rds"); }); },
      { done: r.created }));
    row.appendChild(link("Download DDL script", api + "/rds/ddl"));
    c.appendChild(row);
    if (r.host_endpoint) c.appendChild(el("p", "ct-meta", "Connect from your machine: " + r.host_endpoint +
      " · database " + r.database + " · user " + r.user + " (password in the README)"));
    return c;
  }

  function dynamoCard() {
    var d = state.dynamodb;
    var c = card("Amazon DynamoDB", "AmazonDynamoDB.svg", d.tables_expected + " tables · keys from the primary keys · an index per foreign key");
    c.appendChild(statusRow(d.created, d.created ? "Data model created: " + d.tables_found + " tables"
      : d.tables_found + " of " + d.tables_expected + " tables exist"));
    var row = el("div", "ct-actions");
    row.appendChild(button(busy.ddb ? "Creating…" : d.created ? "Data model created" : "Create data model (DDL)",
      d.created || busy.ddb, function () { run("ddb", "Create DynamoDB data model", function () { return request("POST", api + "/dynamodb"); }); },
      { done: d.created }));
    row.appendChild(link("Download DDL script", api + "/dynamodb/ddl"));
    if (d.admin_url) row.appendChild(link("Browse tables ↗", d.admin_url, false, true));
    c.appendChild(row);
    loadControls(c, "dynamodb", "DynamoDB", d.created, d.loaded);
    var ul = el("ul", "ct-tables");
    d.tables.forEach(function (t) {
      ul.appendChild(el("li", t.exists ? "ok" : "", t.name + (t.exists ? " · " + num(t.items) : "")));
    });
    c.appendChild(ul);
    return c;
  }

  function docdbCard() {
    var d = state.docdb;
    var c = card("Amazon DocumentDB", "AmazonDocumentDB.svg", "MongoDB-compatible · cluster " + d.cluster);
    var text;
    if (d.error) text = d.error;
    else if (d.created) text = "Data model created: " + d.collections_found + " collections in database " + d.database;
    else if (!d.cluster_status) text = "Not created. The first click also starts the shared cluster (can take a minute).";
    else if (d.cluster_status !== "available") text = "Cluster is " + d.cluster_status + "…";
    else text = d.collections_found + " of " + d.collections_expected + " collections exist";
    c.appendChild(statusRow(d.created, text));
    var row = el("div", "ct-actions");
    row.appendChild(button(busy.docdb ? "Creating…" : d.created ? "Data model created" : "Create data model (DDL)",
      d.created || busy.docdb, function () { run("docdb", "Create DocumentDB data model", function () { return request("POST", api + "/docdb"); }); },
      { done: d.created }));
    row.appendChild(link("Download DDL script", api + "/docdb/ddl"));
    c.appendChild(row);
    loadControls(c, "docdb", "DocumentDB", d.created, d.loaded);
    var ul = el("ul", "ct-tables");
    d.collections.forEach(function (col) {
      ul.appendChild(el("li", col.exists ? "ok" : "", col.name + (col.exists ? " · " + num(col.documents) : "")));
    });
    c.appendChild(ul);
    c.appendChild(el("p", "ct-meta", "Connect with Compass or mongosh: " + d.connection_string + " (password in the README)."));
    return c;
  }

  function s3Card() {
    var s = state.s3;
    var job = jobsByKey.s3;
    var running = !!(job && job.status === "running");
    var c = card("Amazon S3 · landing zone", "AmazonSimpleStorageService.svg", "s3://" + s.bucket);
    c.classList.add("ct-wide");
    c.appendChild(statusRow(s.exists, s.exists ? "Bucket created" : "Bucket not created yet"));
    var row = el("div", "ct-actions");
    row.appendChild(button(busy.bucket ? "Creating…" : s.exists ? "Bucket created" : "Create landing-zone bucket",
      s.exists || busy.bucket, function () { run("bucket", "Create bucket", function () { return request("POST", api + "/s3/bucket"); }); },
      { done: s.exists }));
    c.appendChild(row);
    var p = progress("s3");
    if (p) c.appendChild(p);

    var cols = el("div", "ct-s3");
    var left = el("div"), right = el("div");
    cols.appendChild(left);
    cols.appendChild(right);
    c.appendChild(cols);

    // Initial load: one button per format, split into part files.
    section(left, "Initial load");
    var controls = el("div", "ct-controls");
    controls.appendChild(sizeSelect("Data size", sel.size, state.targets.s3, function (v) { sel.size = v; save(); render(); },
      false, state.files));
    left.appendChild(controls);
    var have = s.initial[sel.size] || {};
    var list = el("ul", "ct-formats");
    state.formats.forEach(function (f) {
      var info = have[f];
      var key = "s3-" + f + "-" + sel.size;
      var li = el("li", info ? "ok" : "");
      var body = el("div", "ct-fbody");
      body.appendChild(el("b", null, FORMAT_LABELS[f] || f));
      body.appendChild(el("code", null, f + "/" + sel.size + "/initial/<table>/part-NNNNN"));
      if (info) body.appendChild(el("span", "ct-meta", (info.rows != null ? num(info.rows) + " records · " : "") +
        num(info.files) + " files" + (info.bytes ? " · " + bytes(info.bytes) : "")));
      li.appendChild(body);
      if (info) li.appendChild(link("Download", api + "/s3/download?size=" + sel.size + "&load=initial&format=" + f, false, false, "ct-link"));
      if (info) {
        var size0 = sel.size, others = Object.keys(have).filter(function (o) { return o !== f; });
        var nBatches = (s.deltas[size0] || []).length;
        var q = "Delete the " + size0 + " " + (FORMAT_LABELS[f] || f) + " initial load (" + num(info.files) + " files)?" +
          (others.length ? "" : nBatches ? " It's the last " + size0 + " initial load, so its " + nBatches +
            " delta batch(es) are deleted too and the next delta starts again at batch 1." : "");
        li.appendChild(deleteButton(busy["s3-del-" + f + "-" + size0] ? "Deleting…" : "Delete", running || busy["s3-del-" + f + "-" + size0], q, function () {
          run("s3-del-" + f + "-" + size0, "Delete " + size0 + " " + (FORMAT_LABELS[f] || f) + " initial load", function () {
            return request("DELETE", api + "/s3/data?size=" + size0 + "&format=" + f);
          });
        }));
      }
      var label = busy[key] ? "Starting…" : info ? "Created" : !s.exists ? "Needs bucket" : "Create folders + data";
      li.appendChild(button(label, info || !s.exists || running || busy[key], function () {
        var size = sel.size;
        run(key, (FORMAT_LABELS[f] || f) + " " + size + " initial load", function () {
          return request("POST", api + "/s3/data", { format: f, size: size });
        });
      }, { done: !!info }));
      list.appendChild(li);
    });
    left.appendChild(list);

    // Recurring deltas for the chosen base size, written only in the formats picked here.
    section(right, "Delta loads (recurring)");
    var fmts = state.formats.filter(function (f) { return have[f]; });
    var batches = s.deltas[sel.size] || [];
    var next = batches.length + 1;
    var picked = sel.s3DeltaFormats.filter(function (f) { return fmts.indexOf(f) >= 0; });
    if (!picked.length && fmts.length) picked = [fmts[0]];

    var genBtn;
    right.appendChild(formatPicker("Formats for this batch", picked, have, running, function (v) {
      picked = v;
      sel.s3DeltaFormats = v;
      save();
      if (genBtn) genBtn.disabled = !picked.length || running || busy[key];
    }, "No " + sel.size + " initial load in this format yet"));

    var slider = recordSlider("Records in the next batch", sel.s3Records, state.delta.max.s3,
      function (v) { sel.s3Records = v; save(); }, !fmts.length || running);
    right.appendChild(slider.el);
    var drow = el("div", "ct-actions");
    var key = "s3-delta-" + sel.size;
    genBtn = button(busy[key] ? "Starting…" : "Generate delta batch " + next, !picked.length || running || busy[key], function () {
      var n = slider.value(), baseSize = sel.size, chosen = picked.slice();
      sel.s3Records = n;
      save();
      run(key, "Delta batch " + next + " (" + num(n) + " records, " + chosen.map(function (f) { return FORMAT_LABELS[f] || f; }).join(", ") +
        ") for the " + baseSize + " dataset", function () {
        return request("POST", api + "/s3/delta", { base_size: baseSize, records: n, formats: chosen });
      });
    });
    drow.appendChild(genBtn);
    right.appendChild(drow);
    right.appendChild(el("p", "ct-meta", fmts.length
      ? "Builds on the " + sel.size + " initial load. Only the ticked formats are written, under <format>/" + sel.size +
        "/delta/batch-NNNN/<table>/ (10,000 records per file). Formats without a " + sel.size + " initial load can't be picked."
      : "Create the " + sel.size + " initial load in at least one format first."));
    right.appendChild(history(batches, function (b) {
      return api + "/s3/download?size=" + sel.size + "&load=delta&batch=" + b.batch;
    }));

    c.appendChild(el("p", "ct-meta", "Record counts are totals across all tables. Master tables (customers, products, accounts) stay small; " +
      "transaction tables (orders, payments, transactions) grow, with up to three years of history. Medium and Large split big tables into " +
      "10 and 100 files (at least 1,000 records per file). Each folder has a _manifest.json listing its files and row counts. Delta rows carry " +
      "change_type (INSERT, UPDATE or DELETE), change_ts and batch_id. A batch is about 70% inserts, 20% updates and 10% deletes, and " +
      "every table's file gets all three. Deletes take a transaction with its child rows (an order with its items and payments), " +
      "or a master row nothing uses yet, so every foreign key stays valid."));
    return c;
  }


  // ---------- real-time streaming: Amazon MSK (Kafka) and Amazon SQS ----------
  var peeks = {};   // "kafka:<table>" or "sqs:<queue>" -> { loading, data, error }

  function countSpan(key, text) {
    var s = el("span", "ct-count", text);
    s.setAttribute("data-count", key);
    return s;
  }

  function queueCount(x) {
    return num(x.messages) + " waiting" + (x.in_flight ? ", " + num(x.in_flight) + " in flight" : "");
  }

  // While a stream runs: update the topic and queue counts in place (no re-render, so nothing you're doing is reset).
  var countsBusy = false;
  function refreshCounts() {
    if (countsBusy || !state || !state.streaming) return;
    countsBusy = true;
    request("GET", api + "/streaming/counts").then(function (c) {
      function set(key, text) {
        var e = root.querySelector('[data-count="' + key + '"]');
        if (e && e.textContent !== text) {
          e.textContent = text;
          e.classList.remove("bump");
          void e.offsetWidth;   // restart the highlight animation
          e.classList.add("bump");
        }
      }
      state.streaming.kafka.topics.forEach(function (t) {
        if (c.topics[t.name] != null) { t.messages = c.topics[t.name]; set("topic:" + t.name, num(t.messages) + " messages"); }
      });
      state.streaming.sqs.queues.forEach(function (x) {
        var q = c.queues[x.name];
        if (q) { x.messages = q.messages; x.in_flight = q.in_flight; set("queue:" + x.name, queueCount(x)); }
      });
      if (state.streaming.kinesis && c.kinesis != null) {
        state.streaming.kinesis.records = c.kinesis;
        set("kinesis:records", num(c.kinesis) + " records written");
      }
    }).catch(function () {}).then(function () { countsBusy = false; });
  }

  function fetchPeek(key, url) {
    peeks[key] = { loading: true, url: url };
    render();
    request("GET", url).then(function (d) { if (peeks[key]) peeks[key] = { data: d, url: url }; })
      .catch(function (e) { if (peeks[key]) peeks[key] = { error: e.message, url: url }; })
      .then(render);
  }

  // Open peek panels show what was there when opened; refresh them whenever the page reloads its status.
  function refreshPeeks() {
    Object.keys(peeks).forEach(function (key) { if (!peeks[key].loading) fetchPeek(key, peeks[key].url); });
  }

  function peekButton(key, url) {
    var open = !!peeks[key];
    return button(open ? "Hide" : "Peek", false, function () {
      if (peeks[key]) { delete peeks[key]; render(); return; }
      fetchPeek(key, url);
    }, { secondary: true, small: true });
  }

  function peekPanel(key, describe) {
    var p = peeks[key];
    if (!p) return null;
    var box = el("div", "ct-peek");
    if (p.loading) box.appendChild(el("p", "ct-meta", "Loading the newest messages…"));
    else if (p.error) box.appendChild(el("p", "ct-meta", p.error));
    else if (!p.data.messages.length) box.appendChild(el("p", "ct-meta", "No messages yet."));
    else {
      box.appendChild(el("p", "ct-meta", "Newest " + p.data.messages.length + " messages, newest first. " + describe));
      p.data.messages.forEach(function (msg) { box.appendChild(el("pre", null, JSON.stringify(msg, null, 2))); });
    }
    return box;
  }

  function checks(legend, options, picked, disabled, onChange) {
    var fieldset = el("fieldset", "ct-checks");
    fieldset.appendChild(el("legend", null, legend));
    options.forEach(function (o) {
      var lab = el("label", "ct-check" + (o.ok ? "" : " off"));
      var box = el("input");
      box.type = "checkbox";
      box.value = o.value;
      box.checked = o.ok && picked.indexOf(o.value) >= 0;
      box.disabled = !o.ok || disabled;
      box.addEventListener("change", function () {
        onChange(Array.prototype.map.call(fieldset.querySelectorAll("input:checked"), function (b) { return b.value; }));
      });
      lab.appendChild(box);
      lab.appendChild(document.createTextNode(o.label));
      if (!o.ok && o.offTitle) lab.title = o.offTitle;
      fieldset.appendChild(lab);
    });
    return fieldset;
  }

  function choice(label, options, value, disabled, onChange) {
    var w = el("label", "ct-field");
    w.appendChild(el("span", null, label));
    var s = el("select");
    options.forEach(function (o) {
      var opt = el("option", null, o.label);
      opt.value = o.value;
      if (String(o.value) === String(value)) opt.selected = true;
      s.appendChild(opt);
    });
    s.disabled = !!disabled;
    s.addEventListener("change", function () { onChange(s.value); });
    w.appendChild(s);
    return w;
  }

  function rateSlider(value, steps, onChange, disabled, title, unit) {
    title = title || "Events per second";
    unit = unit === undefined ? " / s" : unit;
    var idx = steps.indexOf(value);
    if (idx < 0) idx = steps.reduce(function (best, n, i) { return Math.abs(n - value) < Math.abs(steps[best] - value) ? i : best; }, 0);
    var w = el("label", "ct-field ct-slider");
    var head = el("span", "ct-slider-head");
    head.appendChild(el("span", null, title));
    var out = el("output", null, num(steps[idx]) + unit);
    head.appendChild(out);
    w.appendChild(head);
    var input = el("input");
    input.type = "range";
    input.min = 0;
    input.max = steps.length - 1;
    input.step = 1;
    input.value = idx;
    input.disabled = !!disabled;
    input.setAttribute("aria-valuetext", out.textContent);
    input.addEventListener("input", function () {
      out.textContent = num(steps[input.value]) + unit;
      if (input.onvalue) input.onvalue(steps[input.value]);
      input.setAttribute("aria-valuetext", out.textContent);
    });
    input.addEventListener("change", function () { onChange(steps[input.value]); });
    w.appendChild(input);
    var ticks = el("span", "ct-slider-ticks");
    ticks.appendChild(el("span", null, num(steps[0])));
    ticks.appendChild(el("span", null, num(steps[steps.length - 1])));
    w.appendChild(ticks);
    return { el: w, value: function () { return steps[input.value]; } };
  }

  function mskCard() {
    var k = state.streaming.kafka;
    var c = card("Amazon MSK · Kafka", "AmazonMSK.svg", "Cluster " + k.cluster + " · " + k.partitions + " partitions per topic · keyed by primary key");
    var text;
    if (k.error) text = k.error;
    else if (k.created) text = "Topics created: " + k.topics.length + " topics, one per table";
    else if (!k.cluster_status) text = "Not created. The first click also starts the shared Kafka cluster (a few seconds).";
    else if (k.cluster_status !== "ACTIVE") text = "Cluster is " + k.cluster_status.toLowerCase() + "…";
    else text = k.topics.filter(function (t) { return t.exists; }).length + " of " + k.topics.length + " topics exist";
    c.appendChild(statusRow(k.created, text));
    var row = el("div", "ct-actions");
    row.appendChild(button(busy.kafka ? "Creating…" : k.created ? "Topics created" : "Create Kafka topics",
      k.created || busy.kafka, function () { run("kafka", "Create Kafka topics", function () { return request("POST", api + "/kafka"); }); },
      { done: k.created }));
    if (k.ui_url) row.appendChild(link("Browse topics ↗", k.ui_url, !k.created, true));
    c.appendChild(row);
    if (k.bootstrap_host) c.appendChild(el("p", "ct-meta", "Bootstrap servers: " + k.bootstrap_host + " from your machine, " +
      k.bootstrap + " from other containers. No authentication."));
    var ul = el("ul", "ct-qlist");
    k.topics.forEach(function (t) {
      var li = el("li", t.exists ? "ok" : "");
      var body = el("div", "ct-fbody");
      body.appendChild(el("b", null, t.name));
      var tm = el("span", "ct-meta", (t.kind === "compacted" ? "Compacted (latest value per key)" : "Kept 7 days") + (t.exists ? " · " : ""));
      if (t.exists) tm.appendChild(countSpan("topic:" + t.name, num(t.messages) + " messages"));
      body.appendChild(tm);
      li.appendChild(body);
      if (t.exists) li.appendChild(peekButton("kafka:" + t.table, api + "/kafka/peek?table=" + encodeURIComponent(t.table)));
      ul.appendChild(li);
      var p = peekPanel("kafka:" + t.table, "Each shows its partition, offset, key and value; a null value is a tombstone.");
      if (p) ul.appendChild(p);
    });
    c.appendChild(ul);
    if (k.created) sampleConsumer(c);
    return c;
  }

  // Sample consumer: reads the next messages as a consumer group and commits, so students can watch offsets and lag.
  var consumed = null;   // last result, kept across re-renders
  function sampleConsumer(c) {
    var group = slug + "-sample-consumer";
    section(c, "Sample consumer");
    c.appendChild(el("p", "ct-meta", "Reads the next messages from all " + slug + " topics as consumer group " + group +
      " and commits how far it got, like an application. Click again to carry on from there. Kafka UI's Consumers page shows the group and its lag."));
    var row = el("div", "ct-actions");
    [100, 1000].forEach(function (n) {
      row.appendChild(button(busy["consume-" + n] ? "Reading…" : "Read next " + num(n), busy["consume-100"] || busy["consume-1000"], function () {
        busy["consume-" + n] = true;
        render();
        request("POST", api + "/kafka/consume", { max: n }).then(function (r) { consumed = r; })
          .catch(function (e) { consumed = { error: e.message }; })
          .then(function () { delete busy["consume-" + n]; load(); });
      }, { secondary: n !== 100 }));
    });
    row.appendChild(deleteButton(busy["consume-reset"] ? "Resetting…" : "Reset consumer group", busy["consume-reset"],
      "Forget how far " + group + " has read, so the next click starts again from the first message?", function () {
        busy["consume-reset"] = true;
        render();
        request("DELETE", api + "/kafka/consume").then(function () { consumed = null; note("Consumer group " + group + " reset: it starts from the first message again.", "ok"); })
          .catch(function (e) { note("Reset consumer group: " + e.message, "err"); })
          .then(function () { delete busy["consume-reset"]; load(); });
      }));
    c.appendChild(row);
    if (!consumed) return;
    var box = el("div", "ct-peek ct-consumed");
    if (consumed.error) { box.appendChild(el("p", "ct-meta", consumed.error)); c.appendChild(box); return; }
    var OPS = { r: "snapshot", c: "insert", u: "update", d: "delete", tombstone: "tombstone" };
    box.appendChild(el("p", null, consumed.read
      ? "Read " + num(consumed.read) + " messages. " + num(consumed.lag) + " left to read (lag)."
      : "Nothing new to read: the group is caught up (lag 0). Start a stream, then read again."));
    if (consumed.read) {
      var list = el("ul", "ct-consumed-tables");
      Object.keys(consumed.by_table).forEach(function (t) {
        var ops = consumed.by_table[t];
        list.appendChild(el("li", null, t + ": " + Object.keys(ops).map(function (o) { return num(ops[o]) + " " + OPS[o]; }).join(", ")));
      });
      box.appendChild(list);
    }
    var tbl = el("table", "ct-offsets");
    var head = el("tr");
    ["Topic", "Partition", "Committed offset", "End offset", "Lag"].forEach(function (h) { head.appendChild(el("th", null, h)); });
    tbl.appendChild(head);
    consumed.partitions.forEach(function (p) {
      var tr = el("tr", p.lag ? "" : "done");
      [p.topic.split(".").pop(), p.partition, num(p.committed), num(p.end), num(p.lag)].forEach(function (v) { tr.appendChild(el("td", null, String(v))); });
      tbl.appendChild(tr);
    });
    var wrap = el("div", "ct-table-wrap");
    wrap.appendChild(tbl);
    box.appendChild(wrap);
    if (consumed.last && consumed.last.length) {
      box.appendChild(el("p", "ct-meta", "Last message read:"));
      box.appendChild(el("pre", null, JSON.stringify(consumed.last[0], null, 2)));
    }
    c.appendChild(box);
  }

  function sqsCard() {
    var q = state.streaming.sqs;
    var c = card("Amazon SQS", "AmazonSQS.svg", "Standard and FIFO queues · dead-letter queues · S3 events");
    var text = q.error ? q.error : q.created ? "Queues created: " + q.queues.length + " queues"
      : q.queues.filter(function (x) { return x.exists; }).length + " of " + q.queues.length + " queues exist";
    c.appendChild(statusRow(q.created, text));
    var row = el("div", "ct-actions");
    row.appendChild(button(busy.sqs ? "Creating…" : q.created ? "Queues created" : "Create SQS queues",
      q.created || busy.sqs, function () { run("sqs", "Create SQS queues", function () { return request("POST", api + "/sqs"); }); },
      { done: q.created }));
    c.appendChild(row);
    var l = q.landing;
    c.appendChild(el("p", "ct-meta", l.connected ? "S3 → SQS: files written to s3://" + l.bucket + " send an event to the landing-events queue."
      : !l.bucket_exists ? "S3 → SQS: create the S3 bucket below, and new files will send events to the landing-events queue."
      : "S3 → SQS: create the queues to get an event for every new file in s3://" + l.bucket + "."));
    var KIND = { standard: "Standard · at least once, best-effort order", fifo: "FIFO · exactly once, in order per row",
      "s3-events": "S3 event notifications", "dead-letter": "Dead-letter queue · messages that failed 3 times" };
    var ul = el("ul", "ct-qlist");
    q.queues.forEach(function (x) {
      var li = el("li", x.exists ? "ok" : "");
      var body = el("div", "ct-fbody");
      body.appendChild(el("b", null, x.name));
      var qm = el("span", "ct-meta", KIND[x.kind] + (x.exists ? " · " : ""));
      if (x.exists) qm.appendChild(countSpan("queue:" + x.name, queueCount(x)));
      body.appendChild(qm);
      li.appendChild(body);
      if (x.exists) li.appendChild(peekButton("sqs:" + x.name, api + "/sqs/peek?queue=" + encodeURIComponent(x.name)));
      ul.appendChild(li);
      var p = peekPanel("sqs:" + x.name, "Peeking doesn't receive them, so they stay in the queue.");
      if (p) ul.appendChild(p);
    });
    c.appendChild(ul);
    if (q.created) sqsConsumer(c, q);
    c.appendChild(el("p", "ct-meta", "From your machine: endpoint http://localhost:4566, queue URL http://localhost:4566/000000000000/<queue>. " +
      "Queues are kept in memory, so after Floci restarts create them again."));
    return c;
  }

  // Sample SQS consumer: receive + delete like a worker, make a message fail until it's dead-lettered, redrive it back.
  var sqsResult = null;
  function sqsConsumer(c, q) {
    section(c, "Sample consumer");
    var names = q.queues.map(function (x) { return x.name; });
    var name = names.indexOf(sel.sqsQueue) >= 0 ? sel.sqsQueue : slug + "-changes";
    var queue = q.queues.filter(function (x) { return x.name === name; })[0];
    var isDlq = queue.kind === "dead-letter";
    var working = busy["sqs-consume"];
    c.appendChild(el("p", "ct-meta", "Works like a worker: receives messages, processes them and deletes them, so they're gone from the queue. " +
      "Fail one message receives the next message without deleting it, as a consumer that keeps crashing would: after 3 tries SQS moves it " +
      "to the dead-letter queue. Pick the dead-letter queue to read it, or move its messages back."));
    var row = el("div", "ct-controls");
    row.appendChild(choice("Queue", q.queues.map(function (x) { return { value: x.name, label: x.name + " (" + num(x.messages) + " waiting)" }; }),
      name, working, function (v) { sel.sqsQueue = v; save(); sqsResult = null; render(); }));
    c.appendChild(row);
    var actions = el("div", "ct-actions");
    function act(label, body, opts) {
      return button(working === label ? "Working…" : label, !!working, function () {
        busy["sqs-consume"] = label;
        render();
        request("POST", api + "/sqs/consume", Object.assign({ queue: name }, body)).then(function (r) { sqsResult = r; })
          .catch(function (e) { sqsResult = { error: e.message }; })
          .then(function () { delete busy["sqs-consume"]; load(); });
      }, opts);
    }
    actions.appendChild(act("Receive and delete 10", { max: 10 }));
    actions.appendChild(act("Receive and delete 100", { max: 100 }, { secondary: true }));
    if (!isDlq) actions.appendChild(act("Fail one message", { action: "fail" }, { secondary: true }));
    else actions.appendChild(act("Move messages back", { action: "redrive" }, { secondary: true }));
    c.appendChild(actions);
    if (!sqsResult || (sqsResult.queue && sqsResult.queue !== name)) return;
    var r = sqsResult, box = el("div", "ct-peek ct-consumed");
    var OPS = { r: "snapshot", c: "insert", u: "update", d: "delete" };
    if (r.error) box.appendChild(el("p", null, r.error));
    else if (r.action === "process") {
      box.appendChild(el("p", null, r.read ? "Received and deleted " + num(r.read) + " messages. " + num(r.waiting) + " still waiting." :
        "The queue is empty: nothing to receive."));
      var list = el("ul", "ct-consumed-tables");
      Object.keys(r.by_table).forEach(function (t) {
        var ops = r.by_table[t];
        list.appendChild(el("li", null, t + ": " + Object.keys(ops).map(function (o) { return num(ops[o]) + " " + (OPS[o] || o); }).join(", ")));
      });
      if (r.file_count) list.appendChild(el("li", null, num(r.file_count) + " S3 file events" + (r.files.length ? ", for example " +
        r.files.filter(function (f) { return f.key; }).slice(-3).map(function (f) { return f.key; }).join(", ") : "")));
      if (list.childNodes.length) box.appendChild(list);
    } else if (r.action === "fail") {
      box.appendChild(el("p", null, !r.failed ? "The queue is empty: nothing to fail." : r.moved
        ? "Received the message " + r.tries + " times without deleting it, so SQS moved it to " + r.dlq + " (" + num(r.dlq_waiting) + " waiting there)." +
          (+r.failed.receive_count > 1 ? " It had already been received " + (r.failed.receive_count - 1) + " time(s) before, so it needed fewer tries." : "")
        : "Received it " + r.tries + " times, but SQS hasn't moved it yet. Try again."));
    } else if (r.action === "redrive") {
      box.appendChild(el("p", null, r.status === "COMPLETED" ? "Moved the messages back to " + r.source + ". " + num(r.dlq_waiting) + " left in " + r.queue + "."
        : "Move task status: " + (r.status || "unknown") + "."));
    }
    var last = r.action === "fail" ? r.failed : r.last;
    if (last) {
      box.appendChild(el("p", "ct-meta", r.action === "fail" ? "The failed message:" : "Last message received:"));
      box.appendChild(el("pre", null, JSON.stringify(last, null, 2)));
    }
    c.appendChild(box);
  }

  function streamCard() {
    var S = state.streaming, st = S.stream, k = S.kafka, q = S.sqs;
    var job = jobsByKey.stream;
    var running = !!(job && job.status === "running");
    var streaming = running && /^(Stream at|Publish \d)/.test(job.label);
    var c = card("Real-time change stream", "AmazonMSK.svg", "Inserts, updates and deletes as they happen · to Kafka, SQS and Kinesis");
    c.classList.add("ct-wide");
    c.querySelector(".ct-head").appendChild(reportLink());
    var has = function (name) { return q.queues.some(function (x) { return x.name === name && x.exists; }); };
    var avail = { kafka: k.created, sqs: has(slug + "-changes"), sqs_fifo: has(slug + "-changes.fifo"), kinesis: !!(S.kinesis && S.kinesis.created) };
    var opts = Object.keys(S.destinations).map(function (d) {
      return { value: d, label: S.destinations[d], ok: !!avail[d], offTitle: d === "kafka" ? "Create the Kafka topics first"
        : d === "kinesis" ? "Create the Kinesis data stream first" : "Create the SQS queues first" };
    });
    var pick = function (list) { return list.filter(function (d) { return avail[d]; }); };

    var cols = el("div", "ct-s3");
    var left = el("div"), right = el("div");
    cols.appendChild(left);
    cols.appendChild(right);
    c.appendChild(cols);

    // Snapshot
    section(left, "1 · Snapshot (initial load)");
    var size = st.size || sel.streamSize;
    left.appendChild(choice("Data size", Object.keys(S.targets).map(function (s) {
      return { value: s, label: cap(s) + " (~" + num(S.targets[s]) + " records)" };
    }), size, !!st.snapshot || running, function (v) { sel.streamSize = v; save(); render(); }));
    var snapPicked = pick(sel.streamDests);
    var snapBtn;
    left.appendChild(checks("Publish to", opts, snapPicked, !!st.snapshot || running, function (v) {
      snapPicked = v;
      sel.streamDests = v;
      save();
      if (snapBtn) snapBtn.disabled = !v.length || running;
    }));
    var srow = el("div", "ct-actions");
    snapBtn = button(busy["stream-snapshot"] ? "Starting…" : st.snapshot ? "Snapshot published" : "Publish snapshot",
      !!st.snapshot || !snapPicked.length || running || busy["stream-snapshot"], function () {
        var dests = snapPicked.slice();
        run("stream-snapshot", cap(size) + " snapshot", function () {
          return request("POST", api + "/stream/snapshot", { size: size, destinations: dests });
        });
      }, { done: !!st.snapshot });
    srow.appendChild(snapBtn);
    if (st.snapshot) srow.appendChild(deleteButton(busy["stream-reset"] ? "Resetting…" : "Reset stream", running || busy["stream-reset"],
      "Empty every Kafka topic and SQS queue for this company, delete its S3 stream archive and its demo consumer groups, " +
      "and forget the snapshot and its changes? Topics and queues stay, so you can publish a new snapshot.", function () {
        run("stream-reset", "Reset stream", function () { return request("DELETE", api + "/stream"); });
      }));
    left.appendChild(srow);
    left.appendChild(el("p", "ct-meta", st.snapshot
      ? "Published " + st.snapshot.replace("T", " ").replace("Z", " UTC") + ": " + num(st.snapshot_rows) + " rows (op \"r\") to " +
        st.snapshot_destinations.map(function (d) { return S.destinations[d]; }).join(", ") + "."
      : "Every row of the starting data as a read event (op \"r\"), like the first snapshot of a CDC tool such as Debezium. " +
        "Consumers build their tables from it, then apply the changes."));

    // Stream
    section(right, "2 · Change stream");
    var streamPicked = pick(sel.streamDests);
    var startBtn;
    right.appendChild(checks("Send to", opts, streamPicked, !st.snapshot || running, function (v) {
      streamPicked = v;
      sel.streamDests = v;
      save();
      if (startBtn) startBtn.disabled = !v.length || running || !st.snapshot;
    }));
    var slider = rateSlider(sel.streamRate, S.rates, function (v) { sel.streamRate = v; save(); }, !st.snapshot || running);
    right.appendChild(slider.el);
    var A = S.archive;
    var canArchive = A.bucket_exists && k.created;
    var canSqsArchive = A.bucket_exists && A.sqs.queue_exists;
    var canKinesisArchive = A.bucket_exists && A.kinesis && A.kinesis.stream_exists;
    var sqsDest = /\.fifo$/.test(A.sqs.queue) ? "sqs_fifo" : "sqs";
    right.appendChild(checks("Archive to S3 every minute", [
      { value: "kafka", label: "Kafka → S3", ok: canArchive,
        offTitle: !A.bucket_exists ? "Create the S3 landing-zone bucket first" : "Create the Kafka topics first" },
      { value: "sqs", label: "SQS → S3 (" + A.sqs.queue.replace(slug + "-", "") + ")", ok: canSqsArchive,
        offTitle: !A.bucket_exists ? "Create the S3 landing-zone bucket first" : "Create the SQS queues first" },
      { value: "kinesis", label: "Kinesis → S3", ok: canKinesisArchive,
        offTitle: !A.bucket_exists ? "Create the S3 landing-zone bucket first" : "Create the Kinesis data stream first" }],
      [].concat(sel.streamArchive ? ["kafka"] : [], sel.streamSqsArchive ? ["sqs"] : [], sel.streamKinesisArchive ? ["kinesis"] : []),
      !st.snapshot || running, function (v) {
        sel.streamArchive = v.indexOf("kafka") >= 0;
        sel.streamSqsArchive = v.indexOf("sqs") >= 0;
        sel.streamKinesisArchive = v.indexOf("kinesis") >= 0;
        save();
      }));
    var crow = el("div", "ct-controls");
    crow.appendChild(choice("For", S.minutes.map(function (m) {
      return { value: m, label: m ? m + (m === 1 ? " minute" : " minutes") : "Until I stop it (max 24 h)" };
    }), sel.streamMinutes, !st.snapshot || running, function (v) { sel.streamMinutes = +v; save(); }));
    if (streaming) {
      crow.appendChild(button(busy["stream-stop"] ? "Stopping…" : "Stop stream", busy["stream-stop"], function () {
        run("stream-stop", "Stop stream", function () { return request("POST", api + "/stream/stop"); });
      }));
    } else {
      startBtn = button(busy["stream-start"] ? "Starting…" : "Start stream", !st.snapshot || !streamPicked.length || running || busy["stream-start"], function () {
        var rate = slider.value(), dests = streamPicked.slice(), minutes = sel.streamMinutes;
        var archive = !!sel.streamArchive && canArchive && dests.indexOf("kafka") >= 0;
        var sqsArchive = !!sel.streamSqsArchive && canSqsArchive && dests.indexOf(sqsDest) >= 0;
        var kinesisArchive = !!sel.streamKinesisArchive && canKinesisArchive && dests.indexOf("kinesis") >= 0;
        sel.streamRate = rate;
        save();
        run("stream-start", "Stream at " + num(rate) + "/s", function () {
          return request("POST", api + "/stream/start", { rate: rate, minutes: minutes, destinations: dests, archive: archive,
            sqs_archive: sqsArchive, kinesis_archive: kinesisArchive });
        });
      });
      crow.appendChild(startBtn);
    }
    right.appendChild(crow);

    // Publish an exact number of changes, at the rate above, then stop.
    var counter = rateSlider(sel.streamCount, S.counts, function (v) { sel.streamCount = v; save(); }, !st.snapshot || running,
      "Or publish an exact number of changes", "");
    right.appendChild(counter.el);
    var nrow = el("div", "ct-actions");
    var countLabel = function (n) { return "Publish " + num(n) + (n === 1 ? " change" : " changes"); };
    var countBtn = button(busy["stream-count"] ? "Starting…" : countLabel(counter.value()),
      !st.snapshot || !streamPicked.length || running || busy["stream-count"], function () {
        var n = counter.value(), rate = slider.value(), dests = streamPicked.slice();
        var archive = !!sel.streamArchive && canArchive && dests.indexOf("kafka") >= 0;
        var sqsArchive = !!sel.streamSqsArchive && canSqsArchive && dests.indexOf(sqsDest) >= 0;
        var kinesisArchive = !!sel.streamKinesisArchive && canKinesisArchive && dests.indexOf("kinesis") >= 0;
        sel.streamRate = rate;
        sel.streamCount = n;
        save();
        run("stream-count", countLabel(n), function () {
          return request("POST", api + "/stream/start", { rate: rate, minutes: 0, events: n, destinations: dests, archive: archive,
            sqs_archive: sqsArchive, kinesis_archive: kinesisArchive });
        });
      });
    counter.el.querySelector("input").onvalue = function (n) { if (!busy["stream-count"]) countBtn.textContent = countLabel(n); };
    nrow.appendChild(countBtn);
    right.appendChild(nrow);
    right.appendChild(el("p", "ct-meta", "Sends exactly that many change events to every ticked destination, at the rate above, so " +
      "each queue gets exactly that many more messages. Changes are made in micro-batches; the rest of the last one is held back " +
      "and sent first next time, so the order stays safe." + (st.pending ? " Held back now: " + num(st.pending) + "." : "")));
    var p = progress("stream");
    if (p) c.insertBefore(p, cols);
    right.appendChild(el("p", "ct-meta", st.snapshot
      ? "About 70% inserts, 20% updates and 10% deletes, dated today. Each micro-batch (2 seconds of events, at least 50) is sent in a safe " +
        "order: inserts parent-first, then updates, then deletes child-first. Stopping finishes the current micro-batch. Kafka and the " +
        "Standard queue keep up with 1,000/s; Floci's FIFO queue slows as messages pass through it, so with FIFO ticked use about 200/s " +
        "(Reset stream restores its speed)."
      : "Publish the snapshot first."));
    var runs = st.runs || [];
    var hist = el("div", "ct-history");
    if (st.totals && st.totals.events) hist.appendChild(el("p", "ct-meta", num(st.totals.events) + " change events so far: +" +
      num(st.totals.inserts) + " inserted · " + num(st.totals.updates) + " updated · " + num(st.totals.deletes) + " deleted."));
    if (runs.length) {
      var ul = el("ul", "ct-batches");
      runs.slice().reverse().forEach(function (r) {
        var li = el("li");
        li.appendChild(el("b", null, r.started.slice(11, 16) + " UTC"));
        li.appendChild(el("span", "ct-chip", num(r.rate) + "/s"));
        li.appendChild(el("span", "ct-meta", num(r.events) + " events in " + num(Math.round(r.seconds)) + " s (" + r.actual_rate + "/s)" +
          (r.requested ? " (" + num(r.requested) + " requested)" : "") + (r.stopped ? ", stopped" : "")));
        li.appendChild(el("span", "ct-meta", "+" + num(r.inserts) + " · ~" + num(r.updates) + " · −" + num(r.deletes)));
        li.appendChild(el("span", "ct-meta", r.destinations.map(function (d) { return S.destinations[d]; }).join(", ")));
        ul.appendChild(li);
      });
      hist.appendChild(ul);
    } else if (st.snapshot) hist.appendChild(el("p", "ct-meta", streaming ? "This run appears here when it finishes." : "No stream runs yet."));
    right.appendChild(hist);
    archiveSection(c, A, k, running);
    reportSection(c);

    c.appendChild(el("p", "ct-meta", "Every message is a Debezium-style change event: {op, before, after, ts_ms, source}. op is r (snapshot), " +
      "c (insert), u (update) or d (delete); columns are snake_case like the RDS tables. Updates carry only after; deletes carry the " +
      "deleted row in before. Kafka: topic <company>.<schema>.<table>, key = the primary key, so a row's changes stay in order on one " +
      "partition; master tables are compacted and each delete is followed by a tombstone (null value). SQS: the Standard queue and " +
      "the FIFO queue get the same events; FIFO groups messages per row (<table>:<id>)."));
    return c;
  }

  // Kafka -> S3 archive, like the Kafka Connect S3 sink or Amazon Data Firehose.
  function archiveSection(c, A, k, streamRunning) {
    var box = el("div", "ct-archive");
    section(box, "3 · Archive to S3");
    var job = jobsByKey.archive;
    var archiving = !!(job && job.status === "running");
    var LABEL = { json: "JSON Lines", csv: "CSV", parquet: "Parquet" };
    box.appendChild(el("p", "ct-meta", "Copies the change events into s3://" + A.bucket + "/, from Kafka, an SQS queue or Kinesis, in the " +
      "ticked formats. JSON Lines keeps each event exactly as sent. CSV and Parquet hold one row per event: the row's columns (the deleted " +
      "row's values for a delete) plus change_type, change_ts, batch_id and seq, like the S3 delta files. Files are split by table, date " +
      "and hour, and new files send an S3 event to the landing-events queue."));
    if (A.error) box.appendChild(el("p", "ct-meta", A.error));
    var saving = busy["archive-formats"];
    box.appendChild(checks("Formats", A.all_formats.map(function (f) { return { value: f, label: LABEL[f] || f, ok: true }; }),
      A.formats, archiving || saving, function (v) {
        if (!v.length) { note("Pick at least one archive format.", "err"); render(); return; }
        busy["archive-formats"] = true;
        request("PUT", api + "/stream/archive/settings", { formats: v })
          .then(function () { note("Archive formats: " + v.map(function (f) { return LABEL[f]; }).join(", ") +
            ". They apply to events archived from now on; delete the archive to rewrite earlier events in them.", "ok"); })
          .catch(function (e) { note("Archive formats: " + e.message, "err"); })
          .then(function () { delete busy["archive-formats"]; load(); });
      }));
    box.appendChild(el("h4", "ct-subhead", "From Kafka"));
    box.appendChild(el("p", "ct-meta", "Like the Kafka Connect S3 sink: s3://" + A.bucket + "/" + A.prefix +
      "<format>/<table>/date=…/hour=…/<table>+<partition>+<first offset>.<ext>. It's a Kafka consumer (group " + A.group +
      ") that commits after the files are written, so each run carries on where the last one stopped. Kafka keeps the messages, so " +
      "the archive can be deleted and rebuilt. Tombstones are skipped."));
    var parts = A.all_formats.filter(function (f) { return A.by_format[f]; }).map(function (f) {
      return LABEL[f] + " " + num(A.by_format[f].files) + " files (" + bytes(A.by_format[f].bytes) + ")";
    });
    var status = !A.bucket_exists ? "Create the S3 landing-zone bucket first (S3 card below)."
      : !k.created ? "Create the Kafka topics first."
      : (A.files ? num(A.records) + " events archived: " + parts.join(" · ") + "." : "Nothing archived yet.") +
        (A.lag != null ? " " + num(A.lag) + " Kafka messages not archived yet." : "");
    box.appendChild(statusRow(A.files > 0 && A.lag === 0, status));
    var row = el("div", "ct-actions");
    row.appendChild(button(busy["archive"] ? "Starting…" : archiving ? "Working…" : "Archive now",
      !A.bucket_exists || !k.created || !A.lag || archiving || busy["archive"], function () {
        run("archive", "Archive Kafka to S3", function () { return request("POST", api + "/stream/archive"); });
      }));
    if (A.files) row.appendChild(deleteButton(busy["archive-delete"] ? "Deleting…" : "Delete archive", archiving || busy["archive-delete"],
      "Delete all " + num(A.files) + " archive files in s3://" + A.bucket + "/" + A.prefix + " and start the archive again from the " +
      "oldest message still in Kafka? Use this to rewrite everything in newly picked formats.", function () {
        run("archive-delete", "Delete S3 stream archive", function () { return request("DELETE", api + "/stream/archive"); });
      }));
    if (A.files) row.appendChild(link("Download archive", api + "/stream/archive/download?source=kafka", false, false, "ct-link"));
    box.appendChild(row);
    var p = progress("archive");
    if (p) box.appendChild(p);
    if (A.runs && A.runs.length) {
      var ul = el("ul", "ct-batches");
      A.runs.slice().reverse().forEach(function (r) {
        var li = el("li");
        li.appendChild(el("b", null, r.at.slice(11, 16) + " UTC"));
        li.appendChild(el("span", "ct-meta", num(r.records) + " events → " + num(r.files) + " files (" + bytes(r.bytes) + ")" + (r.formats ? ", " + r.formats.join(", ") : "") + " in " + r.seconds + " s" +
          (r.tombstones_skipped ? ", " + num(r.tombstones_skipped) + " tombstones skipped" : "")));
        ul.appendChild(li);
      });
      box.appendChild(ul);
    }
    sqsArchive(box, A, LABEL);
    if (A.kinesis) kinesisArchive(box, A, LABEL);
    c.appendChild(box);
  }

  // SQS -> S3 archive: receive, write files, delete (like an SQS-triggered Lambda). It empties the queue.
  function sqsArchive(box, A, LABEL) {
    var Q = A.sqs;
    var job = jobsByKey.sqsarchive;
    var working = !!(job && job.status === "running");
    box.appendChild(el("h4", "ct-subhead", "From SQS"));
    box.appendChild(el("p", "ct-meta", "Like an SQS-triggered Lambda that writes to S3: receives the queue's messages, writes them to s3://" +
      A.bucket + "/" + Q.prefix + "<queue>/<format>/<table>/date=…/hour=…/ (sorted by seq), then deletes them from the queue. Unlike the " +
      "Kafka archive, this empties the queue: archived messages are gone from SQS and can't be archived again. Messages that aren't change " +
      "events stay in the queue (after 3 tries they move to the dead-letter queue)."));
    var row = el("div", "ct-controls");
    row.appendChild(choice("Queue", Q.queues.map(function (q) { return { value: q, label: q + (/\.fifo$/.test(q) ? " (FIFO)" : " (Standard)") }; }),
      Q.queue, working || busy["sqs-archive-queue"], function (v) {
        busy["sqs-archive-queue"] = true;
        request("PUT", api + "/stream/archive/settings", { sqs_queue: v })
          .catch(function (e) { note("SQS archive queue: " + e.message, "err"); })
          .then(function () { delete busy["sqs-archive-queue"]; load(); });
      }));
    box.appendChild(row);
    var parts = [];
    Object.keys(Q.by_queue).forEach(function (q) {
      Object.keys(Q.by_queue[q]).forEach(function (f) {
        parts.push(q.replace(slug + "-", "") + " " + (LABEL[f] || f) + " " + num(Q.by_queue[q][f].files) + " files (" + bytes(Q.by_queue[q][f].bytes) + ")");
      });
    });
    var status = !A.bucket_exists ? "Create the S3 landing-zone bucket first (S3 card below)."
      : !Q.queue_exists ? "Create the SQS queues first."
      : (Q.files ? num(Q.records) + " messages archived: " + parts.join(" · ") + "." : "Nothing archived from SQS yet.") +
        " " + num(Q.waiting) + " messages waiting in " + Q.queue + ".";
    box.appendChild(statusRow(Q.files > 0 && Q.waiting === 0, status));
    var actions = el("div", "ct-actions");
    actions.appendChild(button(busy["sqs-archive"] ? "Starting…" : working ? "Working…" : "Archive queue now",
      !A.bucket_exists || !Q.queue_exists || !Q.waiting || working || busy["sqs-archive"], function () {
        if (!window.confirm("Archive the " + num(Q.waiting) + " messages in " + Q.queue + " to S3? They're deleted from the queue " +
          "once written, so other consumers won't get them.")) return;
        run("sqs-archive", "Archive SQS to S3", function () { return request("POST", api + "/stream/sqs-archive"); });
      }));
    if (Q.files) actions.appendChild(deleteButton(busy["sqs-archive-delete"] ? "Deleting…" : "Delete SQS archive", working || busy["sqs-archive-delete"],
      "Delete all " + num(Q.files) + " files in s3://" + A.bucket + "/" + Q.prefix + "? The archived messages were already deleted from " +
      "SQS, so they can't be archived again.", function () {
        run("sqs-archive-delete", "Delete SQS archive", function () { return request("DELETE", api + "/stream/sqs-archive"); });
      }));
    if (Q.files) actions.appendChild(link("Download SQS archive", api + "/stream/archive/download?source=sqs", false, false, "ct-link"));
    box.appendChild(actions);
    var p = progress("sqsarchive");
    if (p) box.appendChild(p);
    if (Q.runs && Q.runs.length) {
      var ul = el("ul", "ct-batches");
      Q.runs.slice().reverse().forEach(function (r) {
        var li = el("li");
        li.appendChild(el("b", null, r.at.slice(11, 16) + " UTC"));
        li.appendChild(el("span", "ct-chip", r.queue.replace(slug + "-", "")));
        li.appendChild(el("span", "ct-meta", num(r.records) + " messages → " + num(r.files) + " files (" + bytes(r.bytes) + "), " +
          r.formats.join(", ") + " in " + r.seconds + " s" + (r.left_in_queue ? ", " + num(r.left_in_queue) + " left in the queue" : "")));
        ul.appendChild(li);
      });
      box.appendChild(ul);
    }
  }

  function shardName(id) { return "shard " + Number(String(id).replace("shardId-", "")); }

  // Amazon Kinesis Data Streams: one stream per company, shards, partition key <table>:<id>.
  var kinesisResult = null;
  function kinesisCard() {
    var K = state.streaming.kinesis;
    var c = card("Amazon Kinesis Data Streams", "AmazonKinesis.svg", "Stream " + K.name + " · shards · partition key " + K.partition_key);
    var text = K.error ? K.error : K.created ? "Data stream active: " + K.shards.length + " shards, " + (K.retention_hours / 24) + "-day retention"
      : K.exists ? "Stream is " + String(K.status).toLowerCase() + "…" : "Not created yet.";
    c.appendChild(statusRow(K.created, text));
    var row = el("div", "ct-actions");
    row.appendChild(button(busy.kinesis ? "Creating…" : K.created ? "Data stream created" : "Create data stream",
      K.exists || busy.kinesis, function () { run("kinesis", "Create Kinesis data stream", function () { return request("POST", api + "/kinesis"); }); },
      { done: K.created }));
    c.appendChild(row);
    if (K.created) {
      var ul = el("ul", "ct-qlist");
      var li = el("li", "ok");
      var body = el("div", "ct-fbody");
      body.appendChild(el("b", null, K.name));
      var meta = el("span", "ct-meta", K.mode + " · " + K.shards.map(shardName).join(", ") + " · ");
      meta.appendChild(countSpan("kinesis:records", num(K.records) + " records written"));
      body.appendChild(meta);
      li.appendChild(body);
      li.appendChild(peekButton("kinesis", api + "/kinesis/peek"));
      ul.appendChild(li);
      var p = peekPanel("kinesis", "Each shows its shard, sequence number and partition key, and the change event.");
      if (p) ul.appendChild(p);
      c.appendChild(ul);
      c.appendChild(el("p", "ct-meta", "Like Kafka, Kinesis keeps records (for " + (K.retention_hours / 24) + " days) and any number of consumers can read " +
        "them. Each record's partition key (<table>:<id>) picks its shard, so a row's changes stay in order. A shard is like a Kafka partition, " +
        "and a sequence number like an offset. From your machine: endpoint http://localhost:4566, stream " + K.name + "."));
      kinesisConsumer(c, K);
    }
    return c;
  }

  // KCL-style sample consumer: checkpoints per shard in a DynamoDB lease table.
  function kinesisConsumer(c, K) {
    section(c, "Sample consumer");
    c.appendChild(el("p", "ct-meta", "Works like the Kinesis Client Library (KCL): reads each shard after its checkpoint, then saves the new checkpoint " +
      "(the last sequence number processed) in a DynamoDB lease table, " + K.lease_table + ", one item per shard. Click again to carry on from there."));
    var row = el("div", "ct-actions");
    [100, 1000].forEach(function (n) {
      row.appendChild(button(busy["kconsume-" + n] ? "Reading…" : "Read next " + num(n), busy["kconsume-100"] || busy["kconsume-1000"], function () {
        busy["kconsume-" + n] = true;
        render();
        request("POST", api + "/kinesis/consume", { max: n }).then(function (r) { kinesisResult = r; })
          .catch(function (e) { kinesisResult = { error: e.message }; })
          .then(function () { delete busy["kconsume-" + n]; load(); });
      }, { secondary: n !== 100 }));
    });
    row.appendChild(deleteButton(busy["kconsume-reset"] ? "Resetting…" : "Reset checkpoints", busy["kconsume-reset"],
      "Delete the lease table " + K.lease_table + ", so the sample consumer starts again from the oldest record in the stream?", function () {
        busy["kconsume-reset"] = true;
        render();
        request("DELETE", api + "/kinesis/consume").then(function () { kinesisResult = null; note("Kinesis checkpoints reset: the sample consumer starts from the oldest record again.", "ok"); })
          .catch(function (e) { note("Reset checkpoints: " + e.message, "err"); })
          .then(function () { delete busy["kconsume-reset"]; load(); });
      }));
    c.appendChild(row);
    var r = kinesisResult;
    if (!r) return;
    var box = el("div", "ct-peek ct-consumed");
    if (r.error) { box.appendChild(el("p", null, r.error)); c.appendChild(box); return; }
    var OPS = { r: "snapshot", c: "insert", u: "update", d: "delete" };
    box.appendChild(el("p", null, r.read ? "Read " + num(r.read) + " records. " + num(r.left) + " left to read." :
      "Nothing new to read: every shard's checkpoint is at the end. Start a stream, then read again."));
    if (r.read) {
      var list = el("ul", "ct-consumed-tables");
      Object.keys(r.by_table).forEach(function (t) {
        var ops = r.by_table[t];
        list.appendChild(el("li", null, t + ": " + Object.keys(ops).map(function (o) { return num(ops[o]) + " " + (OPS[o] || o); }).join(", ")));
      });
      box.appendChild(list);
    }
    var tbl = el("table", "ct-offsets");
    var head = el("tr");
    ["Shard", "Read", "Checkpoint (sequence number)", "Left", "Behind"].forEach(function (h) { head.appendChild(el("th", null, h)); });
    tbl.appendChild(head);
    r.shards.forEach(function (x) {
      var tr = el("tr", x.left ? "" : "done");
      [shardName(x.shard), num(x.read), x.checkpoint || "(none yet)", num(x.left), x.millis_behind ? num(x.millis_behind) + " ms" : "—"]
        .forEach(function (v) { tr.appendChild(el("td", null, String(v))); });
      tbl.appendChild(tr);
    });
    var wrap = el("div", "ct-table-wrap");
    wrap.appendChild(tbl);
    box.appendChild(wrap);
    if (r.last) {
      box.appendChild(el("p", "ct-meta", "Last record read:"));
      box.appendChild(el("pre", null, JSON.stringify(r.last, null, 2)));
    }
    c.appendChild(box);
  }

  // Kinesis -> S3 archive, like Amazon Data Firehose.
  function kinesisArchive(box, A, LABEL) {
    var Kn = A.kinesis;
    var job = jobsByKey.kinesisarchive;
    var working = !!(job && job.status === "running");
    box.appendChild(el("h4", "ct-subhead", "From Kinesis"));
    box.appendChild(el("p", "ct-meta", "Like Amazon Data Firehose: reads each shard after its archive checkpoint and writes s3://" + A.bucket + "/" +
      Kn.prefix + "<format>/<table>/date=…/hour=…/<table>+<shard>+<first sequence number>.<ext>. The checkpoints are saved only after the " +
      "files are in S3. Kinesis keeps the records, so the archive can be deleted and rebuilt while they're still in the stream."));
    var parts = A.all_formats.filter(function (f) { return Kn.by_format[f]; }).map(function (f) {
      return LABEL[f] + " " + num(Kn.by_format[f].files) + " files (" + bytes(Kn.by_format[f].bytes) + ")";
    });
    var status = !A.bucket_exists ? "Create the S3 landing-zone bucket first (S3 card below)."
      : !Kn.stream_exists ? "Create the Kinesis data stream first."
      : (Kn.files ? num(Kn.records) + " records archived: " + parts.join(" · ") + "." : "Nothing archived from Kinesis yet.") +
        (Kn.lag != null ? " " + num(Kn.lag) + " records not archived yet." : "");
    box.appendChild(statusRow(Kn.files > 0 && Kn.lag === 0, status));
    var row = el("div", "ct-actions");
    row.appendChild(button(busy["kinesis-archive"] ? "Starting…" : working ? "Working…" : "Archive stream now",
      !A.bucket_exists || !Kn.stream_exists || !Kn.lag || working || busy["kinesis-archive"], function () {
        run("kinesis-archive", "Archive Kinesis to S3", function () { return request("POST", api + "/stream/kinesis-archive"); });
      }));
    if (Kn.files) row.appendChild(deleteButton(busy["kinesis-archive-delete"] ? "Deleting…" : "Delete Kinesis archive", working || busy["kinesis-archive-delete"],
      "Delete all " + num(Kn.files) + " files in s3://" + A.bucket + "/" + Kn.prefix + " and its checkpoints, so the next run archives every " +
      "record still in the stream again?", function () {
        run("kinesis-archive-delete", "Delete Kinesis archive", function () { return request("DELETE", api + "/stream/kinesis-archive"); });
      }));
    if (Kn.files) row.appendChild(link("Download Kinesis archive", api + "/stream/archive/download?source=kinesis", false, false, "ct-link"));
    box.appendChild(row);
    var p = progress("kinesisarchive");
    if (p) box.appendChild(p);
    if (Kn.runs && Kn.runs.length) {
      var ul = el("ul", "ct-batches");
      Kn.runs.slice().reverse().forEach(function (r) {
        var li = el("li");
        li.appendChild(el("b", null, r.at.slice(11, 16) + " UTC"));
        li.appendChild(el("span", "ct-meta", num(r.records) + " records → " + num(r.files) + " files (" + bytes(r.bytes) + "), " +
          r.formats.join(", ") + " in " + r.seconds + " s"));
        ul.appendChild(li);
      });
      box.appendChild(ul);
    }
  }

  // ---------- stream report: runs clients/stream_report.py in the API container ----------
  var report = null;

  function fetchReport(scroll) {
    return request("GET", api + "/stream/report").then(function (r) {
      report = r && r.ran ? r : null;
      render();
      if (scroll) {
        var box = document.getElementById("ct-stream-report");
        if (box) box.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    }).catch(function () {});
  }

  function reportRunning() { var j = jobsByKey.report; return !!(busy.report || (j && j.status === "running")); }

  function runReport() {
    if (reportRunning()) return;
    run("report", "Stream report", function () { return request("POST", api + "/stream/report"); });
  }

  function reportLink() {
    var a = el("a", "ct-link", reportRunning() ? "Stream report running…" : "Run stream report");
    a.href = "#ct-stream-report";
    a.addEventListener("click", function (e) {
      e.preventDefault();
      runReport();
      var box = document.getElementById("ct-stream-report");
      if (box) box.scrollIntoView({ behavior: "smooth", block: "start" });
    });
    return a;
  }

  var OP_NAMES = ["snapshot", "insert", "update", "delete"];

  function grid(headers, rows) {
    var wrap = el("div", "ct-report-table");
    var t = el("table", "ct-offsets");
    var h = el("tr");
    headers.forEach(function (x) { h.appendChild(el("th", null, x)); });
    t.appendChild(h);
    rows.forEach(function (r) {
      var tr = el("tr", r.total ? "ct-total" : null);
      r.cells.forEach(function (x) { tr.appendChild(el("td", null, typeof x === "number" ? num(x) : x)); });
      t.appendChild(tr);
    });
    wrap.appendChild(t);
    return wrap;
  }

  function opCells(ops) { return OP_NAMES.map(function (n) { return ops ? ops[n] : "—"; }); }
  function sumOps(list) {
    var t = { snapshot: 0, insert: 0, update: 0, delete: 0 };
    list.forEach(function (o) { if (o) OP_NAMES.forEach(function (n) { t[n] += o[n]; }); });
    return t;
  }

  function newestList(items, where) {
    if (!items.length) return null;
    var ul = el("ul", "ct-report-newest");
    items.forEach(function (n) { ul.appendChild(el("li", null, where(n) + " · " + n.text)); });
    return ul;
  }

  function reportBody(r) {
    var body = el("div", "ct-report-body");
    // Kafka
    var k = r.kafka || {};
    var kb = el("div", "ct-report-part");
    kb.appendChild(el("h4", null, "Kafka (Amazon MSK)"));
    var kc = k.companies && k.companies[slug];
    if (k.error) kb.appendChild(el("p", "ct-meta", k.error));
    else if (!kc) kb.appendChild(el("p", "ct-meta", "No topics for this company yet."));
    else {
      kb.appendChild(el("p", "ct-meta", num(kc.topics.length) + " topics · " + num(kc.messages) + " messages · cluster " + k.cluster +
        ". Each delete is followed by a tombstone, so Kafka holds more messages than SQS or Kinesis."));
      var rows = kc.topics.map(function (t) {
        return { cells: [t.topic, t.messages].concat(opCells(t.ops), [t.tombstones,
          Object.keys(t.partitions).map(function (p) { return "p" + p + ": " + num(t.partitions[p]); }).join("  ")]) };
      });
      rows.push({ total: true, cells: ["Total", kc.messages].concat(opCells(sumOps(kc.topics.map(function (t) { return t.ops; }))),
        [kc.topics.reduce(function (a, t) { return a + (t.tombstones || 0); }, 0), ""]) });
      kb.appendChild(grid(["Topic", "Messages", "Snapshot", "Insert", "Update", "Delete", "Tombstone", "Per partition"], rows));
      var newest = [];
      kc.topics.forEach(function (t) { t.newest.forEach(function (n) { newest.push({ text: n.text, where: t.table + " p" + n.partition + " offset " + n.offset }); }); });
      var nl = newestList(newest, function (n) { return n.where; });
      if (nl) { kb.appendChild(el("p", "ct-meta", "Newest messages per topic:")); kb.appendChild(nl); }
    }
    body.appendChild(kb);
    // SQS
    var sb = el("div", "ct-report-part");
    sb.appendChild(el("h4", null, "Amazon SQS"));
    var sq = r.sqs || {};
    if (sq.error) sb.appendChild(el("p", "ct-meta", sq.error));
    else if (!sq[slug]) sb.appendChild(el("p", "ct-meta", "No queues for this company yet."));
    else {
      sb.appendChild(el("p", "ct-meta", "Counts only: SQS has no read-only receive, because receiving a message counts as a delivery try."));
      sb.appendChild(grid(["Queue", "Type", "Waiting", "In flight", "Delayed"], sq[slug].map(function (q) {
        return { cells: [q.queue, q.type, q.waiting, q.in_flight, q.delayed] };
      })));
    }
    body.appendChild(sb);
    // Kinesis
    var nb = el("div", "ct-report-part");
    nb.appendChild(el("h4", null, "Amazon Kinesis Data Streams"));
    var ks = r.kinesis;
    if (ks && ks.error) nb.appendChild(el("p", "ct-meta", ks.error));
    else if (!ks || !ks.length) nb.appendChild(el("p", "ct-meta", "No data stream for this company yet."));
    else ks.forEach(function (s) {
      nb.appendChild(el("p", "ct-meta", s.stream + " · " + s.status + " · " + s.shards.length + " shards · " + num(s.records) +
        " records · kept " + s.retention_hours + " hours"));
      nb.appendChild(grid(["Shard", "Records", "Snapshot", "Insert", "Update", "Delete"], s.shards.map(function (x) {
        return { cells: [shardName(x.shard), x.records].concat(opCells(x.ops)) };
      }).concat([{ total: true, cells: ["Total", s.records].concat(opCells(s.ops)) }])));
      var tables = Object.keys(s.tables);
      if (tables.length) nb.appendChild(grid(["Table", "Records", "Snapshot", "Insert", "Update", "Delete"], tables.map(function (t) {
        return { cells: [t, s.tables[t].records].concat(opCells(s.tables[t].ops)) };
      })));
      var nl = newestList(s.newest, function (n) { return shardName(n.shard) + " seq …" + n.sequence.slice(-8); });
      if (nl) { nb.appendChild(el("p", "ct-meta", "Newest records:")); nb.appendChild(nl); }
    });
    body.appendChild(nb);
    return body;
  }

  function reportSection(c) {
    var box = el("div", "ct-archive ct-report");
    box.id = "ct-stream-report";
    section(box, "4 · Stream report");
    box.appendChild(el("p", "ct-meta", "Runs the client program clients/stream_report.py in the background: it reads every Kafka topic " +
      "and the Kinesis stream from the start, and counts the SQS queues. It changes nothing: no consumer group, no checkpoint, " +
      "and no SQS message is received. The same script runs from your machine: python clients/stream_report.py " + slug + "."));
    var row = el("div", "ct-actions");
    var going = reportRunning();
    row.appendChild(button(going ? "Running…" : report ? "Run stream report again" : "Run stream report", going, runReport, { secondary: !!report }));
    if (report) row.appendChild(el("span", "ct-meta", "Last run " + report.ran.slice(0, 16).replace("T", " ") + " UTC, took " + report.seconds + " s"));
    box.appendChild(row);
    var p = progress("report");
    if (p) box.appendChild(p);
    if (report) box.appendChild(reportBody(report));
    c.appendChild(box);
  }

  root.appendChild(el("p", "ct-loading", "Loading status…"));
  load();
  fetchReport(false);
})();
