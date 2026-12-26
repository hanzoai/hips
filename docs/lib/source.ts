import fs from 'fs';
import path from 'path';
import matter from 'gray-matter';
import vocabulary from '../../vocabulary.json';
import readingPaths from '../../reading-paths.json';

export type Status = keyof typeof vocabulary.status;
export type Type = keyof typeof vocabulary.type;

const HIPS_DIR = path.join(process.cwd(), '../HIPs');

export interface HIPMetadata {
  hip?: number | string;
  title?: string;
  description?: string;
  // Both vocabularies come from ../../vocabulary.json, so a status added there
  // is a status the site renders. This union used to be written by hand: it
  // admitted 'Stagnant', which no proposal has ever carried, omitted the one 52
  // proposals did, and left out 'Process' while three proposals are Process.
  status?: Status;
  type?: Type;
  category?: string;
  author?: string;
  created?: string;
  updated?: string;
  requires?: string | number[];
  tags?: string[];
  [key: string]: unknown;
}

export interface HIPPage {
  slug: string[];
  /** The file this page was read from, e.g. `hip-0065-backup-and-dr.md`. The
   *  name carries a slug, so it cannot be rebuilt from the HIP number alone. */
  file: string;
  data: {
    title: string;
    description?: string;
    content: string;
    frontmatter: HIPMetadata;
  };
}

export interface CategoryMeta {
  slug: string;
  name: string;
  shortDesc: string;
  description: string;
  range: [number, number];
  icon: string;
  color: string;
  learnMore: string;
  keyTopics: string[];
}

export interface HIPCategory extends CategoryMeta {
  hips: HIPPage[];
}

