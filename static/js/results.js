const $ = (id) => document.getElementById(id);
const id = document.querySelector('main').dataset.id;
const api = `/api/inspection/${id}`;
const { colors: COLORS, status: STATUS } = JSON.parse(document.querySelector('main').dataset.config);
const LABELS = { safe: 'Marked as Safe', manual_review: 'Flagged for Manual Review', security_alert: 'Security Alert Confirmed' };
const pct = (v) => (v * 100).toFixed(1) + '%';
let data, current, zoom = 1, reviews = {};

function el(tag, attrs = {}, parent, text) {
  const svg = ['image', 'g', 'rect', 'polygon', 'text'].includes(tag);
  const node = svg ? document.createElementNS('http://www.w3.org/2000/svg', tag) : document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  if (parent) parent.appendChild(node);
  return node;
}

function summary() {
  const n = (s) => data.objects.filter((o) => o.status === s).length;
  $('count-total').textContent = data.objects.length;
  ['Dangerous', 'Suspicious', 'Safe'].forEach((s) => { $('count-' + s).textContent = n(s); });
  let title = 'Objects detected', text = 'Operator review is required.';
  if (!data.objects.length) {
    title = 'No objects from the supported classes were detected';
    text = 'This does not mean the bag is safe.';
  } else if (n('Dangerous')) {
    title = 'Security Alert Detected';
    $('summary-title').classList.add('text-error');
  }
  $('summary-title').textContent = title;
  $('summary-text').textContent = text;
}

function draw() {
  const viewer = $('viewer');
  viewer.setAttribute('viewBox', `0 0 ${data.width} ${data.height}`);
  el('image', { href: `${api}/image`, width: data.width, height: data.height }, viewer);
  const size = Math.max(12, data.width / 60);
  data.objects.forEach((o) => {
    const [x1, y1, x2, y2] = o.bbox, color = COLORS[o.status];
    const group = el('g', { 'data-id': o.object_id, cursor: 'pointer' }, viewer);
    el('polygon', { class: 'mask', points: o.mask.join(' '), fill: color, 'fill-opacity': 0.25 }, group);
    el('rect', { class: 'box', x: x1, y: y1, width: x2 - x1, height: y2 - y1, fill: 'transparent', stroke: color, 'stroke-width': 1, 'vector-effect': 'non-scaling-stroke' }, group);
    el('text', { class: 'tag', x: x1, y: Math.max(size, y1 - size / 3), fill: color, 'font-size': size, 'font-weight': 600 }, group, `${o.class_name} ${pct(o.confidence)}`);
    group.addEventListener('click', () => select(o.object_id));

    const item = el('button', { type: 'button', 'data-id': o.object_id, class: 'w-full text-left p-3 rounded-lg border border-outline-variant flex justify-between gap-2' }, $('object-list'));
    const left = el('div', {}, item);
    el('div', { class: 'font-headline-sm text-headline-sm' }, left, o.class_name);
    if (o.needs_review) el('div', { class: 'font-label-sm text-label-sm text-secondary' }, left, 'Needs review');
    const right = el('div', { class: 'text-right font-label-md text-label-md' }, item);
    el('div', {}, right, pct(o.confidence));
    el('div', { style: `color:${color}` }, right, o.status);
    item.addEventListener('click', () => select(o.object_id));
  });
}

function select(objectId) {
  current = data.objects.find((o) => o.object_id === objectId);
  $('details').classList.replace('hidden', 'flex');
  $('crop').src = `${api}/crop/${objectId}`;
  $('detail-rows').replaceChildren();
  const [x1, y1, x2, y2] = current.bbox;
  [['Class', current.class_name], ['Confidence', pct(current.confidence)], ['Status', current.status],
   ['Detector label', current.detector_label], ['Detection score', pct(current.detection_score)],
   ['Top 3', (current.top_k || []).map(([name, p]) => `${name} ${pct(p)}`).join(', ')],
   ['Box', `X ${x1}, Y ${y1}, ${x2 - x1} x ${y2 - y1}`]].forEach(([k, v]) => {
    el('dt', { class: 'text-on-surface-variant' }, $('detail-rows'), k);
    el('dd', {}, $('detail-rows'), v);
  });
  const review = reviews[objectId] || {};
  $('action').value = review.action || '';
  $('correct-class').value = review.class_name || current.class_name;
  $('correct-class').classList.toggle('hidden', review.action !== 'correct');
  document.querySelectorAll('#object-list button').forEach((b) => b.classList.toggle('bg-surface-container-high', +b.dataset.id === objectId));
  document.querySelectorAll('#viewer g').forEach((g) => g.querySelector('.box').setAttribute('stroke-width', +g.dataset.id === objectId ? 3 : 1));
}

function saveReview() {
  const action = $('action').value;
  $('correct-class').classList.toggle('hidden', action !== 'correct');
  if (!action) delete reviews[current.object_id];
  else reviews[current.object_id] = action === 'correct' ? { action, class_name: $('correct-class').value } : { action };
}
$('action').addEventListener('change', saveReview);
$('correct-class').addEventListener('change', saveReview);

function setZoom(value) {
  zoom = Math.min(3, Math.max(1, value));
  $('viewer').style.width = $('viewer').style.height = `${zoom * 100}%`;
  $('zoom-readout').textContent = `${Math.round(zoom * 100)}%`;
}
$('zoom-in').addEventListener('click', () => setZoom(zoom + 0.25));
$('zoom-out').addEventListener('click', () => setZoom(zoom - 0.25));
$('zoom-reset').addEventListener('click', () => setZoom(1));
document.querySelectorAll('[data-toggle]').forEach((btn) => btn.addEventListener('click', () => {
  document.querySelectorAll(btn.dataset.toggle).forEach((n) => { n.style.display = n.style.display ? '' : 'none'; });
}));

function showDecision(d) {
  if (d) $('decision-status').textContent = `${LABELS[d.value]} (saved ${d.time.replace('T', ' ')})`;
}
document.querySelectorAll('[data-decision]').forEach((btn) => btn.addEventListener('click', async () => {
  if (!data) return;
  const decision = btn.dataset.decision;
  if (decision === 'safe' && data.objects.some((o) => {
        const r = reviews[o.object_id];
        if (r?.action === 'reject') return false;
        if (r?.action === 'correct') return STATUS[r.class_name] === 'Dangerous';
        return o.status === 'Dangerous' || (o.needs_review && !r);
      })
      && !confirm('Some objects are dangerous or not reviewed yet. Mark this bag as safe anyway?')) return;
  try {
    const res = await fetch(`${api}/decision`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ decision, objects: reviews }) });
    const body = await res.json();
    if (!res.ok) throw new Error(body.error);
    showDecision(body);
  } catch (err) {
    $('decision-status').textContent = `Not saved: ${err.message}. Please retry.`;
  }
}));

(async () => {
  try {
    const res = await fetch(api);
    if (!res.ok) throw new Error();
    data = await res.json();
  } catch {
    $('summary-title').textContent = 'Could not load the inspection. Reload the page to retry.';
    return;
  }
  reviews = data.decision?.objects || {};
  $('created').textContent = data.created_at;
  summary();
  draw();
  showDecision(data.decision);
  if (data.objects.length) select(data.objects[0].object_id);
})();
