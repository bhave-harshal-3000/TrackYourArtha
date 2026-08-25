// ═══════════════════════════════════════════════════
// TrackYourArtha — Frontend Application
// Connects directly to FastAPI backend at localhost:8000
// ═══════════════════════════════════════════════════

const API = 'http://localhost:8000/api';

// ─── DOM helpers ───
const $ = (s) => document.querySelector(s);
const $$ = (s) => document.querySelectorAll(s);

// ─── State ───
let subscriptions = [];
let deletingId = null;

// ═══════════════════════════════════════════════════
// Utilities
// ═══════════════════════════════════════════════════

function formatCurrency(n) {
  return '₹' + Number(n).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function formatDate(dateStr) {
  if (!dateStr) return '—';
  const d = new Date(dateStr + 'T00:00:00');
  return d.toLocaleDateString('en-IN', { month: 'short', day: 'numeric' });
}

function todayStr() {
  return new Date().toISOString().split('T')[0];
}

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

function setStatus(msg) {
  $('#status-bar').textContent = msg;
}

// ═══════════════════════════════════════════════════
// API Calls
// ═══════════════════════════════════════════════════

async function apiGet(path) {
  const res = await fetch(API + path);
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Request failed (' + res.status + ')');
  }
  return res.json();
}

async function apiPost(path, data) {
  const res = await fetch(API + path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Request failed (' + res.status + ')');
  }
  return res.json();
}

async function apiPut(path, data) {
  const res = await fetch(API + path, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Request failed (' + res.status + ')');
  }
  return res.json();
}

async function apiPatch(path, data) {
  const res = await fetch(API + path, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Request failed (' + res.status + ')');
  }
  return res.json();
}

async function apiDelete(path) {
  const res = await fetch(API + path, { method: 'DELETE' });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Request failed (' + res.status + ')');
  }
}

// ═══════════════════════════════════════════════════
// Data Loading
// ═══════════════════════════════════════════════════

async function loadAll() {
  try {
    setStatus('Loading...');
    const [subs, metrics] = await Promise.all([
      apiGet('/subscriptions'),
      apiGet('/dashboard/metrics'),
    ]);
    subscriptions = subs;
    renderDashboard(metrics);
    renderTimeline(subs);
    renderTable(subs);
    setStatus('Loaded ' + subs.length + ' subscription(s)');
  } catch (err) {
    console.error('Load error:', err);
    setStatus('Error: ' + err.message);
    $('#sub-tbody').innerHTML = '<tr><td colspan="7" class="table-empty">⚠ Could not connect to server.<br>Make sure backend is running at ' + API + '</td></tr>';
    $('#timeline-track').innerHTML = '<div class="timeline-empty">⚠ Could not load timeline</div>';
  }
}

// ═══════════════════════════════════════════════════
// Render: Dashboard Metrics
// ═══════════════════════════════════════════════════

function renderDashboard(m) {
  $('#val-burn').textContent = formatCurrency(m.monthly_burn_rate);
  $('#val-renewals').textContent = m.upcoming_renewals_count;
  $('#val-active').textContent = m.total_active;
  $('#val-paused').textContent = m.total_paused;

  const alertCard = $('#card-alert');
  if (m.upcoming_renewals_count > 0) {
    alertCard.classList.add('has-alerts');
  } else {
    alertCard.classList.remove('has-alerts');
  }
}

// ═══════════════════════════════════════════════════
// Render: Renewal Timeline
// ═══════════════════════════════════════════════════

function renderTimeline(subs) {
  const track = $('#timeline-track');
  const active = subs
    .filter(s => s.status === 'ACTIVE')
    .sort((a, b) => a.next_renewal_date.localeCompare(b.next_renewal_date));

  if (active.length === 0) {
    track.innerHTML = '<div class="timeline-empty">No active subscriptions yet.</div>';
    return;
  }

  let html = '';
  active.forEach((sub, i) => {
    const soonClass = sub.is_renewing_soon ? 'timeline-node--soon' : '';
    html += '<div class="timeline-node ' + soonClass + '">';
    html += '  <div class="timeline-node__name">' + escapeHtml(sub.service_name) + '</div>';
    html += '  <div class="timeline-node__dot"></div>';
    html += '  <div class="timeline-node__date">' + formatDate(sub.next_renewal_date) + '</div>';
    html += '</div>';
    if (i < active.length - 1) {
      html += '<div class="timeline-connector"></div>';
    }
  });
  track.innerHTML = html;
}

