import Link from 'next/link';
import { BookOpen, ExternalLink, FileText, ArrowRight, FileCode } from 'lucide-react';
import { HomeHeader } from '@/components/home-header';
import { DocsFooter } from '@/components/docs-footer';
import { source } from '@/lib/source';
import { PAPER_GROUPS, RESEARCH_PAPERS, getPaperStats } from '@/lib/papers';

export const metadata = {
  title: 'Research Papers',
  description:
    'Hanzo AI research papers and engineering reports organized across 8 research pillars and cross-linked to their governing Hanzo Improvement Proposals (HIPs).',
};

export default function ResearchPapersPage() {
  const allPages = source.getAllPages();
  const hipSlugByNum = new Map<number, { slug: string; title: string }>();
  for (const page of allPages) {
    const num = Number(page.data.frontmatter.hip);
    if (!Number.isNaN(num)) {
      hipSlugByNum.set(num, {
        slug: `hip-${String(num).padStart(4, '0')}`,
        title: page.data.title,
      });
    }
  }

  const stats = getPaperStats();

  return (
    <main className="min-h-screen flex flex-col">
      <HomeHeader />

      {/* Hero */}
      <section className="py-16 md:py-24 border-b border-border bg-muted/20">
        <div className="container max-w-6xl mx-auto px-4">
          <div className="max-w-3xl">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-primary/10 text-primary text-sm mb-6">
              <BookOpen className="size-4" />
              <span>{stats.total} Research Papers · {stats.pillars} Pillars · {stats.linkedHips} Governing HIPs</span>
            </div>
            <h1 className="text-4xl md:text-5xl font-bold tracking-tight mb-4">
              Hanzo Research Papers
            </h1>
            <p className="text-lg text-muted-foreground mb-8">
              Technical papers, measured benchmarks, and engineering reports published on{' '}
              <a
                href="https://papers.hanzo.ai"
                target="_blank"
                rel="noopener noreferrer"
                className="text-foreground underline underline-offset-4 hover:text-primary"
              >
                papers.hanzo.ai
              </a>
              , mapped directly to the Hanzo Improvement Proposals (HIPs) that govern each subsystem.
            </p>
            <div className="flex flex-wrap gap-3">
              <a
                href="https://papers.hanzo.ai"
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 px-5 py-2.5 rounded-full bg-foreground text-background text-sm font-medium hover:bg-foreground/90 transition-colors"
              >
                Visit papers.hanzo.ai
                <ExternalLink className="size-4" />
              </a>
              <Link
                href="/docs"
                className="inline-flex items-center gap-2 px-5 py-2.5 rounded-full border border-border text-sm font-medium hover:bg-muted transition-colors"
              >
                Browse all HIPs
                <ArrowRight className="size-4" />
              </Link>
            </div>
          </div>

          {/* Summary Stats */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-12">
            <div className="rounded-xl border border-border bg-card p-4">
              <div className="text-2xl font-bold">{stats.total}</div>
              <div className="text-xs text-muted-foreground mt-1">Total Papers</div>
            </div>
            <div className="rounded-xl border border-border bg-card p-4">
              <div className="text-2xl font-bold text-emerald-500">{stats.published}</div>
              <div className="text-xs text-muted-foreground mt-1">Published</div>
            </div>
            <div className="rounded-xl border border-border bg-card p-4">
              <div className="text-2xl font-bold text-purple-500">{stats.pillars}</div>
              <div className="text-xs text-muted-foreground mt-1">Research Pillars</div>
            </div>
            <div className="rounded-xl border border-border bg-card p-4">
              <div className="text-2xl font-bold text-blue-500">{stats.linkedHips}</div>
              <div className="text-xs text-muted-foreground mt-1">Cross-Linked HIPs</div>
            </div>
          </div>
        </div>
      </section>

      {/* Quick Pillar Navigation */}
      <nav aria-label="Research pillars" className="border-b border-border bg-background/80 backdrop-blur">
        <div className="container max-w-6xl mx-auto px-4 py-4 flex flex-wrap gap-2">
          {PAPER_GROUPS.map((group) => {
            const count = RESEARCH_PAPERS.filter((p) => p.group === group.id).length;
            return (
              <a
                key={group.id}
                href={`#${group.id}`}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full border border-border text-xs font-medium text-muted-foreground hover:text-foreground hover:border-foreground/30 transition-colors"
              >
                <span>{group.title}</span>
                <span className="text-muted-foreground/70">({count})</span>
              </a>
            );
          })}
        </div>
      </nav>

      {/* Paper Groups */}
      <div className="container max-w-6xl mx-auto px-4 py-12 space-y-16 flex-1">
        {PAPER_GROUPS.map((group) => {
          const papers = RESEARCH_PAPERS.filter((p) => p.group === group.id);
          return (
            <section key={group.id} id={group.id} className="scroll-mt-24">
              <div className="mb-6">
                <div className="flex items-baseline gap-3 mb-2">
                  <h2 className="text-2xl font-bold">{group.title}</h2>
                  <span className="text-xs font-mono px-2 py-0.5 rounded-full bg-muted text-muted-foreground">
                    {papers.length} {papers.length === 1 ? 'paper' : 'papers'}
                  </span>
                </div>
                <p className="text-sm text-muted-foreground max-w-3xl">{group.description}</p>
              </div>

              <div className="overflow-x-auto rounded-xl border border-border bg-card">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="border-b border-border bg-muted/40 text-xs uppercase tracking-wider text-muted-foreground">
                      <th className="py-3 px-4 font-semibold">Paper</th>
                      <th className="py-3 px-4 font-semibold whitespace-nowrap">Status</th>
                      <th className="py-3 px-4 font-semibold">Governing HIPs</th>
                      <th className="py-3 px-4 font-semibold text-right whitespace-nowrap">Links</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border text-sm">
                    {papers.map((paper) => (
                      <tr key={paper.id} className="hover:bg-muted/20 transition-colors align-top">
                        <td className="py-4 px-4 max-w-xl">
                          <div className="flex flex-wrap items-center gap-2 mb-1">
                            {paper.series && (
                              <span className="text-xs font-mono px-2 py-0.5 rounded bg-primary/10 text-primary">
                                {paper.series}
                              </span>
                            )}
                            <span className="text-xs text-muted-foreground font-mono">
                              {paper.date}
                            </span>
                            {paper.pages && (
                              <span className="text-xs text-muted-foreground font-mono">
                                · {paper.pages} pp.
                              </span>
                            )}
                          </div>
                          <a
                            href={paper.pageUrl}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="font-semibold text-foreground hover:text-primary transition-colors inline-flex items-baseline gap-1.5"
                          >
                            <span>{paper.title}</span>
                          </a>
                          <p className="text-xs text-muted-foreground mt-1 leading-relaxed">
                            {paper.subtitle}
                          </p>
                        </td>

                        <td className="py-4 px-4 whitespace-nowrap">
                          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-emerald-500/10 text-emerald-500 border border-emerald-500/20">
                            Published
                          </span>
                        </td>

                        <td className="py-4 px-4">
                          <div className="flex flex-wrap gap-1.5">
                            {paper.hips.length === 0 ? (
                              <span className="text-xs text-muted-foreground">—</span>
                            ) : (
                              paper.hips.map((num) => {
                                const label = `HIP-${String(num).padStart(4, '0')}`;
                                const info = hipSlugByNum.get(num);
                                if (!info) {
                                  return (
                                    <span
                                      key={num}
                                      className="text-xs font-mono px-2 py-0.5 rounded bg-muted text-muted-foreground"
                                    >
                                      {label}
                                    </span>
                                  );
                                }
                                return (
                                  <Link
                                    key={num}
                                    href={`/docs/${info.slug}`}
                                    title={`${label}: ${info.title}`}
                                    className="text-xs font-mono px-2 py-0.5 rounded bg-primary/10 text-primary hover:bg-primary/20 transition-colors"
                                  >
                                    {label}
                                  </Link>
                                );
                              })
                            )}
                          </div>
                        </td>

                        <td className="py-4 px-4 text-right whitespace-nowrap">
                          <div className="inline-flex items-center justify-end gap-2">
                            <a
                              href={paper.pdfUrl}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md border border-border text-xs font-medium hover:bg-muted transition-colors"
                            >
                              <FileText className="size-3.5" />
                              <span>PDF</span>
                              <ExternalLink className="size-3" />
                            </a>
                            {paper.sourceUrl && (
                              <a
                                href={paper.sourceUrl}
                                target="_blank"
                                rel="noopener noreferrer"
                                title="LaTeX source on GitHub"
                                className="inline-flex items-center gap-1 px-2 py-1 rounded-md border border-border text-xs text-muted-foreground hover:text-foreground hover:bg-muted transition-colors"
                              >
                                <FileCode className="size-3.5" />
                                <span>TeX</span>
                              </a>
                            )}
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          );
        })}
      </div>

      <DocsFooter />
    </main>
  );
}
