import { AppPresentation } from '@/components/app-presentation';
import { source } from '@/lib/source';
import { ReadingPaths } from '@/components/reading-paths';
import { notFound } from 'next/navigation';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import Link from 'next/link';
import { ArrowLeft, ArrowRight, ExternalLink, Calendar, User, Tag, FileText, CheckCircle, BookOpen } from 'lucide-react';
import { STATUSES, statusClass } from '@/lib/status';
import { getPapersForHip } from '@/lib/papers';

interface PageProps {
  params: Promise<{ slug?: string[] }>;
}

export async function generateStaticParams() {
  const params = source.generateParams();
  // Add empty slug for index page
  return [{ slug: [] }, ...params];
}

export async function generateMetadata({ params }: PageProps) {
  const { slug } = await params;

  if (!slug || slug.length === 0) {
    return {
      title: 'Hanzo Improvement Proposals',
      description: 'HIPs define standards and specifications for the Hanzo AI ecosystem',
    };
  }

  const page = source.getPage(slug);

  if (!page) {
    return {
      title: 'Not Found',
    };
  }

  return {
    title: page.data.title,
    description: page.data.description || `HIP-${page.data.frontmatter.hip}: ${page.data.title}`,
  };
}

// Index page component
function DocsIndexPage() {
  const categories = source.getCategorizedPages();
  const stats = source.getStats();

  return (
    <div className="max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold mb-4">Hanzo Standards</h1>
      <p className="text-muted-foreground mb-8">
        Browse all {stats.total} proposals organized by category. Use the sidebar to navigate
        or press <kbd className="px-2 py-0.5 rounded bg-accent text-xs font-mono">Ctrl+K</kbd> to search.
      </p>

      <ReadingPaths />

      {/* Quick Stats */}
      <div className="grid grid-cols-4 gap-4 mb-12 p-4 rounded-lg border border-border bg-card">
        <div className="text-center">
          <div className="text-2xl font-bold">{stats.total}</div>
          <div className="text-xs text-muted-foreground">Total</div>
        </div>
        {STATUSES.map((s) => (
          <div key={s} className="text-center">
            <div className={`text-2xl font-bold ${statusClass(s).split(' ')[1]}`}>{stats.byStatus[s] || 0}</div>
            <div className="text-xs text-muted-foreground">{s}</div>
          </div>
        ))}
      </div>

      <h2 className="text-2xl font-bold mb-6">Complete numerical reference</h2>
      {/* Categories */}
      {categories.map((cat) => (
        <section key={cat.name} className="mb-12">
          <Link
            href={`/docs/category/${cat.slug}`}
            className="flex items-center gap-3 mb-4 group w-fit"
          >
            <h2 className="text-xl font-semibold group-hover:text-primary transition-colors">{cat.name}</h2>
            <span className="text-xs text-muted-foreground px-2 py-1 rounded-full bg-accent group-hover:bg-primary/10 transition-colors">
              {cat.hips.length} proposals
            </span>
            <ArrowRight className="size-4 text-muted-foreground opacity-0 group-hover:opacity-100 transition-opacity" />
          </Link>
          <p className="text-sm text-muted-foreground mb-4">{cat.description}</p>
          <div className="space-y-2">
            {cat.hips.map((hip) => (
              <Link
                key={hip.slug.join('/')}
                href={`/docs/${hip.slug.join('/')}`}
                className="flex items-center gap-4 p-3 rounded-lg border border-border hover:border-foreground/20 hover:bg-accent/50 transition-colors group"
              >
                <span className="text-sm font-mono text-muted-foreground w-20 shrink-0">
                  HIP-{String(hip.data.frontmatter.hip).padStart(4, '0')}
                </span>
                <span className="flex-1 font-medium text-sm truncate group-hover:text-foreground">
                  {hip.data.title}
                </span>
                {hip.data.frontmatter.status && (
                  <span className={`text-xs px-2 py-0.5 rounded-full shrink-0 ${statusClass(hip.data.frontmatter.status)}`}>
                    {hip.data.frontmatter.status}
                  </span>
                )}
                <ArrowRight className="size-4 text-muted-foreground opacity-0 group-hover:opacity-100 transition-opacity" />
              </Link>
            ))}
          </div>
        </section>
      ))}
    </div>
  );
}

