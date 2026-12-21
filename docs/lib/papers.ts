import papersIndex from './papers-index.generated.json';

export type PaperStatus = 'published';

export type ResearchPillar =
  | 'cloud-systems'
  | 'transport-security'
  | 'foundation-models'
  | 'cognitive-memory'
  | 'inference-runtime'
  | 'consensus-protocols'
  | 'economics-markets'
  | 'hardware-tee';

export interface ResearchPaper {
  id: string;
  title: string;
  subtitle: string;
  date: string;
  status: PaperStatus;
  series?: string;
  pages?: number;
  group: ResearchPillar;
  pageUrl: string;
  pdfUrl: string;
  url: string;
  sourceUrl?: string;
  hips: number[];
  featured?: boolean;
}

export interface PaperGroup {
  id: ResearchPillar;
  title: string;
  description: string;
}

interface RawPillar {
  id: string;
  label: string;
  shortLabel?: string;
  description: string;
  count: number;
}

interface RawPaper {
  id: string;
  title: string;
  subtitle: string;
  abstract?: string;
  pillar: string;
  series?: string | null;
  hips?: string[];
  pages?: number | null;
  date: string;
  url: string;
  pdfUrl: string;
  latexUrl?: string | null;
  featured?: boolean;
}

function parseHipNumbers(hips: string[] | undefined): number[] {
  if (!Array.isArray(hips)) return [];
  const nums = new Set<number>();
  for (const h of hips) {
    const match = String(h).match(/(\d+)/);
    if (match) {
      const n = Number(match[1]);
      if (!Number.isNaN(n)) nums.add(n);
    }
  }
  return [...nums].sort((a, b) => a - b);
}

const rawPillars = (papersIndex.pillars ?? []) as RawPillar[];
const rawPapers = (papersIndex.papers ?? []) as RawPaper[];

export const PAPER_GROUPS: PaperGroup[] = rawPillars.map((p) => ({
  id: p.id as ResearchPillar,
  title: p.shortLabel || p.label,
  description: p.description,
}));

export const RESEARCH_PAPERS: ResearchPaper[] = rawPapers.map((p) => ({
  id: p.id,
  title: p.title,
  subtitle: p.subtitle,
  date: p.date,
  status: 'published',
  series: p.series ?? undefined,
  pages: typeof p.pages === 'number' ? p.pages : undefined,
  group: p.pillar as ResearchPillar,
  pageUrl: p.url,
  pdfUrl: p.pdfUrl,
  url: p.pdfUrl,
  sourceUrl: p.latexUrl ?? undefined,
  hips: parseHipNumbers(p.hips),
  featured: Boolean(p.featured),
}));

const hipFeatured = RESEARCH_PAPERS.filter((p) => p.featured && p.hips.length > 0);
const fallbackFeatured = RESEARCH_PAPERS.filter((p) => p.featured);
export const FEATURED_PAPER_IDS: string[] = (
  hipFeatured.length >= 6 ? hipFeatured : fallbackFeatured.length > 0 ? fallbackFeatured : RESEARCH_PAPERS
)
  .slice(0, 6)
  .map((p) => p.id);

export function getPapersForHip(hipNumber: number): ResearchPaper[] {
  return RESEARCH_PAPERS.filter((paper) => paper.hips.includes(hipNumber));
}

export function getFeaturedPapers(): ResearchPaper[] {
  const byId = new Map(RESEARCH_PAPERS.map((p) => [p.id, p]));
  return FEATURED_PAPER_IDS.map((id) => byId.get(id)).filter((p): p is ResearchPaper => Boolean(p));
}

export function getPaperStats() {
  const published = RESEARCH_PAPERS.filter((p) => p.status === 'published').length;
  const hipSet = new Set<number>();
  for (const p of RESEARCH_PAPERS) {
    for (const h of p.hips) hipSet.add(h);
  }
  return {
    total: RESEARCH_PAPERS.length,
    published,
    pillars: PAPER_GROUPS.length,
    linkedHips: hipSet.size,
  };
}
