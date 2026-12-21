import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../../skills/', import.meta.url));
const workflowIds = new Set(['ps-design', 'ps-review']);

function readSkill(id) {
  const path = join(root, id, 'SKILL.md');
  const source = readFileSync(path, 'utf8');
  const header = /^---\r?\n([\s\S]*?)\r?\n---\r?\n/.exec(source);
  if (!header) throw new Error(`Missing skill frontmatter in ${path}`);

  const { name, description } = Bun.YAML.parse(header[1]);
  const content = source.slice(header[0].length).trim();
  return { id, name, description: description.trim(), path, content };
}

export default {
  id: 'portable-skills',
  async setup(ctx) {
    const skills = readdirSync(root, { withFileTypes: true })
      .filter(entry => entry.isDirectory() && !entry.name.startsWith('.'))
      .map(entry => readSkill(entry.name));

    await ctx.skill.transform(editor => {
      for (const skill of skills) {
        if (!workflowIds.has(skill.id) && !editor.get(skill.id)) editor.add(skill);
      }
    });

    await ctx.command.transform(editor => {
      for (const skill of skills) {
        if (!workflowIds.has(skill.id)) continue;

        editor.add({
          name: skill.id,
          description: skill.description,
          async execute({ sessionID, prompt, delivery }) {
            await ctx.session.prompt({
              ...prompt, sessionID, delivery,
              text: skill.content + '\n\nExplicit request for ' + skill.id + ': ' + (prompt.text ?? ''),
            });
          },
        });
      }
    });
  },
};
