'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '..', 'comparison.js'), 'utf8');
function fixture({loaded = true, mismatch = false, missing = false} = {}) {
  const ids = ['m42-divider','m42-reference','m42-result','comparison','comparison-viewport','comparison-status','view-fit','view-pixels','show-reference','show-split','show-result','divider','divider-value','experiment-label','reference-label'];
  const elements = Object.fromEntries(ids.map(id => [id, {
    style: {}, attributes: {}, listeners: {}, value: id === 'm42-divider' ? '50' : '',
    disabled: false, hidden: false, scrollLeft: 0, scrollTop: 0,
    complete: loaded, naturalWidth: missing ? 0 : 1571, naturalHeight: 1040,
    setAttribute(key, value) { this.attributes[key] = value; },
    addEventListener(event, callback) { this.listeners[event] = callback; },
    fire(event) { if (event !== 'click' || !this.disabled) this.listeners[event]?.(); }
  }]));
  if (mismatch) elements['m42-result'].naturalWidth = 100;
  vm.runInNewContext(source, {document: {getElementById: id => elements[id]}});
  return elements;
}

test('Fit/pixel view shares the image stage and comparison buttons retain scroll position', () => {
  const e = fixture();
  assert.equal(e.comparison.style.width, '100%');
  assert.equal(e['m42-result'].style.clipPath, 'inset(0 50% 0 0)');
  e['view-pixels'].fire('click');
  assert.equal(e.comparison.style.width, '1571px');
  assert.equal(e['view-pixels'].attributes['aria-pressed'], 'true');
  e['comparison-viewport'].scrollLeft = 230;
  e['comparison-viewport'].scrollTop = 140;
  e['show-reference'].fire('click');
  assert.equal(e['m42-result'].style.clipPath, 'inset(0 100% 0 0)');
  assert.equal(e['experiment-label'].hidden, true);
  assert.equal(e['reference-label'].hidden, false);
  e['show-result'].fire('click');
  assert.equal(e['m42-result'].style.clipPath, 'inset(0 0% 0 0)');
  assert.equal(e['experiment-label'].hidden, false);
  assert.equal(e['reference-label'].hidden, true);
  assert.equal(e['comparison-viewport'].scrollLeft, 230);
  assert.equal(e['comparison-viewport'].scrollTop, 140);
  e['show-split'].fire('click');
  assert.equal(e['m42-divider'].attributes['aria-valuetext'], '50% experiment, 50% reference');
  e['view-fit'].fire('click');
  assert.equal(e.comparison.style.width, '100%');
  assert.equal(e['comparison-viewport'].scrollLeft, 0);
  assert.equal(e['comparison-viewport'].scrollTop, 0);
});

test('Loading and missing images leave controls disabled with a useful error', () => {
  const loading = fixture({loaded: false});
  assert.equal(loading['view-pixels'].disabled, true);
  const missing = fixture({missing: true});
  assert.equal(missing['m42-divider'].disabled, true);
  assert.match(missing['comparison-status'].textContent, /direct image links/);
});

test('Dimension mismatch hides the overlay, then a matching load can recover', () => {
  const e = fixture({mismatch: true});
  assert.equal(e['m42-result'].hidden, true);
  assert.equal(e['view-pixels'].disabled, true);
  assert.match(e['comparison-status'].textContent, /dimensions differ/);
  e['m42-result'].naturalWidth = 1571;
  e['m42-result'].fire('load');
  assert.equal(e['m42-result'].hidden, false);
  assert.equal(e['view-pixels'].disabled, false);
});
