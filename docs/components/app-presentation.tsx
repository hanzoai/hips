import * as Icons from 'lucide-react';
import type { ComponentType } from 'react';
import catalog from '../../app-catalog.json';

export function AppPresentation({ hip }: { hip: number }) {
  const app = catalog.apps.find(a => Number(a.hip.slice(4)) === hip);
  if (!app) return null;
  const Glyph = (Icons as unknown as Record<string, ComponentType<{className?: string; 'aria-hidden'?: boolean}>>)[app.presentation.icon_glyph] ?? Icons.Box;
  return <aside aria-label="Application presentation" className="mb-8 rounded-2xl border border-border p-5 bg-card">
    <div className="flex gap-4 items-start"><div className="rounded-xl bg-muted p-3"><Glyph className="size-7" aria-hidden={true}/></div><div><p className="text-xs text-muted-foreground">{app.name} · {app.suite}</p><h2 className="text-xl font-semibold">{app.presentation.tagline}</h2><p className="mt-2 text-sm">{app.presentation.description}</p></div></div>
    <p className="mt-4 text-xs text-muted-foreground">Category references: {app.presentation.alternatives.join(', ')}. Not a feature-parity claim. App catalog status: {app.status}. Presentation and backend mappings are proposed.</p>
    <p className="mt-2 text-xs text-muted-foreground">Candidate Cloud subsystems: {app.runtime.backend_capability_candidates.join(', ')}</p>
    <div className="mt-4 flex flex-wrap gap-4 text-sm"><a className="underline" href={catalog.directory.canonical_url}>Application directory</a><a className="underline" href={app.site_url}>Product</a><a className="underline" href={`https://hanzo.app/${app.id}?contribute=1`}>Contribute</a></div>
  </aside>;
}
