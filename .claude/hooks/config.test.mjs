// Consistency and hygiene of the Claude configuration in this repository.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { basename, dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..')
const read = (...p) => readFileSync(join(root, ...p), 'utf8')
const skills = readdirSync(join(root, '.claude', 'skills'))
const agents = readdirSync(join(root, '.claude', 'agents')).map((f) => basename(f, '.md'))
const claudeMd = read('CLAUDE.md')

function frontmatter(text) {
  const block = text.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n/)
  assert.ok(block, 'frontmatter missing')
  return Object.fromEntries(block[1].split(/\r?\n/).map((l) => [l.slice(0, l.indexOf(':')), l.slice(l.indexOf(':') + 1).trim()]))
}

const docs = [
  ...skills.map((s) => [s, read('.claude', 'skills', s, 'SKILL.md')]),
  ...agents.map((a) => [a, read('.claude', 'agents', `${a}.md`)]),
]

test('name matches the path, description is usable, CLAUDE.md mentions it', () => {
  for (const [name, text] of docs) {
    const fm = frontmatter(text)
    assert.equal(fm.name, name)
    assert.ok(fm.description.length > 40 && fm.description.length < 1024, name)
    assert.ok(!/: /.test(fm.description), `${name}: ": " breaks plain YAML`)
    assert.ok(claudeMd.includes(`\`${name}\``), `${name} missing in CLAUDE.md`)
  }
})

test('skill folders contain only SKILL.md', () => {
  for (const s of skills) assert.deepEqual(readdirSync(join(root, '.claude', 'skills', s)), ['SKILL.md'])
})

test('no hidden characters, links to scripts or dynamic commands in skills and agents', () => {
  for (const [name, text] of docs) {
    assert.ok(!/[\u200B-\u200F\u202A-\u202E\u2060-\u2064\uFEFF\u{E0000}-\u{E007F}]/u.test(text), `${name}: invisible characters`)
    assert.ok(!/https?:\/\//.test(text), `${name}: external URL`)
    assert.ok(!/!`|^```!/m.test(text), `${name}: command that runs on load`)
    assert.ok(!/^hooks:/m.test(text), `${name}: hooks in frontmatter`)
  }
})

test('every configured hook script exists', () => {
  const used = [...read('.claude', 'settings.json').matchAll(/hooks\/([\w-]+\.mjs)/g)].map((m) => m[1])
  assert.ok(used.length > 0)
  for (const f of used) assert.ok(existsSync(join(root, '.claude', 'hooks', f)), f)
})
