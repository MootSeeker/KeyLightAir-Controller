// PreToolUse (Edit, Write, NotebookEdit): files in Docs/reverse-engineering/raw/ are append-only.
import { existsSync, readFileSync } from 'node:fs'
import { basename, dirname, relative, isAbsolute, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..')

export function check(file, exists = existsSync, root = ROOT) {
  if (!file) return null
  const path = resolve(root, file)
  const rel = relative(resolve(root, 'Docs', 'reverse-engineering', 'raw'), path)
  const inside = rel !== '' && !rel.startsWith('..') && !isAbsolute(rel)
  if (!inside || basename(path) === 'README.md' || !exists(path)) return null
  return `${basename(path)} is raw evidence and append-only. Write a new file that names the old one and says what was wrong.`
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const input = JSON.parse(readFileSync(0, 'utf8'))
  const reason = check(input.tool_input?.file_path ?? input.tool_input?.notebook_path)
  if (reason) {
    process.stderr.write(`Blocked by guard-evidence (CLAUDE.md): ${reason}\n`)
    process.exit(2)
  }
}
