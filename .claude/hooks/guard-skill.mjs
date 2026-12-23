// PreToolUse (Skill and the plugin tools): skills of this repository and skills by Anthropic may run.
// The lists are names, not signatures: they rely on nobody installing a foreign plugin under the same name.
// A new entry needs the user's OK after its origin was checked.
import { existsSync, readFileSync } from 'node:fs'
import { homedir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const SKILLS_DIR = resolve(dirname(fileURLToPath(import.meta.url)), '..', 'skills')
const USER_DIR = join(homedir(), '.claude')

// Plugins whose manifest names Anthropic as author, checked 2026-12-23.
const ANTHROPIC_PLUGINS = new Set([
  'anthropic-skills', 'cowork-plugin-management', 'design', 'engineering', 'frontend-design',
  'operations', 'product-management', 'productivity',
])

// Skills built into Claude Code.
const BUNDLED = new Set([
  'claude-api', 'claude-approvals', 'code-review', 'dataviz', 'eval-builder', 'fewer-permission-prompts', 'init',
  'keybindings-help', 'loop', 'plugin-authoring', 'run', 'schedule', 'security-review', 'simplify', 'update-config',
])

export function check(tool, input = {}, { skillsDir = SKILLS_DIR, userDir = USER_DIR } = {}) {
  if (tool !== 'Skill')
    return `${tool} is not used in this project. New skills and plugins are not installed; write the skill in .claude/skills/.`

  const name = String(input.skill ?? '').replace(/^\//, '')
  const parts = name.match(/^(?:([a-z0-9][a-z0-9-]*):)?([a-z0-9][a-z0-9-]*)$/)
  if (parts) {
    const [, plugin, skill] = parts
    if (plugin && ANTHROPIC_PLUGINS.has(plugin)) return null
    if (!plugin && existsSync(join(skillsDir, skill, 'SKILL.md'))) return null
    // A personal skill or command with the same name could replace the built-in one.
    const shadowed = existsSync(join(userDir, 'skills', skill)) || existsSync(join(userDir, 'commands', `${skill}.md`))
    if (!plugin && BUNDLED.has(skill) && !shadowed) return null
  }
  return `Skill "${name}" is neither self-written (.claude/skills/) nor on the Anthropic list in guard-skill.mjs. Do the work directly, or ask the user.`
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const input = JSON.parse(readFileSync(0, 'utf8'))
  const reason = check(input.tool_name, input.tool_input)
  if (reason) {
    process.stderr.write(`Blocked by guard-skill (CLAUDE.md): ${reason}\n`)
    process.exit(2)
  }
}
