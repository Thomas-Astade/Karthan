'use strict';
(() => {
    const form = document.getElementById('site-search');
    const input = document.getElementById('search-query');
    const status = document.getElementById('search-status');
    const results = document.getElementById('search-results');
    const german = document.documentElement.lang === 'de';
    const normalize = value => value.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase().replace(/ß/g, 'ss');
    const records = window.karthanSearchIndex || [];

    // Keep a mapping from normalized text back to the original characters.
    function ranges(text, words) {
        let folded = '';
        const starts = [], ends = [];
        for (const part of text.matchAll(/\P{M}\p{M}*|\p{M}+/gu)) {
            const value = normalize(part[0]);
            folded += value;
            for (let i = 0; i < value.length; i++) {
                starts.push(part.index);
                ends.push(part.index + part[0].length);
            }
        }
        const hits = [];
        for (const word of words) {
            for (let at = folded.indexOf(word); at >= 0; at = folded.indexOf(word, at + word.length)) {
                hits.push([starts[at], ends[at + word.length - 1]]);
            }
        }
        hits.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
        const merged = [];
        for (const hit of hits) {
            const previous = merged[merged.length - 1];
            if (previous && hit[0] <= previous[1]) previous[1] = Math.max(previous[1], hit[1]);
            else merged.push(hit);
        }
        return merged;
    }

    function highlight(node, text, hits, start = 0, end = text.length) {
        let cursor = start;
        if (start > 0) node.append('… ');
        for (const [a, b] of hits) {
            if (b <= start || a >= end) continue;
            const left = Math.max(a, start), right = Math.min(b, end);
            node.append(text.slice(cursor, left));
            const mark = document.createElement('mark');
            mark.textContent = text.slice(left, right);
            node.append(mark);
            cursor = right;
        }
        node.append(text.slice(cursor, end));
        if (end < text.length) node.append(' …');
    }

    function excerpt(text, hits) {
        const first = hits[0] || [0, 0];
        let start = Math.max(0, first[0] - 70);
        while (start > 0 && !/\s/u.test(text[start - 1])) start--;
        let end = Math.min(text.length, Math.max(first[1], start + 240));
        while (end < text.length && !/\s/u.test(text[end])) end++;
        return [start, end];
    }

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
        status.textContent = german ? matches.length + ' Treffer' : matches.length + (matches.length === 1 ? ' result' : ' results');
        for (const {record} of matches) {
            const item = document.createElement('li');
            item.className = 'source-card';
            const link = document.createElement('a');
            const hits = ranges(record.text, words);
            const first = hits[0];
            const section = first && (record.sections || []).filter(s => s.offset <= first[0]).pop();
            link.href = record.url + (section ? '#' + encodeURIComponent(section.id) : '');
            highlight(link, record.title, ranges(record.title, words));
            item.append(link);
            const snippet = document.createElement('p');
            highlight(snippet, record.text, hits, ...excerpt(record.text, hits));
            item.append(snippet);
            results.append(item);
        }
    }
    form.addEventListener('submit', event => { event.preventDefault(); search(); });
})();
