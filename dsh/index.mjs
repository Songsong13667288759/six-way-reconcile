// dsh/index.mjs — AllWays Reconcile Board V8 (T0 Data Insight) for DeepSeek Harness (dsh)
//
// Cordis plugin entry: registers the 13 bundled reconciliation tools with the
// DSH `tools` service. Every tool is executed by the bundled Python stdlib
// bridge (dsh/bridge.py -> mcp/server.py); this module never touches the
// network, never reads credentials and never handles user files itself.
//
// Boundary: statistics/evidence are local, deterministic and offline. A
// release-readiness verdict is a self-assessment, not a certification,
// legal opinion, penetration test or marketplace approval.
import { spawn, spawnSync } from 'node:child_process'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

export const name = 'allways-reconcile-board'
export const inject = ['tools']

const ROOT = dirname(dirname(fileURLToPath(import.meta.url)))
const BRIDGE = join(ROOT, 'dsh', 'bridge.py')
const PY_CANDIDATE = process.env.DSH_RECONCILE_PYTHON
  ? [process.env.DSH_RECONCILE_PYTHON]
  : ['python3', 'python']
const LIST_TIMEOUT_MS = 30000
const CALL_TIMEOUT_MS = 600000

function parseJson(text) {
  const trimmed = String(text || '').trim()
  if (!trimmed) return null
  try {
    return JSON.parse(trimmed)
  } catch {
    const lines = trimmed.split('\n')
    for (let i = lines.length - 1; i >= 0; i -= 1) {
      try {
        return JSON.parse(lines[i])
      } catch {
        /* keep scanning older lines */
      }
    }
    return null
  }
}

function probe(python) {
  const res = spawnSync(python, [BRIDGE, '--list'], {
    encoding: 'utf8',
    timeout: LIST_TIMEOUT_MS,
    windowsHide: true,
    maxBuffer: 8 * 1024 * 1024,
  })
  if (res.error || res.status !== 0) return null
  const data = parseJson(res.stdout)
  if (!data || !Array.isArray(data.tools) || data.tools.length === 0) return null
  return data
}

function callTool(python, tool, args) {
  return new Promise((resolve) => {
    let child
    try {
      child = spawn(python, [BRIDGE, tool, JSON.stringify(args || {})], {
        stdio: ['ignore', 'pipe', 'pipe'],
        windowsHide: true,
      })
    } catch (err) {
      resolve({ text: `cannot start ${python}: ${err && err.name ? err.name : 'error'}`, isError: true })
      return
    }
    let stdout = ''
    let stderr = ''
    let settled = false
    const finish = (value) => {
      if (settled) return
      settled = true
      clearTimeout(timer)
      resolve(value)
    }
    const timer = setTimeout(() => {
      try { child.kill('SIGKILL') } catch { /* already gone */ }
      finish({ text: `tool ${tool} timed out after ${Math.round(CALL_TIMEOUT_MS / 1000)}s`, isError: true })
    }, CALL_TIMEOUT_MS)
    child.stdout.on('data', (chunk) => { stdout += chunk.toString('utf8') })
    child.stderr.on('data', (chunk) => { stderr += chunk.toString('utf8') })
    child.on('error', (err) => {
      finish({ text: `cannot run bridge: ${err && err.name ? err.name : 'error'}`, isError: true })
    })
    child.on('close', (code) => {
      const data = parseJson(stdout)
      if (data && typeof data.text === 'string') {
        finish(data)
        return
      }
      const tail = (stderr || stdout || '').trim().split('\n').slice(-3).join(' | ').slice(0, 400)
      finish({ text: `bridge exited with code ${code}${tail ? ': ' + tail : ''}`, isError: true })
    })
  })
}

function renderText(value) {
  if (value && typeof value === 'object' && typeof value.text === 'string') {
    return value.text || '(no output)'
  }
  if (typeof value === 'string') return value || '(no output)'
  try {
    return JSON.stringify(value, null, 2)
  } catch {
    return String(value)
  }
}

export function apply(ctx) {
  let ready = null
  let python = null
  for (const candidate of PY_CANDIDATE) {
    const listed = probe(candidate)
    if (listed) {
      ready = listed
      python = candidate
      break
    }
  }
  if (!ready) {
    // Python 3 is required at runtime (stdlib only). Never crash the host:
    // report nothing registered and let the user install python3 and restart.
    return
  }
  for (const tool of ready.tools) {
    ctx.tools.register({
      name: tool.name,
      description: tool.description,
      parameters: tool.inputSchema,
      output: {
        schema: { type: 'object', additionalProperties: true },
        render: (_args, value) => [{ type: 'text', text: renderText(value) }],
      },
      timeoutMs: CALL_TIMEOUT_MS,
      execute: async (args) => callTool(python, tool.name, args || {}),
    })
  }
}
