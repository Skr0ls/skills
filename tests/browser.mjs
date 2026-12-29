import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { after, before, test } from 'node:test';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { chromium } from 'playwright-core';

const dir = mkdtempSync(join(tmpdir(), 'portable-skills-'));
let browser;

before(async () => {
  browser = await chromium.launch();
});

after(async () => {
  await browser?.close();
  rmSync(dir, { recursive: true, force: true });
});

async function openPage(t) {
  const page = await browser.newPage({ offline: true });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.setDefaultTimeout(5000);
  t.after(async () => {
    await page.close();
    assert.deepEqual(errors, []);
  });
  return page;
}

function render(script, data, ...args) {
  const path = fileURLToPath(new URL('../' + script, import.meta.url));
  return execFileSync('python3', ['-B', path, ...args], {
    cwd: dir, input: JSON.stringify(data), encoding: 'utf8',
    env: { ...process.env, TMPDIR: dir, TEMP: dir, TMP: dir },
  }).trim();
}

const plan = 'skills/plan-proposal/scripts/render_plan.py';
const question = {
  id: 1, question: 'On timeout?', proposal: 'Retry', why: 'Reuse the ID.', alternatives: ['Stop'],
};
const trace = {
  title: 'Retry',
  steps: [
    { event: 'Submit', states: { '1A': 'Pending', '1B': 'Pending' } },
    { event: 'Timeout', states: { '1A': 'Retrying', '1B': 'Stopped' }, pause: true },
    { event: 'Reply', states: { '1A': 'Done', '1B': 'Stopped' } },
  ],
};

test('repeated question numbers in inline rounds keep separate replies', async t => {
  const page = await openPage(t);
  const round = title => render(plan, { title, items: [question] }, '--fragment');
  await page.setContent(round('First') + round('Revised'));

  const outputs = page.locator('output');
  await page.locator('[value="1A"]').first().click();
  await page.locator('[value="1B"]').last().click();
  assert.deepEqual(await outputs.allTextContents(), ['1A', '1B']);

  await page.locator('button[aria-controls]').last().click();
  await page.locator('textarea').last().fill('Wait');
  assert.deepEqual(await outputs.allTextContents(), ['1A', '1 — Wait']);
  const ids = await page.locator('[id]').evaluateAll(nodes => nodes.map(n => n.id));
  assert.equal(new Set(ids).size, ids.length);
  for (const button of await page.locator('button[aria-controls]').all()) {
    const controlsOwnField = await button.evaluate(b => {
      const field = document.getElementById(b.getAttribute('aria-controls'));
      return field === b.closest('details').querySelector('textarea');
    });
    assert.ok(controlsOwnField);
  }
});

test('saved plan keeps settled decisions and playback out of the copied reply', async t => {
  const page = await openPage(t);
  const file = render(plan, {
    title: 'Import', settled: ['Start on Jan. 5.'],
    items: [{ ...question, playback: trace }, { ...question, id: 2 }],
  }, join(dir, 'plan.html'));
  await page.goto(pathToFileURL(file).href);
  await page.locator('.settled summary').click();
  assert.equal(await page.locator('.settled li').innerText(), 'Start on Jan. 5.');
  await page.getByRole('button', { name: 'Next', exact: true }).click();
  assert.equal(await page.locator('footer button').isDisabled(), true);

  await page.locator('[value="1B"]').click();
  await page.locator('#p2 button[aria-controls]').click();
  await page.locator('#custom2').fill('Wait\nCheck first');
  const reply = '1B\n2 — Wait\n  Check first';
  assert.equal(await page.locator('output').textContent(), reply);

  await page.evaluate(() => Object.defineProperty(navigator, 'clipboard', {
    value: { writeText: async text => { window.copied = text; } },
  }));
  await page.locator('footer button').click();
  assert.equal(await page.evaluate(() => window.copied), reply);

  await page.locator('[value="2A"]').click();
  assert.equal(await page.locator('output').textContent(), '1B, 2A');
  await page.locator('[value="2A"]').click();
  assert.equal(await page.locator('output').textContent(), '1B');
});

test('clipboard denial leaves the current reply selected for manual copying', async t => {
  const page = await openPage(t);
  await page.setContent(render(plan, { title: 'Retry', items: [question] }, '--fragment'));
  await page.evaluate(() => Object.defineProperty(navigator, 'clipboard', {
    value: { writeText: async () => { throw new Error('Denied'); } },
  }));
  await page.locator('[value="1A"]').click();
  await page.locator('footer button').click();
  assert.match(await page.locator('[role="status"]').innerText(), /manually/);
  assert.equal(await page.evaluate(() => window.getSelection().toString()), '1A');

  await page.locator('[value="1B"]').click();
  assert.equal(await page.locator('[role="status"]').innerText(), '');
});

test('grill-me pauses at the disputed step and allows manual navigation', async t => {
  const page = await openPage(t);
  const file = render('skills/grill-me/scripts/show_interview.py', trace, '--headless');
  await page.clock.install();
  await page.goto(pathToFileURL(file).href);
  const frame = page.locator('li:visible');
  assert.match(await frame.innerText(), /Submit/);
  await page.getByRole('button', { name: 'Play' }).click();
  await page.clock.runFor(5000);
  assert.match(await frame.innerText(), /Timeout/);
  assert.equal(await page.locator('[data-play]').innerText(), 'Play');

  const next = page.getByRole('button', { name: 'Next' });
  await next.click();
  assert.match(await frame.innerText(), /Reply/);
  assert.ok(await next.isDisabled());
  await page.getByRole('slider').press('Home');
  assert.match(await frame.innerText(), /Submit/);
  assert.ok(await page.getByRole('button', { name: 'Previous' }).isDisabled());
});

test('report links stay with their rows after numeric sorting', async t => {
  const page = await openPage(t);
  const file = render('.agents/skills/report/scripts/render_report.py', {
    title: 'Review', summary: 'Inspect the shortest run.',
    sections: [
      { title: 'Runs', blocks: [{
        type: 'table', columns: ['Run', 'Seconds'],
        rows: [['First', 10], [{ value: 'Second', to: 'evidence' }, 2]],
      }] },
      { id: 'evidence', title: 'Evidence', blocks: [{ type: 'text', text: 'Second run' }] },
    ],
  }, join(dir, 'report.html'));
  await page.goto(pathToFileURL(file).href);
  await page.getByRole('button', { name: 'Seconds' }).click();
  await page.locator('tbody tr').first().getByRole('link', { name: 'Second' }).click();
  await page.waitForURL('**#evidence');
  assert.equal(await page.locator(':target').getAttribute('id'), 'evidence');
});
