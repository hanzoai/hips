import fs from 'node:fs';
import path from 'node:path';

// Keep published slugs routable without registering a second schema owner.
const directory = path.join(process.cwd(), 'operator-profiles');

export function operatorProfileSlugs() {
  return fs.readdirSync(directory).filter(name => /^hip-\d{4}-[a-z0-9-]+-crd\.md$/.test(name))
    .map(name => name.slice(0, -3)).sort();
}

function readProfile(name: string) {
  const markdown = fs.readFileSync(path.join(directory, name + '.md'), 'utf8');
  const [heading, ...body] = markdown.split('\n');
  return { title: heading.replace(/^# /, ''), content: body.join('\n') };
}

export function operatorProfile(slug: string[]) {
  if (slug.length !== 1 || !operatorProfileSlugs().includes(slug[0])) return null;
  return readProfile(slug[0]);
}

export function operatorProfileLinks() {
  return operatorProfileSlugs().map(slug => ({
    type: 'page' as const,
    name: readProfile(slug).title,
    url: `/docs/${slug}`,
  }));
}
