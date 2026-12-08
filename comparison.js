'use strict';
const slider = document.getElementById('m42-divider');
const reference = document.getElementById('m42-reference');
const experiment = document.getElementById('m42-result');
const comparison = document.getElementById('comparison');
const viewport = document.getElementById('comparison-viewport');
const status = document.getElementById('comparison-status');
const fit = document.getElementById('view-fit');
const pixels = document.getElementById('view-pixels');
const controls = [slider, fit, pixels, document.getElementById('show-reference'), document.getElementById('show-split'), document.getElementById('show-result')];
let ready = false;
let pixelView = false;
function updateComparison() {
  const percentage = Math.max(0, Math.min(100, Number(slider.value)));
  experiment.style.clipPath = `inset(0 ${100-percentage}% 0 0)`;
  document.getElementById('divider').style.left = `${percentage}%`;
  document.getElementById('divider-value').value = `${percentage}% experiment`;
  slider.setAttribute('aria-valuetext', `${percentage}% experiment, ${100-percentage}% reference`);
  document.getElementById('experiment-label').hidden = percentage === 0;
  document.getElementById('reference-label').hidden = percentage === 100;
}
function setView(usePixels) {
  if (!ready) return;
  pixelView = usePixels;
  comparison.style.width = pixelView ? `${reference.naturalWidth}px` : '100%';
  fit.setAttribute('aria-pressed', String(!pixelView));
  pixels.setAttribute('aria-pressed', String(pixelView));
  viewport.scrollLeft = 0;
  viewport.scrollTop = 0;
  status.textContent = `${reference.naturalWidth} × ${reference.naturalHeight} saved image pixels. ` +
    (pixelView ? 'One image pixel per CSS pixel; scroll to inspect. ' : 'Fit to the available width. ') +
    'Reference and experiment share the same view.';
}
function checkImages() {
  ready = false;
  controls.forEach(control => { control.disabled = true; });
  if (!reference.complete || !experiment.complete) return;
  if (!reference.naturalWidth || !experiment.naturalWidth) {
    status.textContent = 'An image could not load. Check the images folder or open the direct image links below.';
    return;
  }
  if (reference.naturalWidth !== experiment.naturalWidth || reference.naturalHeight !== experiment.naturalHeight) {
    experiment.hidden = true;
    document.getElementById('divider').hidden = true;
    status.textContent = 'The saved image dimensions differ. Use matching aligned images for an overlay comparison.';
    return;
  }
  ready = true;
  experiment.hidden = false;
  document.getElementById('divider').hidden = false;
  controls.forEach(control => { control.disabled = false; });
  setView(pixelView);
  updateComparison();
}
slider.addEventListener('input', updateComparison);
fit.addEventListener('click', () => setView(false));
pixels.addEventListener('click', () => setView(true));
for (const [id, value] of [['show-reference', '0'], ['show-split', '50'], ['show-result', '100']]) {
  document.getElementById(id).addEventListener('click', () => {
    slider.value = value;
    updateComparison();
  });
}
for (const image of [reference, experiment]) {
  image.addEventListener('load', checkImages);
  image.addEventListener('error', checkImages);
}
checkImages();
