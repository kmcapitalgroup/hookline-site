const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.join(__dirname, '..');
const source = fs.readFileSync(path.join(root, 'assets/redirect.js'), 'utf8');
const host = 'https://hookline.kmcpg.net';
const pages = [
    ['index.html', '/', 'fr'],
    ['en/index.html', '/en/', 'en'],
    ['mentions-legales/index.html', '/mentions-legales/', 'fr'],
    ['en/legal/index.html', '/en/legal/', 'en'],
];
function run(destination, pathname, search = '', hash = '') {
    let calls = [];
    vm.runInNewContext(source, {
        URL,
        document: { documentElement: { dataset: { destination } } },
        location: { pathname, search, hash, replace: value => calls.push(value) },
    });
    return calls;
}
for (const [file, dest, lang] of pages) {
    test(file + ' redirects exactly, preserves query and fragment, has fallback/canonical', () => {
        const html = fs.readFileSync(path.join(root, file), 'utf8');
        assert.match(html, new RegExp('<html lang="' + lang + '" data-destination="' + dest + '"'));
        assert.ok(html.includes('rel="canonical" href="' + host + dest + '"'));
        assert.ok(html.includes('hreflang="fr"'));
        assert.ok(html.includes('hreflang="en"'));
        assert.ok(html.includes('<noscript><meta http-equiv="refresh" content="0;url=' + host + dest + '">'));
        assert.ok(html.includes('<a href="' + host + dest + '">'));
        assert.ok(html.includes('src="/hookline-site/assets/redirect.js"'));
        const incoming = '/hookline-site' + dest;
        assert.deepEqual(run(dest, incoming, '?utm_source=x&ref=a%2Fb&ref=2', '#telecharger'), [host + dest + '?utm_source=x&ref=a%2Fb&ref=2#telecharger']);
        assert.deepEqual(run(dest, incoming, '', '#tarifs'), [host + dest + '#tarifs']);
        assert.deepEqual(run(dest, incoming, '', '#donnees'), [host + dest + '#donnees']);
    });
}
test('404 forwards old aliases and unknown paths while keeping a fixed origin', () => {
    const html = fs.readFileSync(path.join(root, '404.html'), 'utf8');
    assert.ok(html.includes('data-destination="legacy-path"'));
    assert.ok(html.includes('content="noindex, follow"'));
    for (const [from, to] of [
        ['index.html', '/'], ['en', '/en/'], ['en/index.html', '/en/'],
        ['mentions-legales', '/mentions-legales/'], ['mentions-legales/index.html', '/mentions-legales/'],
        ['en/legal', '/en/legal/'], ['en/legal/index.html', '/en/legal/'],
        ['old/path', '/old/path']
    ]) {
        assert.deepEqual(run('legacy-path', '/hookline-site/' + from, '?x=1', '#fragment'), [host + to + '?x=1#fragment']);
    }
    for (const malicious of ['//evil.example', '/%2f%2fevil.example', '/https://evil.example', '/\\evil.example', '/constructor', '/__proto__']) {
        const [result] = run('legacy-path', '/hookline-site' + malicious, '?next=https://evil.example', '#abc');
        assert.equal(new URL(result).origin, host);
    }
    assert.deepEqual(run('legacy-path', '/outside-the-site', '?q=1', '#f'), [host + '/?q=1#f']);
    assert.ok(html.includes('href="' + host + '/en/legal/"'));
    assert.ok(html.includes('href="' + host + '/mentions-legales/"'));
    assert.deepEqual(run('https://evil.example', '/hookline-site/'), []);
});
test('robots and sitemap use only the verified canonical domain', () => {
    const robots = fs.readFileSync(path.join(root, 'robots.txt'), 'utf8');
    const sitemap = fs.readFileSync(path.join(root, 'sitemap.xml'), 'utf8');
    assert.ok(robots.includes('Sitemap: ' + host + '/sitemap.xml'));
    assert.ok(sitemap.includes('<loc>' + host + '/</loc>'));
    assert.ok(sitemap.includes('<loc>' + host + '/en/</loc>'));
    assert.ok(!sitemap.includes('kmcapitalgroup.github.io'));
});
