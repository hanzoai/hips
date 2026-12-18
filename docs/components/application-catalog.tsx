import Link from 'next/link';
import { ChevronDown } from 'lucide-react';
import catalog from '../../app-catalog.json';
import { source } from '@/lib/source';
import { statusClass } from '@/lib/status';

export function ApplicationCatalog() {
  const suites = new Map<string, typeof catalog.apps>();
  const pages = new Map(source.getAllPages().map(page => [Number(page.data.frontmatter.hip), page]));
  for (const app of catalog.apps) {
    const entries = suites.get(app.suite) ?? [];
    entries.push(app);
    suites.set(app.suite, entries);
  }
  const counts = new Map<string, number>();
  for (const app of catalog.apps) counts.set(app.status, (counts.get(app.status) ?? 0) + 1);
  return (
    <div className="mt-5 border-t border-border pt-5">
      <h4 className="text-lg font-semibold tracking-tight">{catalog.apps.length} applications. One operating system.</h4>
      <p className="mt-1 text-sm text-muted-foreground">{suites.size} suites · {Array.from(counts, ([status, count]) => `${count} listed ${status}`).join(' · ')}</p>
      <p className="my-4 text-xs text-muted-foreground">Catalog availability and HIP status are separate. Draft standards and beta entries do not establish production readiness.</p>
      <div className="grid gap-2 md:grid-cols-2 items-start">
        {Array.from(suites, ([suite, apps]) => (
          <details key={suite} className="group rounded-xl border border-border bg-background/50">
            <summary className="flex cursor-pointer list-none items-center gap-2 px-4 py-3 text-sm font-medium [&::-webkit-details-marker]:hidden">
              <span className="flex-1">{suite}</span>
              <span className="text-xs text-muted-foreground">{apps.length}</span>
              <ChevronDown className="size-4 text-muted-foreground group-open:rotate-180" aria-hidden="true" />
            </summary>
            <ul className="divide-y divide-border border-t border-border">
              {apps.map(app => {
                const hip = pages.get(Number(app.hip.replace('HIP-', '')));
                if (!hip) throw new Error(`Catalog entry ${app.id} references missing ${app.hip}`);
                const status = hip.data.frontmatter.status;
                return (
                  <li key={app.id} className="px-4 py-3">
                    <Link href={`/docs/${hip.slug.join('/')}`} className="text-sm font-medium hover:underline">{app.name}</Link>
                    <p className="mt-1 text-xs text-muted-foreground">{app.summary}</p>
                    <div className="mt-2 flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
                      <span className="font-mono">{app.hip}</span>
                      {status && <span className={statusClass(status)}>HIP: {status}</span>}
                      <span>App: {app.status}</span>
                    </div>
                  </li>
                );
              })}
            </ul>
          </details>
        ))}
      </div>
      <div className="mt-5 flex flex-wrap gap-5 text-sm">
        <a href="https://factory.hanzo.ai/hanzoai/hips/src/branch/main/app-catalog.json" className="font-medium hover:underline">Canonical catalog ↗</a>
        <a href="https://hanzo.ai" className="text-muted-foreground hover:text-foreground">Explore Hanzo ↗</a>
      </div>
    </div>
  );
}
