#!/usr/bin/env node
/**
 * Syncs the canonical research paper catalog from https://papers.hanzo.ai/papers.json
 * into docs/lib/papers-index.generated.json.
 *
 * Falls back cleanly to the committed snapshot if offline or unreachable so local
 * and air-gapped builds never break.
 */

import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const REPO_ROOT = path.resolve(__dirname, '..')
const OUT_FILE = path.join(REPO_ROOT, 'docs', 'lib', 'papers-index.generated.json')
const SOURCE_URL = process.env.PAPERS_INDEX_URL || 'https://papers.hanzo.ai/papers.json'

function validate(data) {
  if (!data || typeof data !== 'object') throw new Error('Invalid JSON payload')
  if (!Array.isArray(data.papers) || data.papers.length === 0) {
    throw new Error('papers.json contains no papers')
  }
  if (!Array.isArray(data.pillars) || data.pillars.length === 0) {
    throw new Error('papers.json contains no pillars')
  }
  return data
}

async function main() {
  if (process.env.PAPERS_SYNC_OFFLINE === '1') {
    if (fs.existsSync(OUT_FILE)) {
      const cached = validate(JSON.parse(fs.readFileSync(OUT_FILE, 'utf8')))
      console.log(`[sync-papers] Offline mode: using cached snapshot (${cached.papers.length} papers)`)
      return
    }
    throw new Error('PAPERS_SYNC_OFFLINE=1 set but no cached snapshot exists')
  }

  try {
    const controller = new AbortController()
    const timer = setTimeout(() => controller.abort(), 10000)
    const resp = await fetch(SOURCE_URL, {
      signal: controller.signal,
      headers: { Accept: 'application/json' },
    })
    clearTimeout(timer)

    if (!resp.ok) {
      throw new Error(`HTTP ${resp.status} from ${SOURCE_URL}`)
    }

    const data = validate(await resp.json())
    const serialized = JSON.stringify(data, null, 2) + '\n'
    const prev = fs.existsSync(OUT_FILE) ? fs.readFileSync(OUT_FILE, 'utf8') : ''
    if (prev !== serialized) {
      fs.mkdirSync(path.dirname(OUT_FILE), { recursive: true })
      fs.writeFileSync(OUT_FILE, serialized, 'utf8')
      console.log(`[sync-papers] Updated ${path.relative(REPO_ROOT, OUT_FILE)} (${data.papers.length} papers across ${data.pillars.length} pillars)`)
    } else {
      console.log(`[sync-papers] Up to date (${data.papers.length} papers across ${data.pillars.length} pillars)`)
    }
  } catch (err) {
    if (fs.existsSync(OUT_FILE)) {
      const cached = validate(JSON.parse(fs.readFileSync(OUT_FILE, 'utf8')))
      console.warn(
        `[sync-papers] Could not fetch ${SOURCE_URL} (${err instanceof Error ? err.message : String(err)}); falling back to cached snapshot (${cached.papers.length} papers)`,
      )
      return
    }
    throw err
  }
}

main().catch((err) => {
  console.error('[sync-papers] Fatal:', err)
  process.exit(1)
})
