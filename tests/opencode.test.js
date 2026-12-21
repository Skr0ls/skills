import { expect, test } from 'bun:test';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import plugin from '../integrations/opencode/index.js';

test('registers portable skills once and keeps existing definitions', async () => {
  const skills = new Map();
  const editor = {
    get: id => skills.get(id),
    add(skill) {
      expect(skills.has(skill.id)).toBe(false);
      skills.set(skill.id, skill);
    },
  };
  const ctx = {
    skill: { transform: apply => apply(editor) },
  };
  await plugin.setup(ctx);

  const root = fileURLToPath(new URL('../skills/', import.meta.url));
  const ids = readdirSync(root, { withFileTypes: true })
    .filter(entry => entry.isDirectory())
    .map(entry => entry.name);
  expect([...skills.keys()].sort()).toEqual(ids.sort());

  for (const [id, skill] of skills) {
    expect(skill.name).toBe(id);
    expect(skill.path).toBe(join(root, id, 'SKILL.md'));
    expect(skill.description.length).toBeGreaterThan(0);
    const [, metadata, ...body] = readFileSync(skill.path, 'utf8').split(/^---\r?$/m);
    expect(skill.description).toBe(Bun.YAML.parse(metadata).description.trim());
    expect(skill.content).toBe(body.join('---').trim());
  }

  const local = { id: 'code-review', content: 'Project rules' };
  skills.set(local.id, local);
  await plugin.setup(ctx);
  expect(skills.get(local.id)).toBe(local);
});
