/*!
 * KodiniTools Hilfe-Chat (Widget, Etappe 4)
 *
 * Einbindung (ein Skript, ohne Build, ohne Abhängigkeiten):
 *   <script src="/chat-widget/kodini-chat.js" data-api="/chat-api" data-tool="videokonverter" defer></script>
 *
 * data-api   Basis-URL des Chat-Servers (Standard /chat-api)
 * data-tool  tool_id der Seite (leer = Startseite); „auto“ nimmt den ersten Teil des Pfads
 *            (/videokonverter/ → videokonverter), der Server ordnet ihn dem Tool zu
 * data-lang  de | en (Standard: Sprachumschalter der Seite, sonst ?lang=en, sonst <html lang>, sonst de)
 * data-avoid CSS-Selektor für Elemente, über denen der Knopf immer liegen soll (zusätzlich zur
 *            automatischen Erkennung), oder „off“, um die automatische Erkennung abzuschalten
 * data-bottom fester Abstand zum unteren Rand in px (schaltet die automatische Erkennung ab)
 *
 * Kollisionsvermeidung: Feste oder klebende Leisten und Knöpfe der Seite (z. B. eine Player-Leiste
 * am unteren Rand) werden erkannt; der Knopf rückt darüber. Geprüft wird beim Laden, bei Größen-
 * änderung, beim Scrollen, bei DOM-Änderungen und alle 1,5 s, solange der Tab sichtbar ist.
 *
 * Das Widget läuft im Shadow DOM, damit Stile der Tools und des Widgets sich nicht beeinflussen.
 * Der Verlauf liegt nur in sessionStorage dieses Tabs. Es werden keine Cookies gesetzt.
 */