const HIP_CATEGORIES: CategoryMeta[] = [
  { slug: 'intelligence', name: 'Intelligence & Model Families', shortDesc: 'Prediction, routing, decisions, generation and planning', description: 'Canonical model-family contracts and inference architecture.', range: [-1, -1], icon: 'brain', color: 'blue', learnMore: 'Start with HIP-0511, then Jin, Enso, Kai, Zen and Sekai.', keyTopics: ['Jin', 'Enso', 'Kai', 'Zen', 'Sekai'] },
  // Foundation & Models (0000-0010)
  {
    slug: 'foundation',
    name: 'Foundational Standards',
    shortDesc: 'Core architecture and AI models',
    description: 'Foundational architecture, model research, gateways, security and agent protocols.',
    range: [0, 10],
    icon: 'brain',
    color: 'blue',
    learnMore: 'The original foundation specifications provide historical and technical context. See HIP-0511 for the current model family map: Jin predicts, Enso routes, Kai decides, Zen generates, Sekai plans.',
    keyTopics: ["Architecture","Model research","Gateway","Security","Agent SDK","MCP"],
  },
  // Application Interfaces (0011-0025)
  {
    slug: 'interfaces',
    name: 'Application Interfaces',
    shortDesc: 'APIs and application standards',
    description: 'Deployment, computer control, payments, tensor operations, sovereign chain and agent wallet standards.',
    range: [11, 25],
    icon: 'layout',
    color: 'purple',
    learnMore: 'Current served capabilities are indexed in the 1000-series; these foundational interfaces retain their permanent HIP numbers.',
    keyTopics: ["Deployment","Computer control","Payments","Tensor operations","Chain","Wallets"],
  },
  // Infrastructure Services (0026-0039)
  {
    slug: 'infrastructure',
    name: 'Infrastructure Services',
    shortDesc: 'Core platform services',
    description: 'Identity, secrets, registries, CI/CD, administration and Zen architecture.',
    range: [26, 39],
    icon: 'server',
    color: 'emerald',
    learnMore: 'These standards cover identity and secret boundaries, release infrastructure, the admin console and Zen.',
    keyTopics: ["IAM","Secrets","Registry","CI/CD","Admin","Zen"],
  },
  // Developer Tools & SDKs (0040-0049)
  {
    slug: 'devtools',
    name: 'Developer Tools & SDKs',
    shortDesc: 'SDKs, CLI, and developer experience',
    description: 'SDKs, CLI, Hanzo Engine, Answer and the six accessors, documentation and DNS.',
    range: [40, 49],
    icon: 'code',
    color: 'amber',
    learnMore: 'Developer standards cover tooling, inference, accessors and documentation.',
    keyTopics: ["SDK","CLI","Engine","Accessors","Documentation","DNS"],
  },
  // Cloud Infrastructure (0050-0059)
  {
    slug: 'cloud',
    name: 'Cloud Infrastructure',
    shortDesc: 'Edge, security, and data infrastructure',
    description: 'Edge execution, Visor monitoring and zero-trust architecture.',
    range: [50, 59],
    icon: 'cloud',
    color: 'cyan',
    learnMore: 'These standards describe edge computing, monitoring and zero-trust boundaries.',
    keyTopics: ["Edge","Visor","Zero trust"],
  },
  // Platform Services (0060-0069)
  {
    slug: 'platform',
    name: 'Platform Services',
    shortDesc: 'Serverless, notifications, and governance',
    description: 'Functions, notifications, feature flags, recovery, ingress and service discovery.',
    range: [60, 69],
    icon: 'layers',
    color: 'pink',
    learnMore: 'Platform standards describe execution, notifications, flags, disaster recovery and service discovery.',
    keyTopics: ["Functions","Notifications","Flags","Recovery","Ingress","Discovery"],
  },
  // Quantum Computing (0070-0073)
  {
    slug: 'quantum',
    name: 'Quantum Computing',
    shortDesc: 'Quantum integration and QML',
    description: 'Quantum computing integration, quantum key distribution, quantum machine learning, and quantum random number generation.',
    range: [70, 73],
    icon: 'atom',
    color: 'violet',
    learnMore: 'Quantum Computing HIPs prepare Hanzo AI for the quantum era. Covers quantum computing integration standards, quantum key distribution (QKD) for post-quantum cryptography, quantum machine learning (QML) for hybrid quantum-classical models, and quantum random number generation (QRNG) for cryptographic entropy.',
    keyTopics: ['Quantum integration', 'QKD', 'Quantum ML', 'QRNG'],
  },
  // Governance & Supply Chain (0074-0076)
  {
    slug: 'governance',
    name: 'Governance & Supply Chain',
    shortDesc: 'SBOM, contributor payouts, and protocols',
    description: 'Software bill of materials, open source contributor payouts, and open AI protocol standards.',
    range: [74, 76],
    icon: 'shield',
    color: 'orange',
    learnMore: 'Governance HIPs define supply chain security and community sustainability. Covers software bill of materials (SBOM) for dependency tracking, OSS contributor payout mechanisms for sustainable open source, and open AI protocol standards for interoperability.',
    keyTopics: ['SBOM', 'OSS payouts', 'Open AI Protocol'],
  },
  // Post-Quantum Chains (0077-0079)
  {
    slug: 'chains',
    name: 'Post-Quantum Chains',
    shortDesc: 'Mesh identity, Z-Chain, Q-Chain',
    description: 'Mesh identity, gossip and payments; the Z-Chain identity and attestation rollup; Q-Chain finality blocks.',
    range: [77, 79],
    icon: 'link',
    color: 'sky',
    learnMore: 'Post-quantum chain HIPs define how nodes identify themselves, gossip and pay on the mesh, how identity and attestations roll up on the Z-Chain, and how the Q-Chain seals finality blocks.',
    keyTopics: ['Mesh identity', 'Z-Chain', 'Q-Chain', 'Finality'],
  },
  // Robotics & Physical AI (0080-0083)
  {
    slug: 'robotics',
    name: 'Robotics & Physical AI',
    shortDesc: 'Robotics, CV, digital twins, SLAM',
    description: 'Robotics integration, computer vision pipelines, digital twin simulation, and sensor fusion/SLAM standards.',
    range: [80, 83],
    icon: 'cpu',
    color: 'red',
    learnMore: 'Robotics HIPs extend Hanzo AI into the physical world. Covers robotics integration for autonomous systems, computer vision pipelines for real-time visual processing, digital twin simulation for virtual-physical synchronization, and sensor fusion with SLAM for spatial awareness.',
    keyTopics: ['Robotics', 'Computer vision', 'Digital twins', 'SLAM'],
  },
  // Post-Quantum Cryptography (0084-0089)
  {
    slug: 'cryptography',
    name: 'Post-Quantum Cryptography',
    shortDesc: 'ML-DSA, ML-KEM, PQ accounts and randomness',
    description: 'Threshold ML-DSA (Pulsar-M), PQ wallet accounts, typed transaction signing, PQ permits, session KEM, and the DRBG randomness beacon.',
    range: [84, 89],
    icon: 'shield',
    color: 'slate',
    learnMore: 'Cryptography HIPs specify the post-quantum primitives the stack signs, encrypts and draws randomness with: Pulsar-M threshold ML-DSA DKG and signing, the ML-DSA-65 wallet account type, TxAuthEnvelope, PQ permits, ML-KEM session keys, and an SP 800-90A/B randomness beacon.',
    keyTopics: ['Pulsar-M', 'ML-DSA', 'ML-KEM', 'PQ permits', 'DRBG'],
  },
  // Biotech & Life Sciences (0090-0094)
  {
    slug: 'biotech',
    name: 'Biotech & Life Sciences',
    shortDesc: 'BCI, genomics, drug discovery, medical AI',
    description: 'Brain-computer interfaces, genomics pipelines, drug discovery AI, synthetic biology, and medical AI standards.',
    range: [90, 94],
    icon: 'dna',
    color: 'teal',
    learnMore: 'Biotech HIPs apply Hanzo AI to life sciences and healthcare. Covers brain-computer interface (BCI) standards, genomics pipeline specifications, AI-driven drug discovery, synthetic biology design tools, and medical AI for clinical decision support.',
    keyTopics: ['BCI', 'Genomics', 'Drug discovery', 'Synthetic biology', 'Medical AI'],
  },
  // AI Network (0095-0098)
  {
    slug: 'network',
    name: 'AI Network',
    shortDesc: 'QoS, compute rewards, node identity',
    description: 'QoS challenges, AI compute contribution rewards, node identity and the did:hanzo method, and governance upgrade keys.',
    range: [95, 98],
    icon: 'globe',
    color: 'cyan',
    learnMore: 'AI Network HIPs define how the compute network measures and rewards its nodes: QoS challenges, contribution rewards, node identity under did:hanzo, and the cold-root keys that authorize upgrades.',
    keyTopics: ['QoS', 'Compute rewards', 'did:hanzo', 'Upgrade keys'],
  },
  // Cross-Chain & Bridge (0100+)
  {
    slug: 'crosschain',
    name: 'Core Protocols & Interoperability',
    shortDesc: 'Bridge protocols and interoperability',
    description: 'Core service, plugin, transport, tenancy and cross-chain interoperability contracts.',
    range: [100, 199],
    icon: 'link',
    color: 'sky',
    learnMore: 'Cross-Chain HIPs define how Hanzo AI interoperates with blockchain networks, including the Hanzo-Lux bridge protocol for settlement, compute marketplace integration, and multi-chain connectivity.',
    keyTopics: ['Bridge protocol', 'Lux integration', 'Settlement', 'Multi-chain'],
  },
  // Responsible AI & Ethics (0200-0249)
  {
    slug: 'ethics',
    name: 'Responsible AI & Ethics',
    shortDesc: 'AI safety, fairness, and transparency',
    description: 'Standards for ethical AI development, bias detection, model transparency, safety evaluation, and responsible deployment.',
    range: [200, 249],
    icon: 'shield-check',
    color: 'violet',
    learnMore: 'Ethics HIPs ensure Hanzo AI systems are developed and deployed responsibly. Covers responsible AI principles, model risk management, safety evaluation frameworks, bias detection and mitigation, AI transparency and explainability, and AI incident response protocols.',
    keyTopics: ['AI principles', 'Model risk', 'Safety evaluation', 'Bias detection', 'Transparency', 'Incident response'],
  },
  // Impact & Sustainability (0250-0299)
  {
    slug: 'impact',
    name: 'Impact & Sustainability',
    shortDesc: 'Environmental and social impact',
    description: 'Standards for sustainable AI compute, carbon-neutral infrastructure, efficient model practices, and positive social impact.',
    range: [250, 299],
    icon: 'globe',
    color: 'emerald',
    learnMore: 'Impact HIPs define how Hanzo AI contributes to environmental sustainability and social good. Covers sustainability standards alignment, AI compute carbon footprint tracking, efficient model practices, AI supply chain responsibility, AI for sustainability applications, evidence locker indexing, and the Hanzo AI impact thesis.',
    keyTopics: ['Sustainability', 'Carbon footprint', 'Efficient models', 'Supply chain', 'Impact thesis'],
  },
  // Architecture (0300+)
  {
    slug: 'architecture',
    name: 'Architecture',
    shortDesc: 'System architecture and MCP tools',
    description: 'System architecture and unified MCP operation surface.',
    range: [300, 399],
    icon: 'blocks',
    color: 'slate',
    learnMore: 'HIP-0300 specifies unified MCP. Tool availability is determined by registered runtime operations.',
    keyTopics: ["Architecture","MCP","Composability"],
  },
  // Operator Resources (0400-0499)
  {
    slug: 'operator',
    name: 'Operator Resources',
    shortDesc: 'CRDs the operator reconciles',
    description: 'Custom resources the Hanzo operator reconciles: service, datastore, SQL, KV, DocDB, S3, DNS, Base, IAM, KMS, LLM, ingress, gateway, MPC, network, indexer, explorer; and hanzo-login.',
    range: [400, 499],
    icon: 'server',
    color: 'amber',
    learnMore: 'Operator HIPs specify one custom resource each: its fields and what the operator reconciles from them.',
    keyTopics: ['CRDs', 'Operator', 'Reconcile', 'Universe'],
  },
  // Models & Systems (0500-0599)
  {
    slug: 'systems',
    name: 'Models & Systems',
    shortDesc: 'Enso, model families, serving, context',
    description: 'Enso routing (0510) and the model families (0511), the design system, Studio, evidence, translation, identity, serving topology, org hierarchy, the context graph, rooms, the personal agent, rendezvous, and semantic memory.',
    range: [500, 599],
    icon: 'brain',
    color: 'purple',
    learnMore: 'Systems HIPs cut across capabilities. HIP-0510 specifies Enso, the router family; HIP-0511 maps Zen, Enso, Kai and Policy to their HIPs, APIs and hosts. The rest cover serving topology, identity, the context graph, rooms, memory and the personal agent.',
    keyTopics: ['Enso', 'Model families', 'Serving topology', 'Context graph', 'Semantic memory'],
  },
  // Proofs & Models (0900-0999)
  {
    slug: 'proofs',
    name: 'Proofs & Models',
    shortDesc: 'Proof of AI, Proof of Code, Zen6',
    description: 'Proof of AI native execution proofs, Proof of Code over git refs, the Agentic Company, and Zen6 (0904).',
    range: [900, 999],
    icon: 'shield-check',
    color: 'violet',
    learnMore: 'These HIPs cover proofs of execution and of code, autonomous firms on Hanzo, and HIP-0904, the Zen6 dense, coder and ternary checkpoints.',
    keyTopics: ['Proof of AI', 'Proof of Code', 'Agentic company', 'Zen6'],
  },
  // Capabilities (1000-1399)
  {
    slug: 'capabilities',
    name: 'Capabilities',
    shortDesc: 'One HIP per served capability',
    description: 'One capability, one HIP (HIP-0139): identity, intelligence, data, streams, observability, commerce, platform, applications, chain, and Kai at /v1/decisions (1332).',
    range: [1000, 1399],
    icon: 'blocks',
    color: 'teal',
    learnMore: 'One capability, one HIP (HIP-0139). HIP-1211 is the model API; HIP-1330 the agent loop; HIP-1332 Kai, the decision model, at POST /v1/decisions.',
    keyTopics: ['Capabilities', 'AI', 'Agents', 'Decisions', 'Commerce', 'Platform'],
  },
  {
    slug: 'open-intelligence',
    name: 'Open Intelligence & Hanzo OS',
    shortDesc: 'OS, creative products, generated UI and research',
    description: 'OS conformance, research, creative standards, native and web runtime, generative UI and the application catalog.',
    range: [1400, 1499],
    icon: 'layers',
    color: 'slate',
    learnMore: 'Start with HIP-1400 and HIP-1414, then HIP-1418 for the application catalog. Specification and release status are distinct.',
    keyTopics: ["OS","Applications","Research","Creative","Generative UI"],
  },
];

