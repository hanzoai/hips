import { DocsLayout } from '@hanzo/docs/ui/layouts/docs';
import type { ReactNode } from 'react';
import { FileText, GitPullRequest, Users, BookOpen, ExternalLink } from 'lucide-react';
import { LogoWithText } from '../../components/logo';
import { SearchTrigger } from '../../components/search-trigger';
import { source } from '@/lib/source';
import { STATUSES, statusClass } from '@/lib/status';

export default function Layout({ children }: { children: ReactNode }) {
  const pageTree = source.getPageTree();
  const stats = source.getStats();

  return (
    <DocsLayout
      tree={pageTree}
      nav={{
        title: <LogoWithText size={24} />,
      }}
      sidebar={{
        defaultOpenLevel: 0,
        banner: (
          <div className="flex flex-col gap-3">
            {/* Search Trigger */}
            <SearchTrigger />

            {/* Statistics */}
            <div className="rounded-lg border border-border bg-card p-4">
              <div className="flex items-center gap-2 mb-2">
                <FileText className="size-4" />
                <span className="text-sm font-semibold">HIP Statistics</span>
              </div>
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div>
                  <span className="text-muted-foreground">Total:</span>
                  <span className="ml-1 font-medium">{stats.total}</span>
                </div>
                {STATUSES.map((s) => (
                  <div key={s}>
                    <span className="text-muted-foreground">{s}:</span>
                    <span className={`ml-1 font-medium ${statusClass(s).split(' ')[1]}`}>{stats.byStatus[s] || 0}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        ),
        footer: (
          <div className="flex flex-col gap-2 p-4 text-xs border-t border-border">
            <a
              href="https://factory.hanzo.ai/hanzoai/hips"
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-2 text-muted-foreground hover:text-foreground transition-colors"
            >
              <GitPullRequest className="size-4" />
              Contribute on GitHub
            </a>
            <a
              href="https://discord.gg/XthHQQj"
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-2 text-muted-foreground hover:text-foreground transition-colors"
            >
              <Users className="size-4" />
              Discord
            </a>
            <a
              href="https://docs.hanzo.ai"
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-2 text-muted-foreground hover:text-foreground transition-colors"
            >
              <BookOpen className="size-4" />
              Developer Docs
            </a>
            <a
              href="https://papers.hanzo.ai"
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-2 text-muted-foreground hover:text-foreground transition-colors"
            >
              <ExternalLink className="size-4" />
              Research Papers
            </a>
          </div>
        ),
      }}
      links={[
        {
          text: 'All HIPs',
          url: '/docs',
          icon: <FileText className="size-4" />,
        },
        {
          text: 'Research Papers',
          url: '/papers',
          icon: <BookOpen className="size-4" />,
        },
        {
          text: 'Contribute',
          url: 'https://docs.hanzo.ai/docs/contributing',
          icon: <GitPullRequest className="size-4" />,
          external: true,
        },
        {
          text: 'GitHub',
          url: 'https://factory.hanzo.ai/hanzoai/hips',
          icon: <ExternalLink className="size-4" />,
          external: true,
        },
      ]}
    >
      {children}
    </DocsLayout>
  );
}
