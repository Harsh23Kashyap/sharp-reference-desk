(() => {
  const byId = (id) => document.getElementById(id);
  const text = (value) =>
    String(value).replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    );
  const fixed = (value, places = 1) => Number(value).toFixed(places);
  const signed = (value) => (value >= 0 ? "+" : "−") + fixed(Math.abs(value));
  const state = {
    id: null,
    reference: "all",
    method: "exact",
    budget: "1024",
    seed: 0,
    search: "",
  };
  let data,
    animations = [],
    motionPaused = false,
    sceneVisible = true,
    observer;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");

  function updateMotion() {
    const pause =
      motionPaused || reduced.matches || document.hidden || !sceneVisible;
    animations.forEach((a) => {
      if (pause && a.playState === "running") a.pause();
      else if (!pause && a.playState === "paused") a.play();
    });
    const button = byId("motion");
    if (button) {
      button.textContent = reduced.matches
        ? "Reduced motion"
        : motionPaused
          ? "Resume motion"
          : "Pause motion";
      button.setAttribute(
        "aria-pressed",
        String(motionPaused || reduced.matches),
      );
    }
  }
  function replay() {
    animations.forEach((a) => a.cancel());
    animations = [];
    if (reduced.matches) return;
    document.querySelectorAll(".scene .motion-step").forEach((node, index) => {
      animations.push(
        node.animate(
          [
            { opacity: 0.2, transform: "translateX(16px)" },
            { opacity: 1, transform: "translateX(0)" },
          ],
          {
            duration: 650,
            delay: index * 450,
            easing: "cubic-bezier(.22,.68,0,1)",
            fill: "backwards",
          },
        ),
      );
    });
    updateMotion();
  }
  function bindVisibility() {
    observer?.disconnect();
    const scene = document.querySelector(".instrument");
    if (!scene) return;
    observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          sceneVisible = entry.isIntersecting;
          updateMotion();
        }
      },
      { threshold: 0.05 },
    );
    observer.observe(scene);
  }
  const leader = (phi) =>
    phi
      .map((v, i) => [Math.round(Math.abs(v) * 1e9) / 1e9, i])
      .sort((a, b) => b[0] - a[0] || a[1] - b[1])[0][1];
  function current() {
    return data.cases.find((c) => c.id === state.id);
  }
  function explanation(c) {
    if (state.reference !== "all") {
      const ref = c.references[state.reference];
      return {
        phi: ref.phi,
        values: ref.coalition_values,
        count: ref.ids.length,
        ranges: null,
        l2: 0,
      };
    }
    if (state.method === "exact")
      return {
        phi: c.exact,
        values: c.values,
        count: 188,
        ranges: null,
        l2: 0,
      };
    const runs = c.runs[state.method][state.budget];
    return {
      ...runs[state.seed],
      values: c.values,
      count: 188,
      ranges: data.features.map((_, j) => [
        Math.min(...runs.map((r) => r.phi[j])),
        Math.max(...runs.map((r) => r.phi[j])),
      ]),
      frequency: runs.filter((r) => leader(r.phi) === leader(c.exact)).length,
    };
  }
  function listCases() {
    const rows = data.cases.filter((c) =>
      c.institution
        .toLocaleLowerCase()
        .includes(state.search.toLocaleLowerCase()),
    );
    byId("case-count").textContent = `${rows.length} of 48 cases`;
    byId("empty").hidden = rows.length > 0;
    byId("case-list").innerHTML = rows
      .map(
        (c) =>
          `<li><button data-case="${c.id}" aria-current="${c.id === state.id}"><span>${c.rank}</span><strong>${text(c.institution)}</strong></button></li>`,
      )
      .join("");
  }
  function render(announce = false) {
    const c = current(),
      exp = explanation(c);
    byId("case-title").textContent = c.institution;
    byId("rank-label").textContent =
      `Historical scorer rank ${c.rank} of 189 · held fixed`;
    document
      .querySelectorAll("[data-reference]")
      .forEach((b) =>
        b.setAttribute(
          "aria-pressed",
          String(b.dataset.reference === state.reference),
        ),
      );
    document.querySelectorAll("[data-method]").forEach((b) => {
      b.setAttribute("aria-pressed", String(b.dataset.method === state.method));
      b.disabled = state.reference !== "all" && b.dataset.method !== "exact";
    });
    byId("reference-note").textContent =
      `${exp.count} reference departments; the ranking universe remains all 189. Upper/lower halves use the frozen example scorer, not a measure of institutional quality.`;
    byId("sampling-scope").textContent =
      state.reference === "all"
        ? "Exact uses all 188 other departments. Sampled methods show real saved runs against this same reference."
        : "This reference question was measured exactly. Sampled comparisons were run only for all other departments.";
    byId("sample-controls").hidden = state.method === "exact";
    document
      .querySelectorAll("[data-budget]")
      .forEach((b) =>
        b.setAttribute(
          "aria-pressed",
          String(b.dataset.budget === state.budget),
        ),
      );
    byId("seed-buttons").innerHTML = Array.from(
      { length: 20 },
      (_, seed) =>
        `<button data-seed="${seed}" aria-label="Measured seed ${seed}" aria-pressed="${seed === state.seed}">${seed}</button>`,
    ).join("");
    byId("seed-readout").textContent = `${state.seed} / 19 · 20 fixed runs`;
    const cumulative = [exp.values[15]];
    exp.phi.forEach((v) => cumulative.push(cumulative.at(-1) - v));
    const extents = [...cumulative];
    if (exp.ranges) {
      exp.ranges.forEach((range, j) => {
        extents.push(cumulative[j] - range[0], cumulative[j] - range[1]);
      });
    }
    const low = Math.min(0, ...extents) - 4,
      high = Math.max(189, ...extents) + 4;
    const scale = (v) => ((v - low) / (high - low)) * 380;
    const ruler = `<div class="waterfall-axis"><span>Lower rank is better</span><div><span style="left:${(scale(0) / 380) * 100}%">0</span><span style="left:${(scale(95) / 380) * 100}%">95</span><span style="left:${(scale(189) / 380) * 100}%">189</span></div><span>Rank units</span></div>`;
    byId("waterfall-plot").innerHTML =
      ruler +
      data.features
        .map((name, j) => {
          const a = scale(cumulative[j]),
            b = scale(cumulative[j + 1]);
          let range = "";
          if (exp.ranges) {
            const first = scale(cumulative[j] - exp.ranges[j][1]),
              last = scale(cumulative[j] - exp.ranges[j][0]);
            range = `<path class="range" d="M${first} 29H${last}M${first} 25v8M${last} 25v8"/>`;
          }
          return `<div class="waterfall-row"><span>${text(name)}</span><svg class="chart" viewBox="0 0 380 44" preserveAspectRatio="none" aria-hidden="true"><path class="axis" d="M${scale(0)} 0v44M${scale(95)} 0v44M${scale(189)} 0v44"/><path class="connector" d="M${a} 0v44"/><rect class="${exp.phi[j] >= 0 ? "change" : "negative"}" x="${Math.min(a, b)}" y="8" width="${Math.max(Math.abs(a - b), 0.8)}" height="16" rx="2"/>${range}<circle cx="${b}" cy="16" r="3" fill="var(--ink)"/></svg><strong>${signed(exp.phi[j])}</strong></div>`;
        })
        .join("");
    const selectedName =
      state.reference === "all"
        ? "all other departments"
        : state.reference === "upper"
          ? "upper half"
          : "lower half";
    byId("waterfall-caption").textContent =
      `Additive reconstruction from the reference mean rank (${fixed(exp.values[15])}), in feature order. Intermediate steps are attribution accounting, not actual interventions. ${exp.ranges ? "Whiskers show each feature’s observed 20-seed attribution range." : "Exact calculation; no sampling interval."}`;
    byId("case-readout").innerHTML =
      `<div><strong>${fixed(exp.values[15])}</strong><span>reference mean rank</span></div><div><strong>${c.rank}</strong><span>focal rank, unchanged</span></div><div><strong>${data.features[leader(exp.phi)]}</strong><span>largest absolute attribution</span></div>${state.method !== "exact" ? `<div><strong>${fixed(exp.l2, 2)}</strong><span>error versus exact (rank units)</span></div><div><strong>${fixed(Math.abs(cumulative.at(-1) - c.rank), 2)}</strong><span>reconstruction gap versus focal rank</span></div><div><strong>${exp.frequency}/20</strong><span>seeds matching the exact leading feature</span></div>` : ""}`;
    byId("feature-caption").textContent =
      `${selectedName}; positive attribution supports a better rank. Ranges are observed seed variation, not confidence bands.`;
    byId("feature-rows").innerHTML = data.features
      .map(
        (name, j) =>
          `<tr><th scope="row">${text(name)}</th><td>${fixed(c.features[j], 2)}</td><td>${signed(exp.phi[j])}</td><td>${exp.ranges ? `${signed(exp.ranges[j][0])} to ${signed(exp.ranges[j][1])}` : "Exact; no sampling"}</td></tr>`,
      )
      .join("");
    if (announce)
      byId("interaction-status").textContent =
        `${c.institution}. ${selectedName}. ${state.method === "exact" ? "Exact explanation" : `${state.method} method, budget ${state.budget}, seed ${state.seed}`}. Leading feature ${data.features[leader(exp.phi)]}.`;
  }
  function exportAudit() {
    const c = current(),
      exp = explanation(c);
    const report = {
      study: "Reference Desk",
      data_period: "2013–2023 author snapshot",
      institution: c.institution,
      rank: c.rank,
      universe: 189,
      reference: state.reference,
      reference_count: exp.count,
      method: state.method,
      budget: state.method === "exact" ? null : Number(state.budget),
      seed: state.method === "exact" ? null : state.seed,
      features: data.features,
      attributions: exp.phi,
      observed_seed_ranges: exp.ranges,
      caveat:
        "Historical scorer example. Reference questions differ. No causal, institutional-merit or fairness certification. Ranges are not confidence bands.",
      source: "https://zenodo.org/records/11234896",
      protocol_sha256: data.protocol_sha256,
    };
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(report, null, 2)], { type: "application/json" }),
    );
    const link = document.createElement("a");
    link.href = url;
    link.download = "ranking-audit.json";
    link.click();
    URL.revokeObjectURL(url);
    byId("interaction-status").textContent = "Audit JSON export requested";
  }
  document.addEventListener("click", (event) => {
    if (event.target.closest('#ui-content[contenteditable="true"]')) return;
    const button = event.target.closest("button");
    if (!button) return;
    if (button.id === "theme") {
      const dark = document.documentElement.classList.toggle("dark");
      localStorage.setItem("sharp-reference-theme", dark ? "dark" : "light");
      button.textContent = dark ? "Light theme" : "Dark theme";
      return;
    }
    if (button.id === "motion") {
      motionPaused = !motionPaused;
      updateMotion();
      return;
    }
    if (button.id === "replay") {
      replay();
      return;
    }
    if (!data) return;
    if (button.dataset.case !== undefined) {
      state.id = Number(button.dataset.case);
      listCases();
      render(true);
      byId("case-list")
        .querySelector(`[data-case="${state.id}"]`)
        .focus({ preventScroll: true });
      return;
    }
    if (button.dataset.reference) {
      state.reference = button.dataset.reference;
      if (state.reference !== "all") state.method = "exact";
      render(true);
      return;
    }
    if (button.dataset.method) {
      state.method = button.dataset.method;
      render(true);
      return;
    }
    if (button.dataset.budget) {
      state.budget = button.dataset.budget;
      render(true);
      return;
    }
    if (button.dataset.seed !== undefined) {
      state.seed = Number(button.dataset.seed);
      render(true);
      byId("seed-buttons")
        .querySelector(`[data-seed="${state.seed}"]`)
        .focus({ preventScroll: true });
      return;
    }
    if (button.id === "reset") {
      state.search = "";
      byId("search").value = "";
      listCases();
      byId("search").focus();
      return;
    }
    if (button.id === "export") exportAudit();
  });
  document.addEventListener("input", (event) => {
    if (event.target.id === "search" && data) {
      state.search = event.target.value;
      listCases();
    }
  });
  function applyScale() {
    const large =
      Number(
        getComputedStyle(document.documentElement).getPropertyValue(
          "--font-scale",
        ),
      ) >= 1.5;
    document.documentElement.classList.toggle("large-type", large);
    if (large) document.querySelector("#results details").open = true;
  }

  document.addEventListener("ui-font-scale", applyScale);
  document.addEventListener("visibilitychange", updateMotion);
  reduced.addEventListener("change", () => {
    if (reduced.matches) {
      animations.forEach((a) => a.cancel());
      animations = [];
    }
    updateMotion();
  });
  document.addEventListener("ui-content-restored", () => {
    if (data) {
      byId("search").value = state.search;
      listCases();
      render();
    }
    bindVisibility();
    applyScale();
    updateMotion();
  });
  if (localStorage.getItem("sharp-reference-theme") === "dark") {
    document.documentElement.classList.add("dark");
    byId("theme").textContent = "Light theme";
  }
  bindVisibility();
  applyScale();
  replay();
  fetch("./data.json")
    .then((response) => {
      if (!response.ok) throw new Error("Measured data unavailable");
      return response.json();
    })
    .then((value) => {
      data = value;
      state.id = data.cases[12].id;
      byId("loading").hidden = true;
      byId("audit-desk").hidden = false;
      listCases();
      render();
    })
    .catch(() => {
      byId("loading").innerHTML =
        'The measured cases could not load. <button id="reload-data">Reload the page</button>';
      byId("reload-data").addEventListener("click", () => location.reload());
    });
})();