// Semantic overrides preserve permanent HIP identifiers and existing category URLs.
const INTELLIGENCE_ORDER = [511, 3, 510, 1332, 39, 904, 7, 43, 1211, 2, 6];
function belongsToCategory(page: HIPPage, cat: CategoryMeta): boolean {
  const num = getHIPNumber(page);
  if (INTELLIGENCE_ORDER.includes(num)) return cat.slug === 'intelligence';
  if (cat.slug === 'intelligence') return false;
  return num >= cat.range[0] && num <= cat.range[1];
}
function categoryPages(pages: HIPPage[], cat: CategoryMeta): HIPPage[] {
  const result = pages.filter(page => belongsToCategory(page, cat));
  return cat.slug === 'intelligence'
    ? result.sort((a, b) => INTELLIGENCE_ORDER.indexOf(getHIPNumber(a)) - INTELLIGENCE_ORDER.indexOf(getHIPNumber(b)))
    : result;
}

function getAllHIPFiles(): string[] {
  try {
    const files = fs.readdirSync(HIPS_DIR);
    return files
      .filter(file => file.endsWith('.md') || file.endsWith('.mdx'))
      .filter(file => file.startsWith('hip-'));
  } catch (error) {
    console.error('Error reading HIPs directory:', error);
    return [];
  }
}

