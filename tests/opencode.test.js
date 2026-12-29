import { expect, test } from 'bun:test';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import plugin from '../integrations/opencode/index.js';

const root = fileURLToPath(new URL('../skills/', import.meta.url));
const catalog = readdirSync(root, { withFileTypes: true })
  .filter(entry => entry.isDirectory())
  .map(entry => entry.name)
  .sort();
const workflows = catalog.filter(id => id.startsWith('ps-'));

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
    command: { transform: apply => apply({ add() {} }) },
  };
  await plugin.setup(ctx);

  const ids = catalog.filter(id => !workflows.includes(id));
  expect([...skills.keys()].sort()).toEqual(ids);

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
  expect([...skills.keys()].sort()).toEqual(ids);
});

test('exposes workflows as explicit commands in the current session', async () => {
  const commands = [];
  const prompts = [];
  await plugin.setup({
    skill: { transform() {} },
    command: { transform: apply => apply({ add: command => commands.push(command) }) },
    session: { prompt: prompt => prompts.push(prompt) },
  });

  expect(commands.map(command => command.name).sort()).toEqual(workflows);
  expect(prompts).toHaveLength(0);

  for (const [index, command] of commands.entries()) {
    const source = readFileSync(new URL(`../skills/${command.name}/SKILL.md`, import.meta.url), 'utf8');
    const [, , ...body] = source.split(/^---\r?$/m);
    const metadata = readFileSync(new URL(`../skills/${command.name}/agents/openai.yaml`, import.meta.url), 'utf8');
    expect(command.description).toBe(Bun.YAML.parse(metadata).interface.short_description);
    expect(command.description.length).toBeGreaterThan(0);

    const text = 'Review AUTH-42\nKeep this in chat.';
    await command.execute({ sessionID: 'here', prompt: { text, agent: 'plan' }, delivery: 'queue' });
    expect(prompts).toHaveLength(index + 1);
    expect(prompts[index]).toEqual({
      sessionID: 'here', agent: 'plan', delivery: 'queue',
      text: body.join('---').trim() + '\n\nExplicit request for ' + command.name + ': ' + text,
    });
  }
});
