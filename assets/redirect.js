/* Legacy GitHub Pages links: the real Hookline site is on its dedicated host. */
(function () {
  'use strict';
  var destination = document.documentElement.dataset.destination;
  var target = new URL('https://hookline.kmcpg.net/');
  if (destination === 'legacy-path') {
    // GitHub Pages serves 404.html at the original requested path.
    // Assign pathname, never resolve the incoming URL as an origin.
    var prefix = '/hookline-site/';
    var pathname = location.pathname;
    target.pathname = pathname.indexOf(prefix) === 0 ? '/' + pathname.slice(prefix.length) : '/';
    var aliases = {
      '/index.html': '/',
      '/en': '/en/',
      '/en/index.html': '/en/',
      '/mentions-legales': '/mentions-legales/',
      '/mentions-legales/index.html': '/mentions-legales/',
      '/en/legal': '/en/legal/',
      '/en/legal/index.html': '/en/legal/'
    };
    if (Object.prototype.hasOwnProperty.call(aliases, target.pathname)) target.pathname = aliases[target.pathname];
  } else {
    // Each legacy page defines its own fixed destination.
    if (['/', '/en/', '/mentions-legales/', '/en/legal/'].indexOf(destination) < 0) return;
    target.pathname = destination;
  }
  target.search = location.search;
  target.hash = location.hash;
  location.replace(target.href);
})();
