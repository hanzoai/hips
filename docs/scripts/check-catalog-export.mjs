// Run from docs/ after the static export. Keep guides out of proposal counts.
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';

const read = file => readFileSync(file, 'utf8');
const json = file => JSON.parse(read(file));
const catalog = json('../app-catalog.json');
const spent = json('../spent.json');
const search = json('out/search-index.json');
const visible = read('out/index.html').replace(/<script[\s\S]*?<\/script>/g, '').replaceAll('<!-- -->', '');
const hips = readdirSync('../HIPs').filter(file => /^hip-\d+.*\.md$/.test(file));
const guides = readdirSync('operator-profiles').filter(file => file.endsWith('.md'));
const directory = read('out/docs/category/operator/index.html');

assert.equal(catalog.apps.length, catalog.initial_count);
assert.ok(visible.includes('>' + catalog.initial_count + ' applications.'), 'catalog heading');
assert.ok(visible.includes('Explore the ' + catalog.initial_count + ' apps'), 'catalog link');
assert.ok(visible.includes('>' + hips.length + ' Proposals'), 'proposal count');

const byURL = new Map(search.map(item => [item.url, item]));
assert.equal(byURL.size, search.length, 'duplicate search URL');
assert.equal(byURL.size, hips.length + guides.length);
for (const file of hips) {
  const slug = file.slice(0, -3);
  const item = byURL.get('/docs/' + slug);
  assert.ok(item && item.structuredData.type !== 'Guide', slug);
}
for (const file of guides) {
  const slug = file.slice(0, -3);
  const number = Number(slug.split('-')[1]);
  const url = '/docs/' + slug;
  assert.ok(spent[number], 'unreserved guide ID ' + number);
  assert.equal(byURL.get(url)?.structuredData.type, 'Guide', slug);
  assert.ok(directory.includes('href="' + url + '"') || directory.includes('href="' + url + '/"'), slug);
  const title = read('operator-profiles/' + file).split('\n')[0].replace(/^# /, '');
  assert.ok(read('out' + url + '/index.html').includes('>' + title + '</h1>'), slug);
}
console.log(hips.length + ' proposals, ' + guides.length + ' guides, ' + catalog.apps.length + ' applications');
