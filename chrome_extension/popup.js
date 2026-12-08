/* Phishing Detector AI — popup logic (v1.1.0).
   Sends the pasted text to the FastAPI backend (via the background
   service worker) and renders the full hybrid result: verdict badge,
   score meter, ML, rules, header checks and reasons.
*/

(function () {
  "use strict";

  var MAX_SCORE = 15;

  var PHISHING_EXAMPLE =
    "From: Your Bank <support@bank-secure-alert.com>\n" +
    "Reply-To: verify@evil-example.com\n" +
    "Subject: URGENT: Your account has been suspended\n\n" +
    "URGENT! Your bank account has been suspended. " +
    "Click here to verify account and confirm your identity " +
    "by logging in immediately, or your password will be locked.";

  var SAFE_EXAMPLE =
    "From: Alice <alice@example.com>\n" +
    "Subject: Coffee tomorrow?\n\n" +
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

  function analyze(text) {
    analyzeBtn.disabled = true;
    analyzeBtn.textContent = "Analyzing...";
    statusEl.textContent = "Analyzing...";
    statusEl.className = "status";
    resultEl.classList.add("hidden");

    chrome.runtime.sendMessage({ action: "analyze", text: text }, function (response) {
      analyzeBtn.disabled = false;
      analyzeBtn.textContent = "Analyze";
      if (chrome.runtime.lastError) {
        statusEl.textContent = "Extension error: " + chrome.runtime.lastError.message;
        statusEl.className = "status error";
        return;
      }
      if (!response || !response.ok) {
        statusEl.textContent = "API not reachable. Is FastAPI running on http://127.0.0.1:8000?";
        statusEl.className = "status error";
        return;
      }
      statusEl.textContent = "";
      showResult(response.result);
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    analyzeBtn.addEventListener("click", function () {
      var text = textarea.value.trim();
      if (!text) {
        statusEl.textContent = "Please paste an email first.";
        statusEl.className = "status error";
        return;
      }
      analyze(text);
    });

    document.getElementById("phishingBtn").addEventListener("click", function () {
      textarea.value = PHISHING_EXAMPLE;
      analyze(PHISHING_EXAMPLE);
    });
    document.getElementById("safeBtn").addEventListener("click", function () {
      textarea.value = SAFE_EXAMPLE;
      analyze(SAFE_EXAMPLE);
    });

    // If the user right-clicked selected text, the background worker
    // stored the result — show it when the popup opens.
    if (chrome.storage && chrome.storage.local) {
      chrome.storage.local.get(["lastResult"], function (stored) {
        if (stored.lastResult) {
          showResult(stored.lastResult);
          chrome.storage.local.remove("lastResult");
        }
      });
    }
  });
})();
