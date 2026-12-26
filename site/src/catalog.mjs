import { readFileSync, readdirSync } from 'node:fs';
import { strict as assert } from 'node:assert';

export const base = '/skills/';
export const repo = 'https://github.com/Skr0ls/skills';

const read = (file) => readFileSync('../' + file, 'utf8');
export const workflow = read('docs/workflow.md');
export const agentsGuide = read('docs/organizing-agents.md');

function sections(markdown, heading) {
  const parts = markdown.split(heading);
  const result = new Map();
  for (let i = 1; i < parts.length; i += 2) {
    assert(!result.has(parts[i]), 'Duplicate section ' + parts[i]);
    result.set(parts[i], parts[i + 1].trim());
  }
  return result;
}

export const chapters = sections(read('README.md'), /^## (.+)$/m);
export const examples = sections(read('docs/examples.md'), /^## (.+)$/m);

const categories = sections(chapters.get('Skill catalog'), /^### (.+)$/m);
export const groups = Array.from(categories, ([label, table]) => {
  const rows = table.matchAll(/^\| \[([\w-]+)\]\(skills\/\1\/SKILL\.md\) \| (.+?) \|/gm);
  const skills = Array.from(rows, ([, name, summary]) => ({ name, summary }));
  assert(skills.length, 'Empty catalog category ' + label);
  return { label, skills };
});

const names = groups.flatMap(group => group.skills.map(skill => skill.name)).sort();
const published = readdirSync('../skills/', { withFileTypes: true })
  .filter(entry => entry.isDirectory()).map(entry => entry.name).sort();
assert.deepEqual(names, published, 'Check README catalog against skills/');
assert.deepEqual([...examples.keys()].filter(key => key.startsWith('Try ')).sort(),
  names.map(name => 'Try ' + name), 'Check skill examples in docs/examples.md');
