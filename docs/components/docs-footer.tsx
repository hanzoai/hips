import Link from 'next/link';
import { LogoStatic } from './logo';

const groups = [
  ['Standards', [['All proposals','/docs'],['Research Papers','/papers'],['Architecture','/#reading-paths-heading'],['Application ecosystem','/#application-ecosystem'],['Source','https://factory.hanzo.ai/hanzoai/hips']]],
  ['Explore Hanzo', [['Hanzo AI','https://hanzo.ai'],['Team','https://hanzo.ai/team'],['Dev','https://hanzo.ai/dev'],['Studio','https://hanzo.ai/studio'],['Cloud','https://hanzo.ai/cloud'],['Science','https://hanzo.ai/science']]],
  ['Developers', [['Documentation','https://docs.hanzo.ai'],['Papers','https://papers.hanzo.ai'],['API','https://api.hanzo.ai'],['Research','https://hanzo.ai/research'],['Blog','https://hanzo.blog'],['Contribute','https://factory.hanzo.ai/hanzoai/hips/blob/main/CONTRIBUTING.md']]],
  ['Community', [['GitHub','https://factory.hanzo.ai/hanzoai'],['Discord','https://discord.gg/XthHQQj'],['X / Twitter','https://x.com/hanaboroshi'],['Lux Network','https://lux.network'],['Zoo Labs','https://zoo.ngo']]],
] as const;

export function DocsFooter() {
  return (
    <footer className="mt-auto border-t border-border bg-muted/20">
      <div className="mx-auto max-w-6xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="mb-10 flex flex-col gap-3">
          <Link href="/" className="w-fit" aria-label="Hanzo HIPs home"><LogoStatic size={24} text="Hanzo" /></Link>
          <p className="text-sm text-muted-foreground">Open Intelligence. Open standards.</p>
        </div>
        <nav aria-label="Footer navigation" className="grid grid-cols-2 gap-x-6 gap-y-9 md:grid-cols-4">
          {groups.map(([title, links]) => <div key={title}><h2 className="mb-3 text-sm font-semibold">{title}</h2><ul className="space-y-2 text-sm">{links.map(([label, href]) => <li key={label}><Link href={href} className="text-muted-foreground transition-colors hover:text-foreground hover:underline underline-offset-4">{label}</Link></li>)}</ul></div>)}
        </nav>
        <div className="mt-12 flex flex-wrap justify-between gap-4 border-t border-border pt-6 text-xs text-muted-foreground">
          <span>© {new Date().getFullYear()} Hanzo AI. Proposals released under CC0.</span>
          <div className="flex gap-4"><a href="https://hanzo.ai/privacy">Privacy</a><a href="https://hanzo.ai/trust">Trust</a><a href="https://factory.hanzo.ai/hanzoai/hips/blob/main/LICENSE">License</a></div>
        </div>
      </div>
    </footer>
  );
}
