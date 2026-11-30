// Cookie consent for Google Analytics. GA is not loaded, and sets no cookies,
// until the visitor accepts. The choice is kept in localStorage; a "Cookie
// settings" link in the footer (any element with data-consent-settings)
// reopens the banner so the visitor can change it.
(function () {
  var GA_ID = 'G-0VLV5VB04V';
  var KEY = 'fvjobs-analytics-consent';

  function read() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function save(value) {
    try { localStorage.setItem(KEY, value); } catch (e) { /* private mode: ask again next visit */ }
  }

  var loaded = false;
  function loadAnalytics() {
    window['ga-disable-' + GA_ID] = false;
    if (loaded) return;
    loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', GA_ID);
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
    document.head.appendChild(s);
  }

  // Withdrawing consent: stop this page sending hits and delete GA's cookies.
  function stopAnalytics() {
    window['ga-disable-' + GA_ID] = true;
    var host = location.hostname;
    var domains = ['', host, '.' + host];
    var parts = host.split('.');
    if (parts.length > 2) domains.push('.' + parts.slice(-2).join('.'));
    document.cookie.split(';').forEach(function (c) {
      var name = c.split('=')[0].trim();
      if (name !== '_ga' && name.indexOf('_ga_') !== 0) return;
      domains.forEach(function (d) {
        document.cookie = name + '=; Max-Age=0; path=/' + (d ? '; domain=' + d : '');
      });
    });
  }

  var banner;
  function hide() { if (banner) banner.hidden = true; }
  // Focus moves to the banner only when the visitor opened it, never on load.
  function show(focus) {
    if (!banner) {
      banner = document.createElement('section');
      banner.className = 'consent';
      banner.setAttribute('aria-label', 'Cookie consent');
      banner.innerHTML =
        '<p>FVjobs would like to use Google Analytics cookies to count visits and see ' +
        'which pages help. Nothing is set unless you accept, and the board works ' +
        'the same either way.</p>' +
        '<div class="consent-actions">' +
        '<button type="button" data-choice="granted">Accept</button>' +
        '<button type="button" data-choice="denied">Decline</button>' +
        '</div>';
      banner.addEventListener('click', function (e) {
        var choice = e.target.getAttribute && e.target.getAttribute('data-choice');
        if (!choice) return;
        save(choice);
        if (choice === 'granted') loadAnalytics(); else stopAnalytics();
        hide();
      });
      document.body.appendChild(banner);
    }
    banner.hidden = false;
    if (focus) banner.querySelector('button').focus({ preventScroll: true });
  }

  function init() {
    var choice = read();
    if (choice === 'granted') loadAnalytics();
    else if (choice !== 'denied') show(false);
    document.addEventListener('click', function (e) {
      var link = e.target.closest && e.target.closest('[data-consent-settings]');
      if (!link) return;
      e.preventDefault();
      show(true);
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
