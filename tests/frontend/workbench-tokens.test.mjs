import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { contrastRatio } from '../../apps/web/src/utils/collegeThemes.js';

test('workbench reading surfaces, actions, field edges and dark navigation remain accessible', () => {
  const css = readFileSync(new URL('../../apps/web/src/styles/workbench/tokens.css', import.meta.url), 'utf8');
  const colors = Object.fromEntries([...css.matchAll(/--color-([a-z0-9-]+):\s*(#[a-f0-9]{6})\s*;/gi)].map(match => [match[1], match[2]]));
  for (const surface of ['paper', 'paper-2', 'paper-3']) {
    for (const text of ['ink', 'ink-2', 'muted']) assert.ok(contrastRatio(colors[text], colors[surface]) >= 4.5, `${text}/${surface}`);
    for (const control of ['field-edge', 'focus']) assert.ok(contrastRatio(colors[control], colors[surface]) >= 3, `${control}/${surface}`);
  }
  for (const surface of ['graphite', 'graphite-raised']) {
    for (const text of ['graphite-ink', 'graphite-muted']) assert.ok(contrastRatio(colors[text], colors[surface]) >= 4.5, `${text}/${surface}`);
    assert.ok(contrastRatio(colors.accent, colors[surface]) >= 3);
  }
  for (const action of ['accent', 'accent-hover']) assert.ok(contrastRatio(colors['accent-ink'], colors[action]) >= 4.5, action);
  for (const status of ['success', 'error', 'warning', 'info']) assert.ok(contrastRatio(colors[status], colors[status + '-surface']) >= 4.5, status);
});