function readHIPFile(filename: string): HIPPage | null {
  try {
    const filePath = path.join(HIPS_DIR, filename);
    const fileContents = fs.readFileSync(filePath, 'utf8');
    const { data, content } = matter(fileContents);

    const slug = filename.replace(/\.mdx?$/, '').split('/');

    // Extract canonical decimal HIP number from filename (avoids YAML 1.1 octal parsing of unquoted leading zeros like `hip: 0026`).
    const hipMatch = filename.match(/hip-(\d+)/);
    const hipNumber =
      (hipMatch ? hipMatch[1] : null) ??
      (data.hip !== undefined && data.hip !== null ? String(data.hip) : null);

    // Convert Date objects to strings
    const processedData: Record<string, unknown> = {};
    for (const [key, value] of Object.entries(data)) {
      if (value instanceof Date) {
        processedData[key] = value.toISOString().split('T')[0];
      } else {
        processedData[key] = value;
      }
    }

    return {
      slug,
      file: filename,
      data: {
        title: (processedData.title as string) || filename.replace(/\.mdx?$/, ''),
        description: processedData.description as string,
        content,
        frontmatter: {
          ...processedData,
          hip: hipNumber,
        } as HIPMetadata,
      },
    };
  } catch (error) {
    console.error(`Error reading HIP file ${filename}:`, error);
    return null;
  }
}

