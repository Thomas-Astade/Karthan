'use strict';
(() => {
    const form = document.getElementById('site-search');
    const input = document.getElementById('search-query');
    const status = document.getElementById('search-status');
    const results = document.getElementById('search-results');
    const german = document.documentElement.lang === 'de';
    const normalize = value => value.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase().replace(/ß/g, 'ss');
    const records = window.karthanSearchIndex || [];
    function search() {
        results.replaceChildren();
        const words = [...new Set(normalize(input.value.trim()).split(/\s+/).filter(Boolean))];
        if (!words.length) {
            status.textContent = german ? 'Bitte Suchbegriffe eingeben.' : 'Enter search terms.';
            return;
        }
        const matches = [];
        for (const record of records) {
            const title = normalize(record.title);
            const body = normalize(record.text);
            if (!words.every(word => title.includes(word) || body.includes(word))) continue;
            const score = words.reduce((sum, word) => sum + (title.includes(word) ? 5 : 0) + (body.includes(word) ? 1 : 0), 0);
            matches.push({record, score});
        }
        matches.sort((a, b) => b.score - a.score || a.record.title.localeCompare(b.record.title, german ? 'de' : 'en'));
        status.textContent = german ? matches.length + ' Treffer' : matches.length + ' results';
        for (const {record} of matches) {
            const item = document.createElement('li');
            const link = document.createElement('a');
            link.href = record.url;
            link.textContent = record.title;
            item.append(link);
            const snippet = document.createElement('p');
            const body = normalize(record.text);
            const hit = words.map(word => body.indexOf(word)).filter(index => index >= 0);
            const start = Math.max(0, (hit.length ? Math.min(...hit) : 0) - 70);
            snippet.textContent = (start ? '…' : '') + record.text.slice(start, start + 240) + (record.text.length > start + 240 ? '…' : '');
            item.append(snippet);
            results.append(item);
        }
    }
    form.addEventListener('submit', event => { event.preventDefault(); search(); });
})();
