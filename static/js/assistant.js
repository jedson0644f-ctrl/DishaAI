// Bilingual (English & Telugu) AI Career Assistant chat UI.
(function () {
  "use strict";
  var form = document.getElementById("assistant-form");
  if (!form) return;

  var csrf = (document.querySelector('meta[name="csrf-token"]') || {}).content || "";
  var box = document.getElementById("chat-messages");
  var input = document.getElementById("chat-input");
  var sendBtn = document.getElementById("chat-send");
  var langSelect = document.getElementById("chat-lang");
  var clearBtn = document.getElementById("chat-clear");

  function scrollToBottom() {
    if (box) box.scrollTop = box.scrollHeight;
  }
  scrollToBottom();

  function formatRichText(text) {
    // Safely escape HTML first, then render simple **bold** and _italic_
    var div = document.createElement("div");
    div.textContent = text;
    var safe = div.innerHTML;
    safe = safe.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    safe = safe.replace(/_([^_]+)_/g, "<em>$1</em>");
    return safe;
  }

  function appendBubble(role, text) {
    var b = document.createElement("div");
    b.className = "msg-bubble " + (role === "user" ? "msg-user" : "msg-assistant");
    if (role === "assistant") {
      b.innerHTML = formatRichText(text);
    } else {
      b.textContent = text;
    }
    box.appendChild(b);
    scrollToBottom();
    return b;
  }

  // Format pre-rendered assistant messages cleanly on load
  document.querySelectorAll(".msg-assistant[data-raw]").forEach(function (el) {
    el.innerHTML = formatRichText(el.textContent);
  });

  function sendMessage(msg) {
    var text = (msg || "").trim();
    if (!text) return;
    appendBubble("user", text);
    input.value = "";
    sendBtn.disabled = true;

    var typing = appendBubble("assistant", langSelect.value === "te" ? "ఆలోచిస్తున్నాను..." : "Thinking...");

    fetch("/assistant/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
      body: JSON.stringify({ message: text, language: langSelect.value })
    })
      .then(function (r) { if (!r.ok) throw new Error(); return r.json(); })
      .then(function (d) {
        typing.innerHTML = formatRichText(d.reply);
        sendBtn.disabled = false;
        input.focus();
      })
      .catch(function () {
        typing.textContent = "Sorry, could not reach the assistant right now. Please try again.";
        sendBtn.disabled = false;
      });
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    sendMessage(input.value);
  });

  document.querySelectorAll(".quick-prompt").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (btn.dataset.lang && langSelect) langSelect.value = btn.dataset.lang;
      sendMessage(btn.dataset.prompt);
    });
  });

  if (clearBtn) {
    clearBtn.addEventListener("click", function () {
      fetch("/assistant/clear", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
        body: "{}"
      }).then(function () { window.location.reload(); });
    });
  }
})();
