// PreToolUse (Bash, PowerShell): git rules, no foreign skills, raw evidence stays untouched (see CLAUDE.md).
// Catches mistakes, not attackers: a command hidden in a script or a nested shell is not seen.
import { readFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { resolve } from 'node:path'

/** Removes heredoc bodies and quoted text, so that messages and file contents are not read as commands. */
function skeletonOf(cmd) {
  return cmd
    .replace(/<<-?[ \t]*(['"]?)(\w+)\1([^\n]*)\n[\s\S]*?\n[ \t]*\2(?!\w)/g, '$3')
    .replace(/@(['"])\r?\n[\s\S]*?\r?\n\1@/g, "''")
    .replace(/'([^'\s]*)'/g, '$1')
    .replace(/"([^"\s]*)"/g, '$1')
    .replace(/'[^']*'/g, "''")
    .replace(/"(?:[^"\\`]|[\\`][\s\S])*"/g, '""')
}

const GIT = /^git(?:\.exe)?((?:\s+(?:-[cC]\s+\S+|--?[\w-]+(?:=\S+)?))*)\s+([a-z][\w-]*)\b(.*)$/
const FETCH = /\b(curl|wget|iwr|irm|invoke-webrequest|invoke-restmethod|start-bitstransfer)\b|\bgit\s+clone\b|\bgh\s+repo\s+clone\b/i
const CLAUDE_CONFIG = /\.claude[\\/]+(skills|agents|hooks|commands|plugins)\b/i
const RAW = /reverse-engineering[\\/]+raw\b/i
const PRIVATE = /reverse-engineering[\\/]+private\b|\.pcapng?\b/i
const isMain = (b) => b === 'main' || b === 'master'

function checkForeignCode(skeleton, segments) {
  if (/\bclaude(\.exe|\.cmd)?\s+plugins?\s+(install|i|marketplace\s+add|enable)\b/i.test(skeleton))
    return 'No plugins or marketplaces. Write the skill in .claude/skills/ instead.'
  if (/\bclaude(\.exe|\.cmd)?\s+mcp\s+add/i.test(skeleton))
    return 'No new MCP servers without the user. Ask them to add it themselves if they want it.'
  if (segments.some((s) => /^(npx|bunx|pnpm\s+dlx|yarn\s+dlx|npm\s+(exec|x)|gh)\b.*\bskills?\b/i.test(s)))
    return 'No skill installers. Write the skill in .claude/skills/ instead.'
  if (segments.some((s) => FETCH.test(s) && CLAUDE_CONFIG.test(s)))
    return 'Nothing is downloaded into .claude/. Skills, agents and hooks are written by hand.'
  if (/\b(curl|wget|iwr|irm|invoke-webrequest|invoke-restmethod)\b[^\n;]*\|\s*(sudo\s+)?((ba|z|da)?sh|iex|invoke-expression|pwsh|powershell)\b/i.test(skeleton)
    || /\b(iex|invoke-expression)\b[^\n;]*\b(iwr|irm|invoke-webrequest|invoke-restmethod|downloadstring)\b/i.test(skeleton))
    return 'No download piped into a shell.'
  return null
}

function checkGit(sub, rest, branch) {
  switch (sub) {
    case 'push': {
      if (/(^|\s)(--force\b|--force-with-lease\b|-f\b|\+\S)/.test(rest)) return 'No force-push (git rule 6).'
      const refspecs = rest.trim().split(/\s+/).filter((a) => a && !a.startsWith('-')).slice(1)
      const toMain = refspecs.some((r) => /(^|:)(refs\/heads\/)?(main|master)$/.test(r))
      if (toMain || /(^|\s)(--all|--mirror)\b/.test(rest) || (isMain(branch) && refspecs.every((r) => r === 'HEAD')))
        return 'No push to main (git rule 1). Push a topic branch and open a pull request.'
      return null
    }
    case 'commit':
      if (/--no-verify\b|(^|\s)-[a-zA-Z]*n[a-zA-Z]*(\s|$)/.test(rest)) return 'No --no-verify (git rule 6).'
      if (isMain(branch))
        return 'No commits on main (git rule 1). Create a topic branch first: git switch -c <type>/<topic>.'
      return null
    case 'merge':
    case 'rebase':
      if (isMain(branch) && !/--(abort|continue|quit)\b/.test(rest))
        return `No local ${sub} on main (git rules 5 and 6). Use a pull request.`
      return null
    case 'reset':
      return /--hard\b/.test(rest) ? 'git reset --hard discards work. Ask the user first.' : null
    case 'add':
      return /(^|\s)(-f|--force)\b/.test(rest) && PRIVATE.test(rest)
        ? 'Private evidence stays out of git (git rule 7).' : null
    case 'rm':
    case 'mv':
      return RAW.test(rest) ? 'Raw evidence is append-only. Add a new file that names the old one.' : null
    default:
      return null
  }
}

/** Returns a reason if the command breaks a rule, otherwise null. `branch` is '' while there is no commit yet. */
export function check(cmd, branch) {
  const skeleton = skeletonOf(cmd)
  const segments = skeleton
    .split(/&&|\|\||[;|\n]/)
    .map((s) => s.trim().replace(/^[({&]\s*/, '').replace(/^(?:\w+=\S*\s+)+/, ''))

  const foreign = checkForeignCode(skeleton, segments)
  if (foreign) return foreign

  let current = branch
  for (const s of segments) {
    if (/^(rm|mv|del|erase|ri|mi|remove-item|move-item|clear-content|set-content|truncate|sed\s+(-\S+\s+)*-i)\b/i.test(s) && RAW.test(s))
      return 'Raw evidence is append-only. Add a new file that names the old one.'
    if (/^gh\s+pr\s+merge\b/.test(s))
      return 'Merging is up to the user (git rule 5). Ask them to merge.'
    const m = s.match(GIT)
    if (!m) continue
    const [, , sub, rest] = m
    const reason = checkGit(sub, rest, current)
    if (reason) return reason
    // Follow branch changes inside one command line.
    const created = (sub === 'switch' || sub === 'checkout') && rest.match(/^\s+(?:-[cCbB]\s+)?([^-\s]\S*)\s*$/)
    if (created && !rest.includes(' -- ')) current = created[1]
  }
  return null
}

function currentBranch(cwd) {
  for (const dir of [cwd, process.env.CLAUDE_PROJECT_DIR].filter(Boolean)) {
    const inside = spawnSync('git', ['-C', dir, 'rev-parse', '--git-dir'], { encoding: 'utf8' })
    if (inside.status !== 0) continue
    const r = spawnSync('git', ['-C', dir, 'rev-parse', '--abbrev-ref', 'HEAD'], { encoding: 'utf8' })
    return r.status === 0 ? r.stdout.trim() : ''
  }
  return ''
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const input = JSON.parse(readFileSync(0, 'utf8'))
  const reason = check(String(input.tool_input?.command ?? ''), currentBranch(input.cwd))
  if (reason) {
    process.stderr.write(`Blocked by guard-shell (CLAUDE.md): ${reason}\n`)
    process.exit(2)
  }
}