export default async function Page({ params }: PageProps) {
  const { slug } = await params;

  // Handle index page
  if (!slug || slug.length === 0) {
    return <DocsIndexPage />;
  }

  const page = source.getPage(slug);

  if (!page) {
    notFound();
  }

  const { frontmatter, content, title } = page.data;
  const relatedPapers = getPapersForHip(Number(frontmatter.hip));

  return (
    <main className="container py-8 max-w-4xl mx-auto px-4">
      {/* Navigation */}
      <Link
        href="/docs"
        className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground mb-6 transition-colors"
      >
        <ArrowLeft className="size-4" />
        Back to HIPs
      </Link>

      {/* Header */}
      <div className="mb-8">
        <div className="flex flex-wrap items-center gap-2 mb-4">
          <span className="text-sm font-mono px-2 py-1 rounded bg-primary/10 text-primary">
            HIP-{frontmatter.hip}
          </span>
          {frontmatter.status && (
            <span className={`text-sm px-2 py-1 rounded border ${statusClass(frontmatter.status)}`}>
              {frontmatter.status}
            </span>
          )}
          {frontmatter.type && (
            <span className="text-sm px-2 py-1 rounded bg-muted text-muted-foreground">
              {frontmatter.type}
            </span>
          )}
          {frontmatter.category && (
            <span className="text-sm px-2 py-1 rounded bg-muted text-muted-foreground">
              {frontmatter.category}
            </span>
          )}
        </div>

        <h1 className="text-3xl font-bold mb-4">{title}</h1>

        {frontmatter.description && (
          <p className="text-lg text-muted-foreground mb-6">{frontmatter.description}</p>
        )}

        {/* Metadata */}
        <div className="flex flex-wrap gap-4 text-sm text-muted-foreground">
          {frontmatter.author && (
            <div className="flex items-center gap-1.5">
              <User className="size-4" />
              <span>{frontmatter.author}</span>
            </div>
          )}
          {frontmatter.created && (
            <div className="flex items-center gap-1.5">
              <Calendar className="size-4" />
              <span>Created: {frontmatter.created}</span>
            </div>
          )}
          {frontmatter.updated && (
            <div className="flex items-center gap-1.5">
              <Calendar className="size-4" />
              <span>Updated: {frontmatter.updated}</span>
            </div>
          )}
        </div>

        {/* Tags */}
        {frontmatter.tags && frontmatter.tags.length > 0 && (
          <div className="flex items-center gap-2 mt-4">
            <Tag className="size-4 text-muted-foreground" />
            <div className="flex flex-wrap gap-1">
              {frontmatter.tags.map((tag: string) => (
                <span key={tag} className="text-xs px-2 py-0.5 rounded bg-muted text-muted-foreground">
                  {tag}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Dependencies */}
        {frontmatter.requires && (
          <div className="mt-4 p-3 rounded-lg bg-muted/50">
            <span className="text-sm text-muted-foreground">Requires: </span>
            <span className="text-sm">
              {(Array.isArray(frontmatter.requires)
                ? frontmatter.requires
                : String(frontmatter.requires).split(','))
                .map((r) => String(r).trim())
                .filter(Boolean)
                .map((r) => (r.startsWith('HIP-') ? r : `HIP-${r}`))
                .join(', ')}
            </span>
          </div>
        )}
        {/* Related Research Papers */}
        {relatedPapers.length > 0 && (
          <div className="mt-4 p-4 rounded-lg border border-border bg-card">
            <div className="flex items-center justify-between gap-2 mb-2">
              <div className="flex items-center gap-2 text-sm font-semibold">
                <BookOpen className="size-4 text-primary" />
                <span>Related Research Papers</span>
              </div>
              <Link href="/papers" className="text-xs text-muted-foreground hover:text-foreground">
                All papers →
              </Link>
            </div>
            <ul className="space-y-1.5 text-sm">
              {relatedPapers.map((paper) => (
                <li key={paper.id} className="flex items-baseline justify-between gap-3">
                  <a
                    href={paper.pageUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-primary hover:underline inline-flex items-center gap-1.5 min-w-0"
                  >
                    <span className="truncate">
                      {paper.series ? `${paper.series}: ` : ''}
                      {paper.title}
                    </span>
                    <ExternalLink className="size-3 shrink-0" />
                  </a>
                  <span className="inline-flex items-center gap-2 text-xs text-muted-foreground font-mono shrink-0">
                    <a
                      href={paper.pdfUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-muted-foreground hover:text-foreground underline underline-offset-2"
                    >
                      PDF
                    </a>
                    <span>{paper.date}</span>
                  </span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      <AppPresentation hip={Number(frontmatter.hip)} />

      {/* Content */}
      <article className="prose prose-neutral dark:prose-invert max-w-none">
        <ReactMarkdown
          remarkPlugins={[remarkGfm]}
          components={{
            a: ({ href, children }) => {
              const relativeHIP = href?.match(/^\.\/?(hip-\d{4}-[a-z0-9-]+)\.md(#[^ ]*)?$/);
              const target = relativeHIP ? `/docs/${relativeHIP[1]}${relativeHIP[2] || ''}` : href;
              const isExternal = target?.startsWith('http');
              return (
                <a
                  href={target}
                  target={isExternal ? '_blank' : undefined}
                  rel={isExternal ? 'noopener noreferrer' : undefined}
                  className="inline-flex items-center gap-1"
                >
                  {children}
                  {isExternal && <ExternalLink className="size-3" />}
                </a>
              );
            },
            code: ({ className, children, ...props }) => {
              const isInline = !className;
              if (isInline) {
                return (
                  <code className="px-1.5 py-0.5 rounded bg-muted font-mono text-sm" {...props}>
                    {children}
                  </code>
                );
              }
              return (
                <code className={className} {...props}>
                  {children}
                </code>
              );
            },
            pre: ({ children }) => (
              <pre className="rounded-lg bg-muted p-4 overflow-x-auto">
                {children}
              </pre>
            ),
            table: ({ children }) => (
              <div className="overflow-x-auto">
                <table className="w-full">{children}</table>
              </div>
            ),
          }}
        >
          {content}
        </ReactMarkdown>
      </article>

      {/* Footer */}
      <div className="mt-12 pt-8 border-t">
        <div className="flex flex-wrap gap-4 text-sm">
          <a
            href={`https://factory.hanzo.ai/hanzoai/hips/edit/main/HIPs/${page.file}`}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 text-muted-foreground hover:text-foreground transition-colors"
          >
            Edit on GitHub
            <ExternalLink className="size-3" />
          </a>
          <a
            href={`https://factory.hanzo.ai/hanzoai/hips/blob/main/HIPs/${page.file}`}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 text-muted-foreground hover:text-foreground transition-colors"
          >
            View Raw
            <ExternalLink className="size-3" />
          </a>
        </div>
      </div>
    </main>
  );
}
