"use strict";

(() => {
  const state = { type: "luhn", latestValidValue: "", history: [] };
  const examples = {
    luhn: "4242 4242 4242 4242",
    ean13: "4006381333931",
    isbn10: "0306406152",
  };
  const metadata = {
    luhn: {
      title: "Luhn checksum",
      copy: "A rotating sum that doubles every other digit and reduces two-digit results.",
      formula: "double → reduce → sum → mod 10",
      hint: "digits, spaces or hyphens",
      placeholder: "e.g. 4242 4242 4242 4242",
    },
    ean13: {
      title: "EAN-13 checksum",
      copy: "A weighted sum for retail barcodes, using alternating weights of 1 and 3.",
      formula: "weights 1 / 3 → sum → mod 10",
      hint: "13 digits, spaces or hyphens",
      placeholder: "e.g. 4006381333931",
    },
    isbn10: {
      title: "ISBN-10 checksum",
      copy: "A weighted book identifier check where the final value can be 0–9 or X.",
      formula: "weights 10…1 → mod 11",
      hint: "10 digits, final digit may be X",
      placeholder: "e.g. 0306406152",
    },
  };
  const $ = (selector) => document.querySelector(selector);
  const input = $("#number-input");

  function setText(selector, value) {
    $(selector).textContent = value;
  }
  function setBusy(button, busy, text) {
    button.disabled = busy;
    if (busy) button.dataset.original = button.textContent;
    button.firstChild.textContent = text + " ";
    if (!busy && button.dataset.original)
      button.innerHTML = button.dataset.original;
  }
  function safeHistory() {
    try {
      return JSON.parse(localStorage.getItem("checkmate-history") || "[]");
    } catch (_error) {
      return [];
    }
  }
  function saveHistory() {
    localStorage.setItem(
      "checkmate-history",
      JSON.stringify(state.history.slice(0, 12)),
    );
  }
  function displayValue(value, type) {
    const compact = value.replace(/[\s-]/g, "");
    return type === "luhn" ? `•••• •••• •••• ${compact.slice(-4)}` : compact;
  }

  function renderHistory() {
    const container = $("#history-list");
    if (!state.history.length) {
      container.innerHTML =
        '<div class="history-empty">No checks yet. Your history stays in this browser and never stores full card numbers.</div>';
      return;
    }
    container.innerHTML = state.history
      .map(
        (item) =>
          `<div class="history-item"><span class="history-icon ${item.valid ? "is-valid" : "is-invalid"}">${item.valid ? "✓" : "!"}</span><span class="history-value">${item.display}</span><span class="history-type">${item.type.toUpperCase()}</span><span class="history-result ${item.valid ? "is-valid" : "is-invalid"}">${item.valid ? "Valid" : "Invalid"}</span></div>`,
      )
      .join("");
  }

  function addHistory(value, type, valid) {
    state.history.unshift({ display: displayValue(value, type), type, valid });
    saveHistory();
    renderHistory();
  }

  function selectType(type) {
    state.type = type;
    document
      .querySelectorAll(".tab")
      .forEach((tab) =>
        tab.classList.toggle("is-active", tab.dataset.type === type),
      );
    const details = metadata[type];
    setText("#algorithm-title", details.title);
    setText("#algorithm-copy", details.copy);
    setText("#algorithm-formula", details.formula);
    setText("#format-hint", details.hint);
    input.placeholder = details.placeholder;
    input.value = "";
    $("#validation-result").hidden = true;
    $("#use-example").innerHTML = `${examples[type]} <span>↗</span>`;
  }

  async function post(path, body) {
    const response = await fetch(path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await response.json();
    if (!response.ok || !data.ok)
      throw new Error(data.error || "The request could not be completed.");
    return data;
  }

  function showResult(data) {
    const result = $("#validation-result");
    result.hidden = false;
    result.className = `result-card ${data.valid ? "is-valid" : "is-invalid"}`;
    result.innerHTML = `<div class="result-icon">${data.valid ? "✓" : "!"}</div><div><p class="eyebrow">${data.algorithm.toUpperCase()} RESULT</p><strong>${data.valid ? "Checksum passes" : "Checksum does not pass"}</strong><span>${data.message || (data.valid ? "Every digit matches the expected check digit." : `Expected check digit: ${data.expected_check_digit || "not available"}`)}</span></div>`;
  }

  async function validate(value = input.value, type = state.type) {
    const submit = document.querySelector(
      "#validator-form button[type=submit]",
    );
    try {
      setBusy(submit, true, "Checking");
      const data = await post("/api/validate", { type, value });
      showResult(data);
      if (data.valid) {
        state.latestValidValue = value;
        $("#simulation-input").value = value;
      }
      addHistory(value, type, data.valid);
      return data;
    } catch (error) {
      const result = $("#validation-result");
      result.hidden = false;
      result.className = "result-card is-invalid";
      result.innerHTML = `<div class="result-icon">!</div><div><p class="eyebrow">CHECK FAILED</p><strong>Let’s check the format</strong><span>${error.message}</span></div>`;
      return null;
    } finally {
      setBusy(submit, false, "Check this number");
    }
  }

  function renderSimulation(data) {
    const output = $("#simulation-output");
    output.innerHTML = data.reports
      .map(
        (report) =>
          `<div class="report"><div class="report-heading"><strong>${report.kind === "single_digit" ? "Single-digit substitutions" : "Adjacent transpositions"}</strong><span>${report.attempted} attempts</span></div><div class="report-stats"><div><strong class="caught">${report.caught}</strong><small>caught</small></div><div><strong class="slipped">${report.undetected}</strong><small>undetected</small></div></div><div class="report-bar"><span style="width:${report.attempted ? Math.round((report.caught / report.attempted) * 100) : 0}%"></span></div><p>${report.undetected ? "Some errors can look valid to this checksum." : "Every simulated error in this sample was caught."}</p></div>`,
      )
      .join("");
  }

  async function runSimulation() {
    const value = $("#simulation-input").value;
    const mutations = [
      ...document.querySelectorAll(".check-options input:checked"),
    ].map((item) => item.value);
    const button = $("#run-simulation");
    try {
      setBusy(button, true, "Running");
      renderSimulation(
        await post("/api/simulate", { type: state.type, value, mutations }),
      );
    } catch (error) {
      $("#simulation-output").innerHTML =
        `<div class="empty-state error-state"><div class="empty-icon">!</div><strong>${error.message}</strong><span>Validate a value before simulating errors.</span></div>`;
    } finally {
      setBusy(button, false, "Run simulation");
    }
  }

  function wireScanner() {
    const video = $("#camera-feed");
    const placeholder = $("#scanner-placeholder");
    const start = $("#start-scanner");
    const stop = $("#stop-scanner");
    const status = $("#scanner-status");
    const support = $("#scanner-support");
    if (!CheckmateScanner.isSupported())
      support.textContent =
        "BarcodeDetector is not available here. Use the manual validator below instead.";
    const updateStatus = (message) => {
      status.textContent = message;
    };
    start.addEventListener("click", async () => {
      try {
        await CheckmateScanner.start(
          video,
          async (raw) => {
            CheckmateScanner.stop(video, updateStatus);
            video.hidden = true;
            placeholder.hidden = false;
            start.disabled = false;
            stop.disabled = true;
            const type = raw.length === 10 ? "isbn10" : "ean13";
            selectType(type);
            input.value = raw;
            await validate(raw, type);
            document
              .querySelector("#validator")
              .scrollIntoView({ behavior: "smooth" });
          },
          updateStatus,
        );
        video.hidden = false;
        placeholder.hidden = true;
        start.disabled = true;
        stop.disabled = false;
      } catch (error) {
        updateStatus(error.message);
        support.textContent =
          "Camera unavailable. Check permissions, use HTTPS or localhost, or enter a barcode manually.";
      }
    });
    stop.addEventListener("click", () => {
      CheckmateScanner.stop(video, updateStatus);
      video.hidden = true;
      placeholder.hidden = false;
      start.disabled = false;
      stop.disabled = true;
    });
    window.addEventListener("beforeunload", () => CheckmateScanner.stop(video));
  }

  document
    .querySelectorAll(".tab")
    .forEach((tab) =>
      tab.addEventListener("click", () => selectType(tab.dataset.type)),
    );
  $("#validator-form").addEventListener("submit", (event) => {
    event.preventDefault();
    validate();
  });
  $("#clear-input").addEventListener("click", () => {
    input.value = "";
    input.focus();
    $("#validation-result").hidden = true;
  });
  $("#use-example").addEventListener("click", () => {
    input.value = examples[state.type];
    input.focus();
  });
  $("#run-simulation").addEventListener("click", runSimulation);
  $("#clear-history").addEventListener("click", () => {
    state.history = [];
    localStorage.removeItem("checkmate-history");
    renderHistory();
  });
  state.history = safeHistory();
  renderHistory();
  wireScanner();
})();
