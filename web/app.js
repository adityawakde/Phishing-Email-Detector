/* Phishing Email Detector — web UI logic (v1.1.0).
   Same API as the Chrome extension: POST /analyze-hybrid.
   Served from the same FastAPI origin, so no hard-coded host. */

(function () {
  "use strict";

  var API_BASE = window.location.origin;
  var MAX_SCORE = 15;

  var PHISHING_EXAMPLE =
    "From: Your Bank <support@bank-secure-alert.com>\n" +
    "Reply-To: verify@evil-example.com\n" +
    "Subject: URGENT: Your account has been suspended\n" +
    "\n" +
    "URGENT! Your bank account has been suspended. " +
    "Click here to verify account and confirm your identity " +
    "by logging in immediately, or your password will be locked.";

  var SAFE_EXAMPLE =
    "From: Alice <alice@example.com>\n" +
    "Subject: Coffee tomorrow?\n" +
    "\n" +
    "Hey, are we still meeting for coffee at 10am tomorrow? " +
    "Let me know if the time still works for you.";

  var textarea = document.getElementById("emailText");
  var analyzeBtn = document.getElementById("analyzeBtn");
  var statusEl = document.getElementById("status");
  var resultEl = document.getElementById("result");

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }

  function chip(label, value) {
    var cls = value === "pass" ? "pass" : value === "fail" ? "fail" : "none";
    return '<span class="chip ' + cls + '">' + escapeHtml(label) + ": " + escapeHtml(value) + "</span>";
  }

  function showResult(data) {
    var verdict = data.final_verdict || "—";
    var badge = document.getElementById("verdictBadge");
    var bar = document.getElementById("scoreBar");
    var cls = verdict === "SAFE" ? "safe" : verdict === "SUSPICIOUS" ? "suspicious" : "highly";

    badge.textContent = verdict;
    badge.className = "badge " + cls;
    document.getElementById("scoreText").textContent =
      (data.rules ? data.rules.classification : "") || "";
    document.getElementById("scoreValue").textContent = data.hybrid_score;
    bar.style.width = Math.min(100, (data.hybrid_score / MAX_SCORE) * 100) + "%";
    bar.className = "meter-fill " + cls;

    document.getElementById("mlText").textContent =
      data.ml.label + " — " + data.ml.confidence + "% confidence";
    document.getElementById("rulesText").textContent =
      "Score " + data.rules.score + " — " + data.rules.classification;

    var h = data.headers || {};
    document.getElementById("headersText").innerHTML =
      chip("SPF", h.spf_check || "none") +
      chip("DKIM", h.dkim_check || "none") +
      chip("DMARC", h.dmarc_check || "none");

    var reasons = data.reasons || [];
    document.getElementById("reasonsList").innerHTML = reasons.length
      ? reasons.map(function (r) { return "<li>" + escapeHtml(r) + "</li>"; }).join("")
      : "<li>No specific reasons returned.</li>";

    resultEl.classList.remove("hidden");
  }

  async function analyze() {
    var text = textarea.value.trim();
    if (!text) {
      statusEl.textContent = "Please paste an email first.";
      statusEl.className = "status error";
      return;
    }
    analyzeBtn.disabled = true;
    analyzeBtn.textContent = "Analyzing...";
    statusEl.textContent = "Analyzing...";
    statusEl.className = "status";
    resultEl.classList.add("hidden");

    try {
      var response = await fetch(API_BASE + "/analyze-hybrid", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: text })
      });
      if (!response.ok) {
        var detail = "";
        try {
          var errBody = await response.json();
          detail = errBody.detail ? " — " + errBody.detail : "";
        } catch (e) {
          /* ignore: fall back to the status code alone */
        }
        throw new Error("Server returned " + response.status + detail);
      }
      var data = await response.json();
      statusEl.textContent = "";
      showResult(data);
    } catch (error) {
      statusEl.textContent = "API not reachable. Is FastAPI running? (" + error.message + ")";
      statusEl.className = "status error";
    } finally {
      analyzeBtn.disabled = false;
      analyzeBtn.textContent = "Analyze email";
    }
  }

  analyzeBtn.addEventListener("click", analyze);
  document.getElementById("phishingBtn").addEventListener("click", function () {
    textarea.value = PHISHING_EXAMPLE;
    analyze();
  });
  document.getElementById("safeBtn").addEventListener("click", function () {
    textarea.value = SAFE_EXAMPLE;
    analyze();
  });
  document.getElementById("clearBtn").addEventListener("click", function () {
    textarea.value = "";
    resultEl.classList.add("hidden");
    statusEl.textContent = "";
    textarea.focus();
  });
})();
