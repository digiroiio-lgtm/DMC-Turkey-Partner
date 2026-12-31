/* Optional analytics is blocked until the visitor accepts it. */
(function () {
  "use strict";
  var script = document.currentScript;
  var gaId = script.dataset.ga4 || "";
  var gtmId = script.dataset.gtm || "";
  var key = "dmc_cookie_choice_v1";
  var lifetime = 180 * 24 * 60 * 60 * 1000;
  var choice = null;
  // Only the live site reports to GA4: preview deployments, local test servers and translation
  // proxies stay out of the data.
  var LIVE_HOST = /^(?:www\.)?dmcturkeypartner\.com$/;
  // Event parameters named like campaign fields overwrite the session's traffic source in GA4
  // (form events used to send source/campaign, which showed up as "Unassigned" traffic). They are
  // renamed before sending; landing UTMs are already read by GA4 from the page URL.
  var RESERVED = { source: "form_source", medium: "form_medium", campaign: "form_campaign", term: "form_term", content: "form_content" };
  function safeParams(params) {
    var out = {};
    Object.keys(params).forEach(function (name) {
      var target = RESERVED[name] ||
        (/^utm_/.test(name) ? "lead_" + name : /^campaign_/.test(name) ? "promo_" + name.slice(9) : name);
      out[target] = params[name];
    });
    return out;
  }
  var loaded = false;
  var banner;
  var returnFocus;

  function readChoice() {
    try {
      var saved = JSON.parse(localStorage.getItem(key));
      return saved && saved.version === 1 && typeof saved.analytics === "boolean" &&
        typeof saved.savedAt === "number" && saved.savedAt <= Date.now() &&
        Date.now() - saved.savedAt < lifetime ? saved.analytics : null;
    } catch (error) { return null; }
  }

  function clearOptionalStorage() {
    try {
      sessionStorage.removeItem("proposal_campaign");
      sessionStorage.removeItem("proposal_landing_page");
    } catch (error) { /* Storage may be disabled. */ }
    document.cookie.split(";").forEach(function (cookie) {
      var name = cookie.split("=")[0].trim();
      if (!/^_ga(?:_|$)|^_gid$|^_gat/.test(name)) { return; }
      var expiry = name + "=; Max-Age=0; path=/; SameSite=Lax";
      document.cookie = expiry;
      var host = location.hostname.split(".");
      for (var i = 0; i < host.length - 1; i++) {
        var domain = host.slice(i).join(".");
        document.cookie = expiry + "; domain=" + domain;
        document.cookie = expiry + "; domain=." + domain;
      }
    });
  }

  function safeUrl(value) {
    try { var url = new URL(value, location.origin); return url.origin + url.pathname; }
    catch (error) { return ""; }
  }

  function startAnalytics() {
    if (choice !== true || loaded || (!gaId && !gtmId) || !LIVE_HOST.test(location.hostname)) { return; }
    loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("consent", "default", { analytics_storage: "denied", ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied" });
    window.gtag("consent", "update", { analytics_storage: "granted" });
    var tag = document.createElement("script");
    tag.async = true;
    if (gtmId) {
      window.dataLayer.push({ "gtm.start": Date.now(), event: "gtm.js" });
      tag.src = "https://www.googletagmanager.com/gtm.js?id=" + encodeURIComponent(gtmId);
    } else {
      window["ga-disable-" + gaId] = false;
      window.gtag("js", new Date());
      window.gtag("config", gaId, { allow_google_signals: false, allow_ad_personalization_signals: false,
        page_location: safeUrl(location.href), page_referrer: safeUrl(document.referrer),
        // Language of the page (en, de, pl, tr, cs), for comparing the translated sections.
        page_language: (document.documentElement.lang || "en").slice(0, 2) });
      tag.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(gaId);
    }
    document.head.appendChild(tag);
  }

  function hideBanner() {
    banner.hidden = true;
    if (returnFocus) { returnFocus.focus(); returnFocus = null; }
  }

  function saveChoice(accepted) {
    choice = accepted;
    try { localStorage.setItem(key, JSON.stringify({ version: 1, analytics: accepted, savedAt: Date.now() })); }
    catch (error) { /* The current-page choice still applies. */ }
    if (accepted) { startAnalytics(); }
    else {
      window["ga-disable-" + gaId] = true;
      clearOptionalStorage();
      window.dataLayer = [];
      // Unload a tag that was already accepted on this page.
      if (loaded) { location.reload(); return; }
    }
    hideBanner();
    window.dispatchEvent(new CustomEvent("dmc:consent-choice"));
  }

  window.dmcPrivacy = {
    analyticsAllowed: function () { return choice === true; },
    hasChoice: function () { return choice !== null; },
    trackEvent: function (name, params) {
      if (choice !== true) { return; }
      var clean = safeParams(params || {});
      ["page_location", "page_referrer", "landing_page", "submission_page"].forEach(function (field) {
        if (clean[field]) { clean[field] = safeUrl(clean[field]); }
      });
      if (gtmId) { window.dataLayer.push(Object.assign({ event: name }, clean)); }
      else if (typeof window.gtag === "function") { window.gtag("event", name, clean); }
    }
  };

  choice = readChoice();
  if (choice === true) { startAnalytics(); }
  else { clearOptionalStorage(); }

  banner = document.createElement("section");
  banner.className = "cookie-banner";
  banner.setAttribute("aria-labelledby", "cookie-banner-title");
  banner.hidden = choice !== null;
  var BANNER_LANG = document.documentElement.lang;
  var BANNER_TEXTS = {
    de: {
      title: "Ihre Datenschutz-Einstellungen",
      body: "Wir verwenden notwendige Speicherung f\u00fcr Ihre Einstellungen und angeforderte Funktionen. Mit Ihrer Erlaubnis hilft uns Google Analytics, die Nutzung der Website zu verstehen. Sie k\u00f6nnen die Website nutzen und eine Anfrage senden, auch ohne Analyse.",
      cookies: "Cookie-Richtlinie (Englisch)",
      privacy: "Datenschutzerkl\u00e4rung (Englisch)",
      reject: "Optionale Analyse ablehnen",
      accept: "Optionale Analyse akzeptieren"
    },
    cs: {
      title: "Va\u0161e nastaven\u00ed soukrom\u00ed",
      body: "Pou\u017e\u00edv\u00e1me nezbytn\u00e9 \u00fachovn\u00ed pro Va\u0161e preference a po\u017eadovan\u00e9 funkce. S Va\u0161\u00edm souhlasem n\u00e1m Google Analytics pom\u00e1h\u00e1 pochopit, jak se web pou\u017e\u00edv\u00e1. Web m\u016f\u017eete pou\u017e\u00edvat a odeslat popt\u00e1vku i bez analytiky.",
      cookies: "Z\u00e1sady cookies",
      privacy: "Z\u00e1sady ochrany osobn\u00edch \u00fadaj\u016f",
      reject: "Odm\u00edtnout volitelnou analytiku",
      accept: "Povolit volitelnou analytiku",
      cookiesHref: "/cs/zasady-cookies/",
      privacyHref: "/cs/zasady-ochrany-osobnich-udaju/"
    },
    pl: {
      title: "Twoje ustawienia prywatno\u015bci",
      body: "U\u017cywamy niezb\u0119dnej pami\u0119ci dla Twoich ustawie\u0144 i wybranych funkcji. Za Twoj\u0105 zgod\u0105 Google Analytics pomaga nam zrozumie\u0107 korzystanie ze strony. Ze strony i formularza mo\u017cna korzysta\u0107 tak\u017ce bez analityki.",
      cookies: "Polityka cookies (po angielsku)",
      privacy: "Polityka prywatno\u015bci (po angielsku)",
      reject: "Odrzu\u0107 opcjonaln\u0105 analityk\u0119",
      accept: "Akceptuj opcjonaln\u0105 analityk\u0119"
    },
    tr: {
      title: "Gizlilik tercihleriniz",
      body: "Tercihleriniz ve talep etti\u011finiz \u00f6zellikler i\u00e7in zorunlu depolama kullan\u0131yoruz. \u0130zin verirseniz Google Analytics sitenin nas\u0131l kullan\u0131ld\u0131\u011f\u0131n\u0131 anlamam\u0131za yard\u0131mc\u0131 olur. Siteyi analitik olmadan da kullanabilir ve talep g\u00f6nderebilirsiniz.",
      cookies: "\u00c7erez Politikas\u0131 (\u0130ngilizce)",
      privacy: "Gizlilik Politikas\u0131 (\u0130ngilizce)",
      reject: "\u0130ste\u011fe ba\u011fl\u0131 analiti\u011fi reddet",
      accept: "\u0130ste\u011fe ba\u011fl\u0131 analiti\u011fi kabul et"
    }
  };
  var BANNER_TEXT = BANNER_TEXTS[BANNER_LANG] || {
    title: "Your privacy choices",
    body: "We use essential storage for your preferences and requested features. With your permission, Google Analytics helps us understand site use. You can use the site and send a brief without analytics.",
    cookies: "Cookie Policy",
    privacy: "Privacy Policy",
    reject: "Reject optional analytics",
    accept: "Accept optional analytics"
  };
  banner.innerHTML = '<div><h2 id="cookie-banner-title">' + BANNER_TEXT.title + '</h2>' +
    '<p>' + BANNER_TEXT.body + '</p>' +
    '<a href="' + (BANNER_TEXT.cookiesHref || "/cookie-policy/") + '">' + BANNER_TEXT.cookies + '</a> \u00b7 <a href="' + (BANNER_TEXT.privacyHref || "/privacy-policy/") + '">' + BANNER_TEXT.privacy + '</a></div>' +
    '<div class="cookie-banner__actions"><button type="button" class="btn btn--ghost" data-cookie-reject>' + BANNER_TEXT.reject + '</button>' +
    '<button type="button" class="btn btn--ghost" data-cookie-accept>' + BANNER_TEXT.accept + '</button></div>';
  document.body.appendChild(banner);
  banner.querySelector("[data-cookie-reject]").addEventListener("click", function () { saveChoice(false); });
  banner.querySelector("[data-cookie-accept]").addEventListener("click", function () { saveChoice(true); });
  document.querySelectorAll("[data-cookie-settings]").forEach(function (button) {
    button.addEventListener("click", function () {
      returnFocus = button;
      banner.hidden = false;
      banner.querySelector("[data-cookie-reject]").focus();
    });
  });
  banner.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && choice !== null) { hideBanner(); }
  });
  window.addEventListener("storage", function (event) {
    if (event.key !== key) { return; }
    var next = readChoice();
    if (choice === true && next !== true) {
      choice = next;
      window["ga-disable-" + gaId] = true;
      clearOptionalStorage();
      location.reload();
    } else {
      choice = next;
      banner.hidden = next !== null;
      if (next === true) { startAnalytics(); }
    }
  });
})();
