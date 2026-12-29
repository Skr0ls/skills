import { execFileSync } from 'node:child_process';
import { defineCollection } from 'astro:content';
import { docsSchema } from '@astrojs/starlight/schema';
import { renderMermaidSVG } from 'beautiful-mermaid';
import { agentsGuide, base, chapters, examples, groups, repo, workflow } from './catalog.mjs';
import planDemo from './plan-demo.json';

function workflowUsage(name: string) {
  const table = chapters.get('Quick start').match(/^\| Client \| .*\n(?:\| .*\n)+/m)?.[0];
  if (!table?.includes('ps-review')) throw new Error('Missing workflow command table in README');

  return '## Run this command\n\n' + table.trim().replaceAll('ps-review', name) +
    '\n\nAppend your request. With a selective install, select `' + name + '` by name in your client.';
}

function installCommand(name: string) {
  const command = 'npx skills add Skr0ls/skills/skills --skill ' + name;
  if (!name.startsWith('ps-')) return command;

  const line = chapters.get('Quick start').split('\n').find((line: string) => line.startsWith(command + ' '));
  if (!line) throw new Error('Missing workflow install command for ' + name);
  return line;
}

function interactivePlan() {
  // Use the pure renderer. The CLI also cleans up old plans on the user's machine.
  const fragment = execFileSync(process.platform === 'win32' ? 'python' : 'python3', [
    '-B', '-X', 'utf8', '-c',
    'import json, sys, render_plan; print(render_plan.render(json.load(sys.stdin), fragment=True))',
  ], {
    cwd: '../skills/plan-proposal/scripts',
    input: JSON.stringify(planDemo),
    encoding: 'utf8',
  });
  return '<div id="plan-proposal" class="not-content" data-pagefind-ignore>\n' + fragment + '\n</div>';
}

function siteLinks(text: string) {
  return text
    .replace(/\]\((?:docs\/examples\.md|examples\.md)?#try-([\w-]+)\)/g, '](' + base + 'catalog/$1/)')
    .replace(/\]\((?:docs\/)?examples\.md#carry-one-decision-through-delivery\)/g, '](' + base + 'workflows/#carry-one-decision-through-delivery)')
    .replaceAll('](workflow.md#', '](' + base + 'workflows/#')
    .replaceAll('](organizing-agents.md)', '](' + base + 'organizing-agents/)')
    .replaceAll('](../README.md#run-a-workflow-command)', '](' + base + 'getting-started/#run-a-workflow-command)')
    .replaceAll('](../README.md#', '](' + repo + '#')
    .replace(/\]\((?:\.\.\/)?skills\/([^)]+)\)/g, (_, path) => {
      const view = path.endsWith('/') ? 'tree' : 'blob';
      return '](' + repo + '/' + view + '/main/skills/' + path + ')';
    })
    .replace('](docs/publishing.md#', '](' + repo + '/blob/main/docs/publishing.md#')
    .replaceAll('](#install-the-plugin)', '](' + base + 'getting-started/#install-the-plugin)')
    .replace(/\]\(#(global-installation|before-reinstalling)\)/g, '](' + base + 'installation/#$1)');
}

export const collections = {
  docs: defineCollection({
    schema: docsSchema(),
    loader: {
      name: 'portable-skills',
      async load({ store, parseData, renderMarkdown }) {
        store.clear();

        async function page(id: string, title: string, text: string, description?: string) {
          const body = siteLinks(text);
          const data = await parseData({ id, data: { title, description } });
          const rendered = await renderMarkdown(body);
          if (id === 'getting-started') {
            // Markdown would transform the JavaScript inside the renderer's HTML.
            const marker = '<div id="import-demo"></div>';
            if (!rendered.html.includes(marker)) throw new Error('Missing plan preview in the README');
            rendered.html = rendered.html.replace(marker, interactivePlan);
          }
          store.set({ id, data, body, rendered });
        }

        const walkthrough = chapters.get('One task, three skills').replace(
          /^!\[.*\]\(assets\/plan-proposal\.png\)$/m, '<div id="import-demo"></div>');
        await page('getting-started', 'Quick start', chapters.get('Quick start') +
          '\n\n## One task, three skills\n\n' + walkthrough);
        await page('installation', 'Installation options', chapters.get('Installation options'));
        await page('updating', 'Updating', chapters.get('Updating'));
        await page('organizing-agents', 'Organize AGENTS.md', agentsGuide.replace(/^# .*\n/, ''),
          'Decide which rules to keep inline and when to link a project guide. Test the result with a small change.');

        const guide = workflow.replace(/^# .*\n/, '').replace(/`{3}mermaid\n([\s\S]*?)`{3}/g, (_, source: string) => {
          const title = source.match(/^[ \t]*accTitle:[ \t]*(.+)$/m);
          if (!title) throw new Error('Missing accTitle in workflow diagram');

          const label = title[1].replaceAll('&', '&amp;').replaceAll('"', '&quot;');
          const svg = renderMermaidSVG(source.replace(title[0], ''), {
            bg: 'var(--sl-color-bg)', fg: 'var(--sl-color-text)', transparent: true,
          });
          return '<div class="diagram" role="img" aria-label="' + label + '">' + svg + '</div>';
        });
        const team = 'Carry one decision through delivery';
        await page('workflows', 'How to combine skills', guide + '\n\n## ' + team + '\n\n' + examples.get(team));

        for (const { skills } of groups) {
          for (const { name, summary } of skills) {
            const isCommand = name.startsWith('ps-');
            const demo = name === 'plan-proposal'
              ? '[Try the interactive import plan](' + base + 'getting-started/#plan-proposal)'
              : '';
            const install = '```sh\n' + installCommand(name) + '\n```';
            await page('catalog/' + name, name, [
              summary, isCommand ? workflowUsage(name) : demo, '## Example', examples.get('Try ' + name),
              isCommand ? '## Install with supporting skills' : '## Install this skill', install,
              '[Full plugin](' + base + 'getting-started/) · [Skill instructions](' + repo + '/blob/main/skills/' + name + '/SKILL.md)',
            ].join('\n\n'), summary);
          }
        }
      },
    },
  }),
};