// ═══════════════════════════════════════════════════
// Render: Subscription Table
// ═══════════════════════════════════════════════════

function renderTable(subs) {
  const tbody = $('#sub-tbody');
  const countEl = $('#sub-count');
  countEl.textContent = subs.length + ' subscription(s)';

  if (subs.length === 0) {
    tbody.innerHTML = '<tr><td colspan="7" class="table-empty">No subscriptions yet. Click "New Subscription" to add one!</td></tr>';
    return;
  }

  let html = '';
  subs.forEach(sub => {
    const isPaused = sub.status === 'PAUSED';
    const rowClass = isPaused ? 'row-paused' : '';
    const toggleActive = isPaused ? '' : 'active';
    const toggleLabel = isPaused ? 'PAUSED' : 'ACTIVE';
    const newStatus = isPaused ? 'ACTIVE' : 'PAUSED';

    // Renewing soon badge
    let badge = '';
    if (sub.is_renewing_soon && !isPaused) {
      badge = ' <span class="badge badge-renewing">⚠ RENEWING SOON</span>';
    }

    // Days left display
    let daysText = sub.days_until_renewal + 'd';
    if (sub.days_until_renewal < 0) {
      daysText = 'Overdue';
    } else if (sub.days_until_renewal === 0) {
      daysText = 'Today!';
    }

    html += '<tr class="' + rowClass + '">';
    html += '  <td><span class="service-name">' + escapeHtml(sub.service_name) + '</span>' + badge + '</td>';
    html += '  <td>' + formatCurrency(sub.cost) + '</td>';
    html += '  <td>' + sub.billing_cycle + '</td>';
    html += '  <td>' + formatDate(sub.next_renewal_date) + '</td>';
    html += '  <td>' + daysText + '</td>';
    html += '  <td>';
    html += '    <div class="retro-toggle" onclick="handleToggle(' + sub.id + ', \'' + newStatus + '\')">';
    html += '      <div class="toggle-track ' + toggleActive + '"><div class="toggle-thumb"></div></div>';
    html += '      <span class="toggle-label">' + toggleLabel + '</span>';
    html += '    </div>';
    html += '  </td>';
    html += '  <td>';
    html += '    <div class="row-actions">';
    html += '      <button class="retro-btn btn-small" onclick="openEditModal(' + sub.id + ')">✏️</button>';
    html += '      <button class="retro-btn btn-small btn-danger" onclick="openDeleteDialog(' + sub.id + ', \'' + escapeHtml(sub.service_name).replace(/'/g, "\\'") + '\')">🗑️</button>';
    html += '    </div>';
    html += '  </td>';
    html += '</tr>';
  });
  tbody.innerHTML = html;
}

// ═══════════════════════════════════════════════════
// Modal: Add / Edit
// ═══════════════════════════════════════════════════

function openAddModal() {
  $('#modal-title').textContent = '📝 new_subscription.exe';
  $('#f-id').value = '';
  $('#f-name').value = '';
  $('#f-cost').value = '';
  $('#f-cycle').value = 'MONTHLY';
  $('#f-date').value = '';
  $('#f-date').min = todayStr();
  $('#form-error').textContent = '';
  $('#modal-overlay').style.display = 'flex';
  $('#f-name').focus();
}

function openEditModal(id) {
  const sub = subscriptions.find(s => s.id === id);
  if (!sub) return;

  $('#modal-title').textContent = '✏️ edit_subscription.exe';
  $('#f-id').value = sub.id;
  $('#f-name').value = sub.service_name;
  $('#f-cost').value = sub.cost;
  $('#f-cycle').value = sub.billing_cycle;
  $('#f-date').value = sub.next_renewal_date;
  $('#f-date').min = todayStr();
  $('#form-error').textContent = '';
  $('#modal-overlay').style.display = 'flex';
  $('#f-name').focus();
}

function closeModal() {
  $('#modal-overlay').style.display = 'none';
}

// ═══════════════════════════════════════════════════
// Modal: Delete Confirm
// ═══════════════════════════════════════════════════

function openDeleteDialog(id, name) {
  deletingId = id;
  $('#del-message').textContent = 'Are you sure you want to delete "' + name + '"?';
  $('#delete-overlay').style.display = 'flex';
}

function closeDeleteDialog() {
  deletingId = null;
  $('#delete-overlay').style.display = 'none';
}

// ═══════════════════════════════════════════════════
// Handlers
// ═══════════════════════════════════════════════════

async function handleFormSubmit(e) {
  e.preventDefault();
  const errorEl = $('#form-error');
  errorEl.textContent = '';

  const name = $('#f-name').value.trim();
  const cost = parseFloat($('#f-cost').value);
  const cycle = $('#f-cycle').value;
  const date = $('#f-date').value;

  // Validate
  if (!name) { errorEl.textContent = 'Service name is required.'; return; }
  if (!cost || cost <= 0) { errorEl.textContent = 'Cost must be greater than 0.'; return; }
  if (!date) { errorEl.textContent = 'Renewal date is required.'; return; }
  if (date < todayStr()) { errorEl.textContent = 'Renewal date cannot be in the past.'; return; }

  const payload = {
    service_name: name,
    cost: cost,
    billing_cycle: cycle,
    next_renewal_date: date,
  };

  const editId = $('#f-id').value;

  try {
    setStatus(editId ? 'Updating...' : 'Creating...');
    if (editId) {
      await apiPut('/subscriptions/' + editId, payload);
    } else {
      await apiPost('/subscriptions', payload);
    }
    closeModal();
    await loadAll();
  } catch (err) {
    errorEl.textContent = err.message;
    setStatus('Error: ' + err.message);
  }
}

async function handleToggle(id, newStatus) {
  try {
    setStatus('Toggling status...');
    await apiPatch('/subscriptions/' + id + '/status', { status: newStatus });
    await loadAll();
  } catch (err) {
    setStatus('Error: ' + err.message);
  }
}

async function handleDelete() {
  if (!deletingId) return;
  try {
    setStatus('Deleting...');
    await apiDelete('/subscriptions/' + deletingId);
    closeDeleteDialog();
    await loadAll();
  } catch (err) {
    setStatus('Error: ' + err.message);
  }
}

// ═══════════════════════════════════════════════════
// Clock
// ═══════════════════════════════════════════════════

function updateClock() {
  const now = new Date();
  const h = now.getHours();
  const m = String(now.getMinutes()).padStart(2, '0');
  const ampm = h >= 12 ? 'PM' : 'AM';
  const h12 = h % 12 || 12;
  $('#clock').textContent = h12 + ':' + m + ' ' + ampm;
}

// ═══════════════════════════════════════════════════
// Init
// ═══════════════════════════════════════════════════

function init() {
  // Event listeners
  $('#btn-add').addEventListener('click', openAddModal);
  $('#sub-form').addEventListener('submit', handleFormSubmit);
  $('#btn-cancel').addEventListener('click', closeModal);
  $('#modal-close-btn').addEventListener('click', closeModal);
  $('#btn-del-yes').addEventListener('click', handleDelete);
  $('#btn-del-no').addEventListener('click', closeDeleteDialog);
  $('#del-close-btn').addEventListener('click', closeDeleteDialog);

  // Close modals on overlay click
  $('#modal-overlay').addEventListener('click', function(e) {
    if (e.target === this) closeModal();
  });
  $('#delete-overlay').addEventListener('click', function(e) {
    if (e.target === this) closeDeleteDialog();
  });

  // Clock
  updateClock();
  setInterval(updateClock, 30000);

  // Load data
  loadAll();
}

document.addEventListener('DOMContentLoaded', init);
