'use client';

import Link from 'next/link';
import { Search, GitFork, MessageSquare, ExternalLink } from 'lucide-react';
import { LogoWithText } from '@/components/logo';
import { ThemeToggle } from '@/components/theme-toggle';

// X (Twitter) icon
function XIcon({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" fill="currentColor" className={className}>
      <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/>
    </svg>
  );
}

interface SiteHeaderProps {
  showBrowse?: boolean;
  showFork?: boolean;
  showDiscuss?: boolean;
}

export function SiteHeader({ showBrowse = true, showFork = false, showDiscuss = false }: SiteHeaderProps) {
  const handleSearchClick = () => {
    const event = new KeyboardEvent('keydown', { key: 'k', metaKey: true, bubbles: true });
    document.dispatchEvent(event);
  };

  return (
    <header className="sticky top-0 z-50 border-b border-border/60 bg-background/90 backdrop-blur-xl">
      <div className="mx-auto flex h-[60px] max-w-6xl items-center justify-between px-4 sm:px-6 lg:px-8">
        <Link href="/" className="flex items-center gap-2">
          <LogoWithText size={24} />
        </Link>
        <nav aria-label="Standards navigation" className="hidden items-center gap-3 text-sm lg:flex">
          <Link href="/docs" className="text-muted-foreground transition-colors hover:text-foreground">
            Proposals
          </Link>
          <Link href="/#reading-paths-heading" className="text-muted-foreground hover:text-foreground">Architecture</Link>
          <a href="https://hanzo.ai" className="text-muted-foreground hover:text-foreground">Hanzo AI ↗</a>
          <a
            href="https://docs.hanzo.ai/docs/contributing"
            target="_blank"
            rel="noopener noreferrer"
            className="text-muted-foreground transition-colors hover:text-foreground"
          >
            Contribute
          </a>
          <a
            href="https://discord.gg/XthHQQj"
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-1 text-muted-foreground transition-colors hover:text-foreground"
          >
            Discord
            <ExternalLink className="h-3 w-3" />
          </a>
        </nav>
        <div className="flex items-center gap-1 sm:gap-2">
          <button
            onClick={handleSearchClick}
            className="inline-flex h-8 w-8 items-center justify-center rounded-full text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
            aria-label="Search proposals" title="Search (⌘K)"
          >
            <Search className="h-4 w-4" />
          </button>
          {showDiscuss && (
            <a
              href="https://discord.gg/XthHQQj"
              target="_blank"
              rel="noopener noreferrer"
              className="hidden h-8 w-8 items-center justify-center rounded-full border border-border text-muted-foreground transition-colors hover:bg-muted hover:text-foreground xl:inline-flex"
              title="Join Discord"
            >
              <MessageSquare className="h-4 w-4" />
            </a>
          )}
          {showFork && (
            <a
              href="https://factory.hanzo.ai/hanzoai/hips/forks"
              target="_blank"
              rel="noopener noreferrer"
              className="hidden h-8 w-8 items-center justify-center rounded-full border border-border text-muted-foreground transition-colors hover:bg-muted hover:text-foreground xl:inline-flex"
              title="View forks"
            >
              <GitFork className="h-4 w-4" />
            </a>
          )}
          <a
            href="https://factory.hanzo.ai/hanzoai/hips"
            target="_blank"
            rel="noopener noreferrer"
            className="hidden sm:inline-flex h-8 w-8 items-center justify-center rounded-full text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
            title="Hanzo Git"
          >
            <GitFork className="h-4 w-4" />
          </a>
          <a
            href="https://x.com/hanaboroshi"
            target="_blank"
            rel="noopener noreferrer"
            className="hidden md:inline-flex h-8 w-8 items-center justify-center rounded-full text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
            title="X (Twitter)"
          >
            <XIcon className="h-4 w-4" />
          </a>
          <ThemeToggle />
          {showBrowse && (
            <Link
              href="/docs"
              className="inline-flex h-8 items-center justify-center rounded-full bg-foreground px-3 text-sm font-medium text-background transition-colors hover:bg-foreground/90"
            >
              Browse
            </Link>
          )}
        </div>
      </div>
    </header>
  );
}

// Keep backward compatibility
export function HomeHeader() {
  return <SiteHeader showBrowse={true} showFork={true} showDiscuss={true} />;
}
