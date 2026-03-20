from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()


INDEX_HTML = """<!doctype html>
<html lang="ru">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>URL Shortener</title>
    <style>
      body { font-family: Arial, sans-serif; margin: 24px; line-height: 1.4; }
      .card { border: 1px solid #ddd; border-radius: 8px; padding: 16px; max-width: 720px; }
      input { padding: 8px; width: 100%; box-sizing: border-box; }
      button { padding: 10px 14px; cursor: pointer; margin-top: 10px; }
      .row { display: grid; gap: 12px; grid-template-columns: 1fr; }
      .muted { color: #666; font-size: 0.95em; }
      .result { margin-top: 12px; padding: 12px; background: #f7f7f7; border-radius: 8px; word-break: break-word; }
      pre { margin: 0; white-space: pre-wrap; word-break: break-word; }
      .error { color: #b00020; }
      a { color: #0b57d0; }
    </style>
  </head>
  <body>
    <h1>URL Shortener</h1>

    <div class="card">
      <h2>Создать короткую ссылку</h2>
      <div class="row">
        <label class="muted">Введите URL (например, https://example.com)</label>
        <input id="urlInput" placeholder="https://example.com" />
        <button id="shortenBtn">Создать</button>
      </div>

      <div id="shortenResult" class="result" style="display:none;">
        <div><b>short_id:</b> <span id="shortId"></span></div>
        <div style="margin-top: 10px;">
          <a id="redirectLink" href="#" target="_blank" rel="noopener">Перейти</a>
        </div>
        <div style="margin-top: 10px;">
          <button id="statsBtn">Показать stats</button>
        </div>
      </div>

      <div id="errorBox" class="error" style="display:none; margin-top: 12px;"></div>
    </div>

    <div style="height: 16px;"></div>

    <div class="card">
      <h2>Статистика</h2>
      <div class="row">
        <label class="muted">Введите short_id</label>
        <input id="statsShortId" placeholder="Например, AbC123" />
        <button id="getStatsBtn">Получить stats</button>
      </div>
      <div id="statsResult" class="result" style="display:none;">
        <pre id="statsPre"></pre>
      </div>
      <div id="statsError" class="error" style="display:none; margin-top: 12px;"></div>
    </div>

    <script>
      const origin = window.location.origin;

      function setError(el, msg) {
        el.textContent = msg;
        el.style.display = msg ? "block" : "none";
      }

      async function apiShorten(url) {
        const resp = await fetch("/shorten", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ url })
        });
        if (!resp.ok) {
          const text = await resp.text();
          throw new Error(`Ошибка ${resp.status}: ${text}`);
        }
        return resp.json();
      }

      async function apiStats(shortId) {
        const resp = await fetch(`/stats/${shortId}`);
        if (!resp.ok) {
          const text = await resp.text();
          throw new Error(`Ошибка ${resp.status}: ${text}`);
        }
        return resp.json();
      }

      document.getElementById("shortenBtn").addEventListener("click", async () => {
        const url = document.getElementById("urlInput").value.trim();
        setError(document.getElementById("errorBox"), "");
        document.getElementById("shortenResult").style.display = "none";

        try {
          const data = await apiShorten(url);
          const shortId = data.short_id;

          document.getElementById("shortId").textContent = shortId;
          const redirectLink = document.getElementById("redirectLink");
          redirectLink.href = `/${shortId}`;
          redirectLink.textContent = `Перейти (${shortId})`;

          document.getElementById("shortenResult").style.display = "block";

          // На случай если пользователь сразу жмёт stats:
          document.getElementById("statsShortId").value = shortId;
        } catch (e) {
          setError(document.getElementById("errorBox"), e.message || String(e));
        }
      });

      document.getElementById("statsBtn").addEventListener("click", async () => {
        const shortId = document.getElementById("shortId").textContent.trim();
        document.getElementById("statsResult").style.display = "none";
        setError(document.getElementById("statsError"), "");

        try {
          const data = await apiStats(shortId);
          document.getElementById("statsPre").textContent = JSON.stringify(data, null, 2);
          document.getElementById("statsResult").style.display = "block";
        } catch (e) {
          setError(document.getElementById("statsError"), e.message || String(e));
        }
      });

      document.getElementById("getStatsBtn").addEventListener("click", async () => {
        const shortId = document.getElementById("statsShortId").value.trim();
        document.getElementById("statsResult").style.display = "none";
        setError(document.getElementById("statsError"), "");

        if (!shortId) {
          setError(document.getElementById("statsError"), "Введите short_id.");
          return;
        }

        try {
          const data = await apiStats(shortId);
          document.getElementById("statsPre").textContent = JSON.stringify(data, null, 2);
          document.getElementById("statsResult").style.display = "block";
        } catch (e) {
          setError(document.getElementById("statsError"), e.message || String(e));
        }
      });
    </script>
  </body>
</html>
"""


@router.get("/", include_in_schema=False)
def index() -> HTMLResponse:
    return HTMLResponse(INDEX_HTML)