function getHIPNumber(page: HIPPage): number {
  const hip = page.data.frontmatter.hip;
  if (typeof hip === 'number') return hip;
  if (typeof hip === 'string') {
    const n = parseInt(hip, 10);
    return Number.isNaN(n) ? 9999 : n;
  }
  return 9999;
}

export const source = {
  getPage(slugParam?: string[]): HIPPage | null {
    if (!slugParam || slugParam.length === 0) {
      return null;
    }

    const filename = `${slugParam.join('/')}.md`;
    const mdxFilename = `${slugParam.join('/')}.mdx`;

    let page: HIPPage | null = null;
    if (fs.existsSync(path.join(HIPS_DIR, filename))) {
      page = readHIPFile(filename);
    } else if (fs.existsSync(path.join(HIPS_DIR, mdxFilename))) {
      page = readHIPFile(mdxFilename);
    }

    // Support canonical numeric short slugs (e.g. /docs/hip-0313 -> hip-0313-*.md)
    if (!page && slugParam.length === 1) {
      const hipMatch = slugParam[0].match(/^hip-0*(\d+)$/i);
      if (hipMatch) {
        const hipNumber = parseInt(hipMatch[1], 10);
        const matchingFile = getAllHIPFiles().find(file => {
          const m = file.match(/^hip-0*(\d+)(?:-|\.)/i);
          return m && parseInt(m[1], 10) === hipNumber;
        });
        if (matchingFile) {
          page = readHIPFile(matchingFile);
        }
      }
    }

    return page;
  },

  generateParams(): { slug: string[] }[] {
    const files = getAllHIPFiles();
    const seen = new Set<string>();
    const params: { slug: string[] }[] = [];

    for (const file of files) {
      const fullSlug = file.replace(/\.mdx?$/, '');
      if (!seen.has(fullSlug)) {
        seen.add(fullSlug);
        params.push({ slug: fullSlug.split('/') });
      }
      const hipMatch = file.match(/^hip-0*(\d+)(?:-|\.)/i);
      if (hipMatch) {
        const shortSlug = `hip-${String(parseInt(hipMatch[1], 10)).padStart(4, '0')}`;
        if (!seen.has(shortSlug)) {
          seen.add(shortSlug);
          params.push({ slug: [shortSlug] });
        }
      }
    }

    return params;
  },

  getAllPages(): HIPPage[] {
    const files = getAllHIPFiles();
    return files
      .map(readHIPFile)
      .filter((page): page is HIPPage => page !== null)
      .sort((a, b) => getHIPNumber(a) - getHIPNumber(b));
  },

  getReadingPaths() {
    const pages = new Map(this.getAllPages().map(page => [getHIPNumber(page), page]));
    return readingPaths.map(path => ({
      ...path,
      pages: path.hips.map(number => {
        const page = pages.get(number);
        if (!page) throw new Error(`Reading path references missing HIP-${number}`);
        return page;
      }),
    }));
  },

  getCategorizedPages(): HIPCategory[] {
    const allPages = this.getAllPages();

    return HIP_CATEGORIES.map(cat => ({
      ...cat,
      hips: categoryPages(allPages, cat),
    })).filter(cat => cat.hips.length > 0);
  },

  getAllCategories(): HIPCategory[] {
    const allPages = this.getAllPages();

    return HIP_CATEGORIES.map(cat => ({
      ...cat,
      hips: categoryPages(allPages, cat),
    }));
  },

  getStats(): { total: number; byStatus: Record<string, number>; byType: Record<string, number> } {
    const pages = this.getAllPages();
    const byStatus: Record<string, number> = {};
    const byType: Record<string, number> = {};

    pages.forEach(page => {
      const status = page.data.frontmatter.status || 'Unknown';
      const type = page.data.frontmatter.type || 'Unknown';
      byStatus[status] = (byStatus[status] || 0) + 1;
      byType[type] = (byType[type] || 0) + 1;
    });

    return { total: pages.length, byStatus, byType };
  },

  getPageTree() {
    const categories = this.getCategorizedPages();

    return {
      name: 'HIPs',
      children: [
        {
          type: 'page' as const,
          name: 'Overview',
          url: '/docs',
        },
        ...categories.map(cat => ({
          type: 'folder' as const,
          name: cat.name,
          description: cat.shortDesc,
          children: cat.hips.map(hip => ({
            type: 'page' as const,
            name: `HIP-${String(getHIPNumber(hip)).padStart(4, '0')}: ${hip.data.title.substring(0, 40)}${hip.data.title.length > 40 ? '...' : ''}`,
            url: `/docs/hip-${String(getHIPNumber(hip)).padStart(4, '0')}`,
          })),
        })),
      ],
    };
  },

  search(query: string): HIPPage[] {
    const q = query.toLowerCase();
    return this.getAllPages().filter(page => {
      const title = page.data.title.toLowerCase();
      const description = (page.data.description || '').toLowerCase();
      const content = page.data.content.toLowerCase();
      const tags = (page.data.frontmatter.tags || []).join(' ').toLowerCase();

      return title.includes(q) || description.includes(q) || content.includes(q) || tags.includes(q);
    });
  },

  getCategoryBySlug(slug: string): HIPCategory | undefined {
    const allPages = this.getAllPages();
    const cat = HIP_CATEGORIES.find(c => c.slug === slug);
    if (!cat) return undefined;

    return {
      ...cat,
      hips: categoryPages(allPages, cat),
    };
  },

  getAllCategorySlugs(): string[] {
    return HIP_CATEGORIES.map(cat => cat.slug);
  },
};