(function () {
  'use strict';
  if (window.customElements && customElements.get('kodini-chat')) return;

  var LIMIT = 500;
  var STORE_KEY = 'kodini-chat:v1';
  var SITE = /^https:\/\/(www\.)?kodinitools\.com(\/|$|\?)/;

  var T = {
    de: {
      open: 'Kodini fragen',
      openLabel: 'Chat mit Kodini öffnen',
      title: 'Kodini',
      sub: 'Hilfe zu KodiniTools',
      close: 'Chat schließen',
      reset: 'Neuer Chat',
      placeholder: 'Ihre Frage zu den Tools …',
      send: 'Senden',
      stop: 'Stopp',
      thinking: 'Antwort wird erstellt',
      sources: 'Mehr dazu',
      note: 'Der Assistent beantwortet Fragen zur Bedienung und führt keine Aktionen aus. Bitte geben Sie keine persönlichen Daten ein.',
      privacy: 'Datenschutz',
      privacyUrl: 'https://kodinitools.com/datenschutz/',
      hello:
        'Guten Tag, ich bin Kodini. Ich beantworte Fragen zu den Tools von KodiniTools, zum Beispiel zur Bedienung oder dazu, ob Ihre Dateien im Browser bleiben.',
      limit: 'Höchstens 500 Zeichen',
      tooLong: 'Bitte höchstens 500 Zeichen.',
      network:
        'Die Verbindung zum Assistenten ist fehlgeschlagen. Bitte versuchen Sie es noch einmal.',
      stopped: 'Antwort abgebrochen.',
      proc: {
        browser: 'Läuft nur im Browser',
        server: 'Verarbeitung auf dem Server',
        hybrid: 'Teils im Browser, teils auf dem Server',
      },
    },
    en: {
      open: 'Ask Kodini',
      openLabel: 'Open chat with Kodini',
      title: 'Kodini',
      sub: 'KodiniTools help',
      close: 'Close chat',
      reset: 'New chat',
      placeholder: 'Your question about the tools …',
      send: 'Send',
      stop: 'Stop',
      thinking: 'Writing the answer',
      sources: 'Read more',
      note: 'The assistant answers questions about using the tools and does not perform any actions. Please do not enter personal data.',
      privacy: 'Privacy',
      privacyUrl: 'https://kodinitools.com/datenschutz/?lang=en',
      hello:
        'Hello, I am Kodini. I answer questions about the KodiniTools tools, for example how to use them or whether your files stay in your browser.',
      limit: 'At most 500 characters',
      tooLong: 'Please use at most 500 characters.',
      network: 'The connection to the assistant failed. Please try again.',
      stopped: 'Answer stopped.',
      proc: {
        browser: 'Runs in your browser only',
        server: 'Processed on the server',
        hybrid: 'Partly in the browser, partly on the server',
      },
    },
  };

  // ---------- Markdown (klein und sicher: erst maskieren, dann wenige Muster) ----------

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function inline(s) {
    var out = esc(s);
    out = out.replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>');
    out = out.replace(/\[([^\]\n]+)\]\(([^)\s]+)\)/g, function (m, label, url) {
      var u = url.replace(/&amp;/g, '&');
      return SITE.test(u)
        ? '<a href="' + esc(u) + '" target="_blank" rel="noopener">' + label + '</a>'
        : label;
    });
    return out;
  }

  /** Absätze, nummerierte Listen und Aufzählungen; alles andere bleibt Text. */
  function renderMarkdown(text) {
    var lines = String(text).replace(/\r/g, '').split('\n');
    var html = [];
    var list = null;
    var para = [];
    function flushPara() {
      if (para.length) html.push('<p>' + para.map(inline).join('<br>') + '</p>');
      para = [];
    }
    function flushList() {
      if (list) html.push('<' + list.tag + '>' + list.items.join('') + '</' + list.tag + '>');
      list = null;
    }
    lines.forEach(function (raw) {
      var line = raw.trimEnd();
      var ol = /^\s*\d+[.)]\s+(.*)$/.exec(line);
      var ul = /^\s*[-*•]\s+(.*)$/.exec(line);
      if (ol || ul) {
        flushPara();
        var tag = ol ? 'ol' : 'ul';
        if (!list || list.tag !== tag) {
          flushList();
          list = { tag: tag, items: [] };
        }
        list.items.push('<li>' + inline((ol || ul)[1]) + '</li>');
      } else if (!line.trim()) {
        flushPara();
        flushList();
      } else {
        flushList();
        para.push(line);
      }
    });
    flushPara();
    flushList();
    return html.join('');
  }

  // ---------- Übertragung (SSE über fetch) ----------

  /**
   * Sendet die Frage und ruft onEvent für jedes Ereignis auf (meta, delta, replace, done).
   * Wirft bei Netzwerkfehlern; HTTP-Fehler mit JSON-Meldung kommen als {type:'error'}.
   */
  /** Erster Pfadteil als Seitenhinweis; leer, wenn er nicht wie ein Tool-Pfad aussieht. */
  function pathTool(pathname) {
    var seg = String(pathname || '').split('/')[1] || '';
    return /^[a-z0-9_-]{1,40}$/.test(seg) ? seg : '';
  }

  function fetchTransport(api) {
    return function (body, onEvent, signal) {
      return fetch(api.replace(/\/$/, '') + '/chat', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify(body),
        signal: signal,
        credentials: 'omit',
      }).then(function (res) {
        var type = res.headers.get('content-type') || '';
        if (!res.ok || type.indexOf('text/event-stream') !== 0) {
          return res
            .json()
            .catch(function () {
              return {};
            })
            .then(function (j) {
              onEvent({ type: 'error', status: res.status, message: j && j.message });
            });
        }
        var reader = res.body.getReader();
        var dec = new TextDecoder();
        var buf = '';
        function pump() {
          return reader.read().then(function (r) {
            if (r.done) return;
            buf += dec.decode(r.value, { stream: true });
            var i;
            while ((i = buf.indexOf('\n\n')) >= 0) {
              var block = buf.slice(0, i);
              buf = buf.slice(i + 2);
              var data = block
                .split('\n')
                .filter(function (l) {
                  return l.indexOf('data:') === 0;
                })
                .map(function (l) {
                  return l.slice(5).trim();
                })
                .join('');
              if (data) {
                try {
                  onEvent(JSON.parse(data));
                } catch {
                  /* unvollständiges Ereignis ignorieren */
                }
              }
            }
            return pump();
          });
        }
        return pump();
      });
    };
  }

  // ---------- Kollisionsvermeidung ----------

  var GAP = 12; // Abstand zwischen Knopf und erkannter Leiste
  var BASE = 20; // Grundabstand zum Rand (wie im CSS)

  /**
   * Liefert das feste/klebende Element, zu dem `el` gehört (sich selbst oder einen Vorfahren),
   * oder null. Live-Regionen (Toasts, Meldungen) werden ignoriert, damit der Knopf nicht springt.
   */
  function dockOf(el, env) {
    for (var n = el; n && n.nodeType === 1; n = n.parentElement) {
      if (n === env.doc.documentElement || n === env.doc.body) return null;
      if (n.getAttribute) {
        var role = n.getAttribute('role');
        if (n.hasAttribute('aria-live') || role === 'alert' || role === 'status') return null;
      }
      var pos = env.style(n).position;
      if (pos === 'fixed' || pos === 'sticky') return n;
    }
    return null;
  }

  /**
   * Berechnet, um wie viele px der Knopf über den Grundabstand angehoben werden muss, damit er
   * keine festen oder klebenden Elemente der Seite verdeckt.
   *
   * env: { doc, vw, vh, w, h, self, style(el), rect(el), hit(x, y) -> Element[], extra: Element[] }
   *   w/h = Größe des Knopfs; self = eigenes Element (wird übersprungen).
   * Ergebnis: 0 … 60 % der Fensterhöhe, ganzzahlig.
   */
  function computeLift(env) {
    var max = Math.round(env.vh * 0.6);
    var lift = 0;
    var seen = [];
    function consider(dock) {
      if (!dock || dock === env.self || seen.indexOf(dock) >= 0) return 0;
      seen.push(dock);
      var r = env.rect(dock);
      // Vollflächige Ebenen (Dialoge, Overlays) und unsichtbare Elemente nicht ausweichen.
      if (r.width <= 0 || r.height <= 0 || r.height > env.vh * 0.5) return 0;
      if (r.bottom <= 0 || r.top >= env.vh) return 0;
      return Math.ceil(env.vh - r.top + GAP - BASE);
    }
    function grid(a, b) {
      var n = Math.max(1, Math.ceil((b - a) / 16));
      var out = [];
      for (var k = 0; k <= n; k++) out.push(a + ((b - a) * k) / n);
      return out;
    }
    function boxHits(l) {
      var right = env.vw - BASE;
      var left = right - env.w;
      var bottom = env.vh - BASE - l;
      var top = bottom - env.h;
      // Raster mit höchstens 16 px Abstand, damit auch kleine runde Knöpfe getroffen werden.
      var xs = grid(left + 2, right - 2);
      var ys = grid(top + 2, bottom - 2);
      if (l === 0) ys.push(env.vh - 2);
      var need = 0;
      xs.forEach(function (x) {
        ys.forEach(function (y) {
          if (x < 0 || y < 0 || x >= env.vw || y >= env.vh) return;
          (env.hit(x, y) || []).forEach(function (el) {
            if (el === env.self || (env.self && env.self.contains && env.self.contains(el))) return;
            need = Math.max(need, consider(dockOf(el, env)));
          });
        });
      });
      return need;
    }
    // Ausdrücklich genannte Elemente: nur, wenn sie horizontal mit dem Knopf überlappen.
    (env.extra || []).forEach(function (el) {
      var r = env.rect(el);
      if (r.right > env.vw - BASE - env.w && r.left < env.vw - BASE) {
        var need = consider(el);
        if (need > lift) lift = need;
      }
    });
    // Schrittweise: über die erste Leiste, dann prüfen, ob dort ein weiterer Knopf sitzt.
    for (var i = 0; i < 4; i++) {
      var next = boxHits(lift);
      if (next <= lift) break;
      lift = next;
    }
    return Math.max(0, Math.min(lift, max));
  }

  // ---------- Speicher (nur dieser Tab) ----------

  function load() {
    try {
      var v = JSON.parse(sessionStorage.getItem(STORE_KEY) || 'null');
      return v && Array.isArray(v.turns) ? v : { turns: [], open: false };
    } catch {
      return { turns: [], open: false };
    }
  }
  function save(state) {
    try {
      sessionStorage.setItem(
        STORE_KEY,
        JSON.stringify({ turns: state.turns.slice(-20), open: state.open }),
      );
    } catch {
      /* Speicher nicht verfügbar: Verlauf gilt nur bis zum Neuladen */
    }
  }

  // ---------- Stile ----------

  var CSS = [
    ':host{--bg:#0a1324;--card:#111d33;--s2:#182741;--s3:#1f3050;--line:#223553;--fg:#f2eee2;--fg2:#a7b3c4;--gold:#d4a257;--link:#6aaef5;--ok:#5fcf8a;--err:#ef6b6b;',
    '--grad:linear-gradient(180deg,#9c6c26 0%,#7a5218 45%,#4a2f0a 100%);--grad-h:linear-gradient(180deg,#8c5f1f 0%,#6a4614 45%,#402908 100%);--glow:rgba(212,162,87,.35);--soft:rgba(212,162,87,.14);--shadow:0 20px 50px rgba(0,0,0,.45);',
    'all:initial;position:fixed;z-index:2147483000;right:calc(20px + env(safe-area-inset-right,0px));bottom:calc(20px + var(--kc-lift,0px) + env(safe-area-inset-bottom,0px));font-family:Supreme,Arial,"Helvetica Neue",Helvetica,sans-serif;font-weight:400;font-size:15px;line-height:1.5;color:var(--fg)}',
    ':host([theme=light]){--bg:#f6f5f1;--card:#fff;--s2:#f0eee8;--s3:#e8e5dd;--line:#e2dfd7;--fg:#14213a;--fg2:#3f4a60;--gold:#c9984d;--link:#0f5aa8;--ok:#177a42;--err:#c93c3c;--glow:rgba(201,152,77,.35);--soft:rgba(201,152,77,.16);--shadow:0 18px 48px rgba(20,33,58,.12)}',
    ':host([placement=absolute]){position:absolute}',
    '@media (prefers-reduced-motion:no-preference){:host{transition:bottom .2s ease}}',
    '*{box-sizing:border-box}',
    'button,textarea{font:inherit;color:inherit}',
    ':focus-visible{outline:2px solid var(--gold);outline-offset:3px}',
    '.launch{display:flex;align-items:center;gap:10px;height:50px;padding:0 22px 0 18px;border-radius:999px;border:1px solid #8f6320;background:var(--grad);color:#fff;font-size:17px;cursor:pointer;box-shadow:0 8px 28px var(--glow)}',
    '.launch:hover{background:var(--grad-h)}',
    '.launch svg{width:22px;height:22px}',
    ':host([compact]) .launch{width:56px;height:56px;padding:0;justify-content:center}',
    ':host([compact]) .launch span{display:none}',
    '.panel{position:absolute;right:0;bottom:0;width:min(400px,calc(100vw - 40px));height:min(620px,calc(100vh - 40px - var(--kc-lift,0px)));display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow);overflow:hidden}',
    ':host([placement=absolute]) .panel{width:min(400px,calc(var(--cw,400px) - 40px));height:min(620px,calc(var(--ch,620px) - 40px))}',
    ':host([compact]) .panel{position:fixed;inset:0;width:auto;height:auto;border-radius:0;border:0;padding:env(safe-area-inset-top,0px) env(safe-area-inset-right,0px) env(safe-area-inset-bottom,0px) env(safe-area-inset-left,0px)}',
    ':host([compact][placement=absolute]) .panel{position:absolute;inset:calc(-1 * var(--ch,0px) + 20px) -20px -20px calc(-1 * var(--cw,0px) + 20px)}',
    '.head{display:flex;align-items:center;gap:12px;padding:14px 12px 14px 18px;border-bottom:1px solid var(--line);background:var(--s2)}',
    '.mark{width:36px;height:36px;border-radius:9px;background:#1d5fa8;display:grid;place-items:center;flex:none}',
    '.mark svg{width:20px;height:20px;color:#fff}',
    '.ttl{flex:1;min-width:0}.ttl b{display:block;font-weight:400;font-size:17px;line-height:1.25}.ttl small{display:block;color:var(--fg2);font-size:13px}',
    '.icon{width:40px;height:40px;border-radius:12px;border:1px solid transparent;background:none;display:grid;place-items:center;cursor:pointer;color:var(--fg2)}',
    '.icon:hover{border-color:var(--line);color:var(--fg)}.icon svg{width:20px;height:20px}',
    '.log{flex:1;overflow-y:auto;padding:18px;display:flex;flex-direction:column;gap:14px;background:var(--bg);overscroll-behavior:contain}',
    '.msg{max-width:92%;padding:11px 14px;border-radius:14px;overflow-wrap:anywhere}',
    '.msg p{margin:0}.msg p+p,.msg p+ol,.msg p+ul,.msg ol+p,.msg ul+p{margin-top:8px}',
    '.msg ol,.msg ul{margin:6px 0 0;padding-left:22px}.msg li+li{margin-top:4px}',
    '.msg a{color:var(--link);text-decoration:underline;text-underline-offset:2px}',
    '.msg strong{font-weight:400;color:var(--fg);background:var(--soft);padding:0 4px;border-radius:5px}',
    '.user{align-self:flex-end;background:var(--s3);border-bottom-right-radius:4px;white-space:pre-wrap}',
    '.bot{align-self:flex-start;background:var(--card);border:1px solid var(--line);border-bottom-left-radius:4px}',
    '.bot.note{background:none;border-style:dashed;color:var(--fg2)}',
    '.bot.err{border-color:var(--err)}',
    '.badge{display:inline-flex;align-items:center;gap:6px;margin-bottom:8px;padding:3px 10px;border-radius:999px;background:var(--s2);border:1px solid var(--line);font-size:12.5px;color:var(--fg2)}',
    '.badge i{width:8px;height:8px;border-radius:50%;background:var(--link)}',
    '.badge.browser i{background:var(--ok)}.badge.hybrid i{background:var(--gold)}',
    '.src{margin-top:10px;padding-top:8px;border-top:1px solid var(--line);font-size:13px;color:var(--fg2)}',
    '.src a{color:var(--link)}',
    '.chips{display:flex;flex-wrap:wrap;gap:8px}',
    '.chip{padding:7px 14px;border-radius:999px;border:1px solid var(--line);background:var(--card);cursor:pointer;font-size:14px;text-align:left}',
    '.chip:hover{border-color:var(--gold)}',
    '.typing{display:inline-flex;gap:4px;vertical-align:middle}.typing i{width:6px;height:6px;border-radius:50%;background:var(--fg2);opacity:.4}',
    '@media (prefers-reduced-motion:no-preference){.typing i{animation:kc-b 1s infinite}.typing i:nth-child(2){animation-delay:.15s}.typing i:nth-child(3){animation-delay:.3s}}',
    '@keyframes kc-b{0%,100%{opacity:.25}50%{opacity:1}}',
    '.caret::after{content:"";display:inline-block;width:7px;height:1em;margin-left:2px;vertical-align:-2px;background:var(--gold);opacity:.7}',
    '.foot{border-top:1px solid var(--line);padding:12px 14px 10px;background:var(--card)}',
    '.row{display:flex;gap:8px;align-items:flex-end}',
    'textarea{flex:1;min-width:0;resize:none;max-height:120px;min-height:46px;padding:11px 16px;border-radius:23px;border:1px solid var(--line);background:var(--bg);line-height:1.4}',
    'textarea:focus{border-color:var(--gold);outline:none;box-shadow:0 0 0 3px var(--soft)}',
    '.send{height:46px;padding:0 20px;border-radius:999px;border:1px solid #8f6320;background:var(--grad);color:#fff;cursor:pointer;flex:none}',
    '.send:hover{background:var(--grad-h)}.send:disabled{opacity:.45;cursor:not-allowed}',
    '.send.stop{background:var(--s3);border-color:var(--line);color:var(--fg)}',
    '.meta{display:flex;justify-content:space-between;gap:12px;margin-top:8px;font-size:12px;color:var(--fg2)}',
    '.meta a{color:var(--fg2)}',
    '.limit{display:flex;justify-content:space-between;gap:12px;margin:0 6px 6px;font-size:12px;color:var(--fg2)}',
    '.count{font-variant-numeric:tabular-nums}.count.over{color:var(--err)}',
    '.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}',
  ].join('');

  var ICON = {
    chat: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .8-1 1.5v.2"/><path d="M12 16.5h.01"/></svg>',
    close:
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    reset:
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/></svg>',
  };

  // ---------- Element ----------

  class KodiniChat extends HTMLElement {
    static get observedAttributes() {
      return ['lang', 'tool'];
    }
  }

  KodiniChat.prototype.connectedCallback = function () {
    if (this._ready) return;
    this._ready = true;
    var self = this;
    this.state = load();
    this.busy = null;
    this.root = this.attachShadow({ mode: 'open' });
    this.syncTheme();
    this.render();
    this.measure();
    this.setupAvoid();
    this._onResize = function () {
      self.measure();
      self.scheduleAvoid();
    };
    window.addEventListener('resize', this._onResize);
    if (window.ResizeObserver && this.parentElement) {
      this._ro = new ResizeObserver(this._onResize);
      this._ro.observe(this.parentElement);
    }
    this._mo = new MutationObserver(function () {
      self.syncTheme();
    });
    this._mo.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['data-theme', 'class'],
    });
    // Sprachumschalter der Seite: Ereignis „locale-changed“ und lang am <html>.
    this._onLocale = function (e) {
      var l = e && e.detail && e.detail.locale;
      if (l === 'de' || l === 'en') self._locale = l;
      if (!self.busy) self.render();
    };
    window.addEventListener('locale-changed', this._onLocale);
    this._lo = new MutationObserver(function () {
      if (!self.busy) self.render();
    });
    this._lo.observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
    if (window.matchMedia) {
      this._mq = window.matchMedia('(prefers-color-scheme: light)');
      if (this._mq.addEventListener)
        this._mq.addEventListener('change', function () {
          self.syncTheme();
        });
    }
  };

  KodiniChat.prototype.disconnectedCallback = function () {
    window.removeEventListener('resize', this._onResize);
    if (this._ro) this._ro.disconnect();
    if (this._mo) this._mo.disconnect();
    if (this._lo) this._lo.disconnect();
    window.removeEventListener('locale-changed', this._onLocale);
    if (this._avoidOff) this._avoidOff();
    if (this.busy) this.busy.abort();
  };

  KodiniChat.prototype.attributeChangedCallback = function () {
    if (this._ready) this.render();
  };

  KodiniChat.prototype.getLang = function () {
    var a = this.getAttribute('lang');
    if (a === 'de' || a === 'en') return a;
    if (this._locale) return this._locale;
    try {
      if (new URLSearchParams(location.search).get('lang') === 'en') return 'en';
    } catch {
      /* ohne URL-Zugriff weiter mit html lang */
    }
    return /^en/i.test(document.documentElement.lang || '') ? 'en' : 'de';
  };

  KodiniChat.prototype.t = function () {
    return T[this.getLang()];
  };

  /** Hell/dunkel wie die Seite: data-theme am <html>, sonst Systemeinstellung, sonst dunkel. */
  KodiniChat.prototype.syncTheme = function () {
    var dt = document.documentElement.getAttribute('data-theme');
    var light =
      dt === 'light' ||
      (!dt && document.documentElement.classList.contains('light')) ||
      (!dt && window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches);
    this.setAttribute('theme', light ? 'light' : 'dark');
  };

  KodiniChat.prototype.measure = function () {
    var abs = this.getAttribute('placement') === 'absolute' && this.parentElement;
    var w = abs ? this.parentElement.clientWidth : window.innerWidth;
    if (abs) {
      this.style.setProperty('--cw', this.parentElement.clientWidth + 'px');
      this.style.setProperty('--ch', this.parentElement.clientHeight + 'px');
    }
    this.toggleAttribute('compact', w < 600);
  };

  /** Startet die automatische Kollisionsvermeidung (siehe computeLift). */
  KodiniChat.prototype.setupAvoid = function () {
    var self = this;
    var bottom = parseFloat(this.getAttribute('bottom'));
    if (!isNaN(bottom) && bottom >= 0) {
      this.style.setProperty('--kc-lift', Math.round(bottom - BASE) + 'px');
      return;
    }
    if (this.getAttribute('avoid') === 'off' || this.getAttribute('placement') === 'absolute')
      return;
    if (typeof document.elementsFromPoint !== 'function') return;
    var onScroll = function () {
      self.scheduleAvoid();
    };
    window.addEventListener('scroll', onScroll, { passive: true, capture: true });
    var mo = new MutationObserver(onScroll);
    // Nur Einfügen/Entfernen von Knoten beobachten; Stiländerungen deckt der Takt unten ab.
    mo.observe(document.body, { childList: true, subtree: true });
    var timer = setInterval(function () {
      if (!document.hidden) self.scheduleAvoid();
    }, 1500);
    if (document.readyState !== 'complete')
      window.addEventListener('load', onScroll, { once: true });
    this._avoidOff = function () {
      window.removeEventListener('scroll', onScroll, { capture: true });
      mo.disconnect();
      clearInterval(timer);
      if (self._avoidFrame) cancelAnimationFrame(self._avoidFrame);
      if (self._avoidWait) clearTimeout(self._avoidWait);
    };
    this.scheduleAvoid();
  };

  KodiniChat.prototype.scheduleAvoid = function () {
    var self = this;
    if (!this._avoidOff || this._avoidFrame || this._avoidWait) return;
    // Höchstens alle 200 ms messen, damit belebte Seiten nicht ausgebremst werden.
    var wait = Math.max(0, 200 - (Date.now() - (this._avoidAt || 0)));
    this._avoidWait = setTimeout(function () {
      self._avoidWait = 0;
      self._avoidFrame = requestAnimationFrame(function () {
        self._avoidFrame = 0;
        self._avoidAt = Date.now();
        self.avoid();
      });
    }, wait);
  };

  KodiniChat.prototype.avoid = function () {
    var self = this;
    var btn = this.$('.launch');
    var b = btn ? btn.getBoundingClientRect() : null;
    var extra = [];
    var sel = this.getAttribute('avoid');
    if (sel) {
      try {
        extra = Array.prototype.slice.call(document.querySelectorAll(sel));
      } catch {
        /* ungültiger Selektor: nur automatische Erkennung */
      }
    }
    var lift = computeLift({
      doc: document,
      vw: document.documentElement.clientWidth || window.innerWidth,
      vh: window.innerHeight,
      // Bei offenem Fenster die Knopfgröße aus dem letzten geschlossenen Zustand verwenden.
      w: b && b.width ? b.width : this._btnW || 56,
      h: b && b.height ? b.height : this._btnH || 56,
      self: this,
      extra: extra,
      style: function (el) {
        return getComputedStyle(el);
      },
      rect: function (el) {
        return el.getBoundingClientRect();
      },
      hit: function (x, y) {
        return document.elementsFromPoint(x, y);
      },
    });
    if (b && b.width) {
      this._btnW = b.width;
      this._btnH = b.height;
    }
    if (lift !== this._lift) {
      this._lift = lift;
      self.style.setProperty('--kc-lift', lift + 'px');
      this.toggleAttribute('lifted', lift > 0);
    }
  };

  KodiniChat.prototype.render = function () {
    var t = this.t();
    var open = this.state.open;
    var focusInput =
      open && this.root.activeElement && this.root.activeElement.tagName === 'TEXTAREA';
    var draft = this.$ && this.$('textarea') ? this.$('textarea').value : '';
    this.root.innerHTML =
      '<style>' +
      CSS +
      '</style>' +
      (open
        ? '<section class="panel" role="dialog" aria-label="' +
          esc(t.title) +
          '">' +
          '<header class="head"><div class="mark">' +
          ICON.chat +
          '</div>' +
          '<div class="ttl"><b>' +
          esc(t.title) +
          '</b><small>' +
          esc(t.sub) +
          '</small></div>' +
          '<button class="icon" data-act="reset" title="' +
          esc(t.reset) +
          '" aria-label="' +
          esc(t.reset) +
          '">' +
          ICON.reset +
          '</button>' +
          '<button class="icon" data-act="close" title="' +
          esc(t.close) +
          '" aria-label="' +
          esc(t.close) +
          '">' +
          ICON.close +
          '</button></header>' +
          '<div class="log" role="log" aria-live="polite" aria-relevant="additions"></div>' +
          '<form class="foot"><div class="limit"><span>' +
          esc(t.limit) +
          '</span><span class="count"></span></div><div class="row"><label class="sr" for="kc-q">' +
          esc(t.placeholder) +
          '</label>' +
          '<textarea id="kc-q" rows="1" maxlength="' +
          (LIMIT + 50) +
          '" placeholder="' +
          esc(t.placeholder) +
          '"></textarea>' +
          '<button class="send" type="submit"></button></div>' +
          '<div class="meta"><span>' +
          esc(t.note) +
          ' <a href="' +
          t.privacyUrl +
          '" target="_blank" rel="noopener">' +
          esc(t.privacy) +
          '</a></span></div></form>' +
          '</section>'
        : '<button class="launch" data-act="open" aria-expanded="false" aria-label="' +
          esc(t.openLabel) +
          '">' +
          ICON.chat +
          '<span>' +
          esc(t.open) +
          '</span></button>');
    this.bind();
    if (open) {
      this.$('textarea').value = draft;
      this.drawLog();
      this.updateForm();
      if (focusInput || this._focusOnOpen) this.$('textarea').focus();
      this._focusOnOpen = false;
    }
  };

  KodiniChat.prototype.$ = function (sel) {
    return this.root.querySelector(sel);
  };

  KodiniChat.prototype.bind = function () {
    var self = this;
    this.root.querySelectorAll('[data-act]').forEach(function (b) {
      b.addEventListener('click', function () {
        self.act(b.getAttribute('data-act'));
      });
    });
    var form = this.$('form');
    if (!form) return;
    var q = this.$('textarea');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (self.busy) self.busy.abort();
      else self.ask(q.value);
    });
    q.addEventListener('input', function () {
      self.updateForm();
    });
    q.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
        e.preventDefault();
        if (!self.busy) self.ask(q.value);
      }
    });
    this.$('.panel').addEventListener('keydown', function (e) {
      if (e.key === 'Escape') self.act('close');
    });
  };

  KodiniChat.prototype.act = function (a) {
    if (a === 'open') {
      this.state.open = true;
      this._focusOnOpen = true;
    } else if (a === 'close') {
      if (this.busy) this.busy.abort();
      this.state.open = false;
    } else if (a === 'reset') {
      if (this.busy) this.busy.abort();
      this.state.turns = [];
      this._focusOnOpen = true;
    }
    save(this.state);
    this.render();
    if (a === 'close') this.$('.launch').focus();
  };

  KodiniChat.prototype.updateForm = function () {
    var q = this.$('textarea');
    if (!q) return;
    var t = this.t();
    var n = q.value.length;
    q.style.height = 'auto';
    q.style.height = Math.min(q.scrollHeight, 120) + 'px';
    var count = this.$('.count');
    count.textContent = n > LIMIT ? t.tooLong : n + ' / ' + LIMIT;
    count.classList.toggle('over', n > LIMIT);
    var send = this.$('.send');
    send.textContent = this.busy ? t.stop : t.send;
    send.classList.toggle('stop', !!this.busy);
    send.disabled = !this.busy && (!q.value.trim() || n > LIMIT);
  };

  /** Zeichnet den Verlauf neu (beim Öffnen und nach jeder Änderung einer Antwort). */
  KodiniChat.prototype.drawLog = function () {
    var self = this;
    var t = this.t();
    var log = this.$('.log');
    if (!log) return;
    var html = '<div class="msg bot note"><p>' + esc(t.hello) + '</p></div>';
    this.state.turns.forEach(function (turn) {
      html += '<div class="msg user">' + esc(turn.q) + '</div>';
      html += self.answerHtml(turn);
    });
    log.innerHTML = html;
    log.querySelectorAll('[data-q]').forEach(function (b) {
      b.addEventListener('click', function () {
        self.ask(b.getAttribute('data-q'));
      });
    });
    log.scrollTop = log.scrollHeight;
  };

  KodiniChat.prototype.answerHtml = function (turn) {
    var t = this.t();
    var cls = 'msg bot' + (turn.kind === 'error' || turn.kind === 'blocked' ? ' err' : '');
    var body = '';
    var tool = turn.tools && turn.tools[0];
    if (turn.kind === 'answer' && tool && tool.processing && t.proc[tool.processing]) {
      body +=
        '<div class="badge ' +
        tool.processing +
        '"><i></i>' +
        esc(tool.name) +
        ': ' +
        esc(t.proc[tool.processing]) +
        '</div>';
    }
    if (!turn.a && turn.pending) {
      body +=
        '<span class="typing" aria-hidden="true"><i></i><i></i><i></i></span><span class="sr">' +
        esc(t.thinking) +
        '</span>';
    } else {
      body +=
        '<div class="' + (turn.pending ? 'caret' : '') + '">' + renderMarkdown(turn.a) + '</div>';
    }
    if (turn.kind === 'clarify' && turn.tools && turn.tools.length && !turn.pending) {
      body +=
        '<div class="chips" style="margin-top:10px">' +
        turn.tools
          .map(function (c) {
            return (
              '<button type="button" class="chip" data-q="' +
              esc(turn.q + ' (' + c.name + ')') +
              '">' +
              esc(c.name) +
              '</button>'
            );
          })
          .join('') +
        '</div>';
    }
    if (turn.kind === 'answer' && !turn.pending && turn.sources && turn.sources.length) {
      body +=
        '<div class="src">' +
        esc(t.sources) +
        ': ' +
        turn.sources
          .slice(0, 3)
          .map(function (s) {
            return SITE.test(s.url)
              ? '<a href="' +
                  esc(s.url) +
                  '" target="_blank" rel="noopener">' +
                  esc(s.title) +
                  '</a>'
              : '';
          })
          .filter(Boolean)
          .join(' · ') +
        '</div>';
    }
    return (
      '<div class="' + cls + '"' + (turn.pending ? ' aria-busy="true"' : '') + '>' + body + '</div>'
    );
  };

  KodiniChat.prototype.ask = function (text) {
    var self = this;
    var t = this.t();
    var q = String(text || '').trim();
    if (!q || q.length > LIMIT || this.busy) return;
    var history = this.state.turns
      .filter(function (x) {
        return x.kind === 'answer' && x.a;
      })
      .slice(-3)
      .map(function (x) {
        return { q: x.q, a: x.a.slice(0, 1200) };
      });
    var turn = { q: q, a: '', kind: 'answer', pending: true, tools: [], sources: [] };
    this.state.turns.push(turn);
    var input = this.$('textarea');
    if (input) input.value = '';
    var ctrl = new AbortController();
    this.busy = ctrl;
    this.updateForm();
    this.drawLog();

    var body = { question: q, lang: this.getLang(), history: history };
    var tool = this.getAttribute('tool');
    if (tool === 'auto') tool = pathTool(location.pathname);
    if (tool) body.page_tool = tool;
    var transport =
      window.KodiniChatTransport || fetchTransport(this.getAttribute('api') || '/chat-api');
    var redraw = function () {
      self.drawLog();
    };
    var pendingFrame = 0;
    var schedule = function () {
      if (pendingFrame) return;
      pendingFrame = requestAnimationFrame(function () {
        pendingFrame = 0;
        redraw();
      });
    };

    Promise.resolve()
      .then(function () {
        return transport(
          body,
          function (e) {
            if (e.type === 'meta') {
              turn.kind = e.kind;
              turn.tools = e.tools || [];
              turn.sources = e.sources || [];
            } else if (e.type === 'delta') {
              turn.a += e.text;
            } else if (e.type === 'replace') {
              turn.a = e.text;
            } else if (e.type === 'done') {
              turn.kind = e.kind;
            } else if (e.type === 'error') {
              turn.kind = 'error';
              turn.a = e.message || t.network;
            }
            schedule();
          },
          ctrl.signal,
        );
      })
      .catch(function () {
        if (ctrl.signal.aborted) {
          turn.a = turn.a ? turn.a + '\n\n' + t.stopped : t.stopped;
          turn.kind = 'note';
        } else {
          turn.kind = 'error';
          turn.a = t.network;
        }
      })
      .then(function () {
        if (!turn.a) {
          turn.kind = 'error';
          turn.a = t.network;
        }
        turn.pending = false;
        self.busy = null;
        save(self.state);
        if (self.$('.log')) {
          self.drawLog();
          self.updateForm();
        }
      });
  };

  customElements.define('kodini-chat', KodiniChat);

  // Automatische Einbindung über das <script>-Tag.
  var script = document.currentScript;
  if (script && script.hasAttribute('data-api') && !script.hasAttribute('data-manual')) {
    var mount = function () {
      var el = document.createElement('kodini-chat');
      el.setAttribute('api', script.getAttribute('data-api'));
      if (script.getAttribute('data-tool'))
        el.setAttribute('tool', script.getAttribute('data-tool'));
      if (script.getAttribute('data-lang'))
        el.setAttribute('lang', script.getAttribute('data-lang'));
      ['avoid', 'bottom'].forEach(function (k) {
        if (script.hasAttribute('data-' + k)) el.setAttribute(k, script.getAttribute('data-' + k));
      });
      document.body.appendChild(el);
    };
    if (document.body) mount();
    else document.addEventListener('DOMContentLoaded', mount);
  }

  window.KodiniChat = {
    renderMarkdown: renderMarkdown,
    pathTool: pathTool,
    computeLift: computeLift,
    version: '2',
  };
})();
