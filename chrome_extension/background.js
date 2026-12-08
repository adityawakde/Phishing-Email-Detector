/* Phishing Detector AI — background service worker (Manifest V3, v1.1.0).
   - Creates a right-click menu item: "Check with Phishing Detector".
   - Answers messages from the popup / content script.
   - Stores the API base URL in chrome.storage (default http://127.0.0.1:8000).
*/

const DEFAULT_API_BASE = "http://127.0.0.1:8000";
const CONTEXT_MENU_ID = "phishing-detector-check";

async function getApiBase() {
  const stored = await chrome.storage.sync.get({ apiBase: DEFAULT_API_BASE });
  return (stored.apiBase || DEFAULT_API_BASE).replace(/\/$/, "");
}

async function analyzeText(text) {
  const apiBase = await getApiBase();
  const response = await fetch(apiBase + "/analyze-hybrid", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text })
  });
  if (!response.ok) {
    throw new Error("Server returned " + response.status);
  }
  return response.json();
}

chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: CONTEXT_MENU_ID,
    title: "Check with Phishing Detector",
    contexts: ["selection"]
  });
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId !== CONTEXT_MENU_ID || !tab || tab.id == null) return;
  try {
    // Ask the content script for the selected text (or the email body).
    const [reply] = await chrome.tabs.sendMessage(tab.id, { action: "getSelectedText" });
    const text = (reply && reply.text) || info.selectionText || "";
    if (!text.trim()) return;
    const result = await analyzeText(text);
    await chrome.storage.local.set({ lastResult: result, lastText: text });
    await chrome.action.setBadgeText({ text: "!", tabId: tab.id });
    await chrome.action.setBadgeBackgroundColor({ color: "#b91c1c", tabId: tab.id });
  } catch (error) {
    await chrome.storage.local.set({ lastError: String(error) });
  }
});

chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message.action === "analyze") {
    analyzeText(message.text)
      .then((result) => sendResponse({ ok: true, result }))
      .catch((error) => sendResponse({ ok: false, error: String(error) }));
    return true; // keep the message channel open for the async reply
  }
  if (message.action === "getApiBase") {
    getApiBase()
      .then((apiBase) => sendResponse({ apiBase }))
      .catch(() => sendResponse({ apiBase: DEFAULT_API_BASE }));
    return true;
  }
  return false;
});
