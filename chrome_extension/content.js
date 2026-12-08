/* Phishing Detector AI — content script (v1.1.0).
   Runs on Gmail / Outlook pages. Answers the background worker and
   the popup: returns the user's selected text, falling back to the
   visible email body when nothing is selected.
*/

(function () {
  "use strict";

  function getEmailBodyText() {
    // Gmail message body
    var gmail = document.querySelector(".a3s");
    if (gmail && gmail.innerText.trim()) return gmail.innerText;
    // Outlook reading pane
    var outlook = document.querySelector("[class*='ReadMsgBody'], [id*='Item.Message']");
    if (outlook && outlook.innerText.trim()) return outlook.innerText;
    // Generic fallback: the main article / message area, then the page.
    var main = document.querySelector("main, article");
    if (main && main.innerText.trim()) return main.innerText.slice(0, 5000);
    return document.body ? document.body.innerText.slice(0, 5000) : "";
  }

  function getSelectedText() {
    var selection = window.getSelection ? window.getSelection().toString() : "";
    if (selection && selection.trim()) return selection;
    return getEmailBodyText();
  }

  chrome.runtime.onMessage.addListener(function (message, _sender, sendResponse) {
    if (message.action === "getSelectedText" || message.action === "getEmailText") {
      sendResponse({ text: getSelectedText() });
      return true;
    }
    return false;
  });
})();
