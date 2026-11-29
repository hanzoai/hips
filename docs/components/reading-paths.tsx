import Link from 'next/link';
import { source } from '@/lib/source';
import { statusClass } from '@/lib/status';
import { ApplicationCatalog } from '@/components/application-catalog';

export function ReadingPaths() {
  const paths = source.getReadingPaths();
  return (
    <section className="mb-12" aria-labelledby="reading-paths-heading">
      <h2 id="reading-paths-heading" className="text-2xl font-bold mb-2">Learn the system</h2>
      <p className="text-sm text-muted-foreground mb-6">Follow a guided conceptual sequence or jump to the layer you are building. HIP numbers stay permanent; draft standards are proposed implementation targets, not shipped features.</p>
      <div className="grid gap-4 md:grid-cols-2">
        {paths.map(path => (
          <section key={path.title} id={path.hips.includes(1418) ? "application-ecosystem" : undefined} className={`rounded-2xl border border-border bg-card p-5 sm:p-6 scroll-mt-24 ${path.hips.includes(1418) ? "md:col-span-2" : ""}`}>
            <h3 className="font-semibold mb-1">{path.title}</h3>
            <p className="text-sm text-muted-foreground mb-3">{path.description}</p>
            <ul className="space-y-2">
              {path.pages.map(hip => (
                <li key={hip.file}>
                  <Link href={`/docs/${hip.slug.join('/')}`} className="flex items-start gap-2 text-sm hover:text-primary">
                    <span className="font-mono shrink-0 text-muted-foreground">HIP-{String(hip.data.frontmatter.hip).padStart(4, '0')}</span>
                    <span className="flex-1">{hip.data.title}</span>
                    {hip.data.frontmatter.status && <span className={`text-xs shrink-0 ${statusClass(hip.data.frontmatter.status)}`}>{hip.data.frontmatter.status}</span>}
                  </Link>
                </li>
              ))}
            </ul>
            {path.hips.includes(1418) && <ApplicationCatalog />}
          </section>
        ))}
      </div>
    </section>
  );
}
