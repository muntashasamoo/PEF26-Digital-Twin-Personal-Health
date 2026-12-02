// Digital Twin for Personal Health - Frontend Application Controller
// Software Engineering Course Project PEF26 - Muntasha Samoo & 

let currentAuthMode = 'login'; // 'login' or 'register'
let currentUser = null;
let currentTrendPeriod = 7;

document.addEventListener('DOMContentLoaded', () => {
  checkSession();
});

// Helper for authorized API calls
async function apiCall(endpoint, options = {}) {
  const token = localStorage.getItem('token');
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const response = await fetch(`/api${endpoint}`, { ...options, headers });
  if (response.status === 401) {
    // Unauthenticated (US-01: Given I am logged out, open dashboard -> sent to login page)
    handleLogout();
    throw new Error('Unauthorized');
  }

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || 'An error occurred');
  }
  return data;
}

// ----------------- Authentication ----------------- //

function checkSession() {
  const token = localStorage.getItem('token');
  const userJson = localStorage.getItem('user');

  if (token && userJson) {
    currentUser = JSON.parse(userJson);
    showAuthenticatedUI();
  } else {
    showLoggedOutUI();
    showAuthModal('login');
  }
}

function showAuthenticatedUI() {
  document.getElementById('authModal').classList.add('hidden');
  document.getElementById('loggedOutButtons').classList.add('hidden');
  document.getElementById('loggedInProfile').classList.remove('hidden');
  document.getElementById('navTabsBar').classList.remove('hidden');

  document.getElementById('userNameDisplay').textContent = currentUser.name || currentUser.email;
  const roleBadge = document.getElementById('userRoleBadge');
  roleBadge.textContent = currentUser.role.toUpperCase();

  // Show/Hide Role-Specific Tabs so User, Doctor, and Admin each have distinct views
  const patientOnlyTabs = ['dashboard', 'trends', 'forecast', 'wearables', 'alerts'];
  patientOnlyTabs.forEach(t => {
    const btn = document.getElementById(`tabBtn-${t}`);
    if (!btn) return;
    if (currentUser.role === 'user') btn.classList.remove('hidden');
    else btn.classList.add('hidden');
  });

  const doctorTab = document.getElementById('tabBtn-doctor');
  if (doctorTab) {
    if (currentUser.role === 'admin') doctorTab.classList.add('hidden');
    else doctorTab.classList.remove('hidden');
  }

  const adminTab = document.getElementById('tabBtn-admin');
  if (currentUser.role === 'admin') {
    adminTab.classList.remove('hidden');
  } else {
    adminTab.classList.add('hidden');
  }

  const docSection = document.getElementById('doctorReviewSection');
  const patSection = document.getElementById('patientShareSection');
  if (currentUser.role === 'doctor') {
    docSection.classList.remove('hidden');
    patSection.classList.add('hidden');
  } else {
    docSection.classList.add('hidden');
    patSection.classList.remove('hidden');
  }

  // Land on the role-appropriate screen
  if (currentUser.role === 'admin') {
    switchTab('admin');
  } else if (currentUser.role === 'doctor') {
    switchTab('doctor');
  } else {
    switchTab('dashboard');
    loadUnreadAlertsCount();
  }
}

function showLoggedOutUI() {
  document.getElementById('authModal').classList.remove('hidden');
  document.getElementById('loggedOutButtons').classList.remove('hidden');
  document.getElementById('loggedInProfile').classList.add('hidden');
  const revealBtn = document.getElementById('dockRevealBtn');
  if (revealBtn) revealBtn.classList.add('hidden');
  document.getElementById('navTabsBar').classList.add('hidden');
}

function showAuthModal(mode = 'login') {
  currentAuthMode = mode;
  const modal = document.getElementById('authModal');
  const title = document.getElementById('authModalTitle');
  const submitBtn = document.getElementById('authSubmitBtn');
  const toggleBtn = document.getElementById('toggleAuthModeBtn');
  const nameGroup = document.getElementById('nameFieldGroup');
  const roleGroup = document.getElementById('roleFieldGroup');
  const errDiv = document.getElementById('authErrorMsg');

  errDiv.classList.add('hidden');

  const segLogin = document.getElementById('segLoginBtn');
  const segReg = document.getElementById('segRegisterBtn');

  if (mode === 'register') {
    title.textContent = 'Create Account';
    submitBtn.textContent = 'Create Account';
    toggleBtn.textContent = 'Already have an account? Sign in';
    nameGroup.classList.remove('hidden');
    roleGroup.classList.remove('hidden');
    if (segLogin && segReg) {
      segReg.className = 'py-2 rounded-xl text-xs font-semibold bg-[#21242B] text-[#F3F4F6] transition';
      segLogin.className = 'py-2 rounded-xl text-xs font-medium text-[#9CA3AF] hover:text-white transition';
    }
  } else {
    title.textContent = 'Welcome Back';
    submitBtn.textContent = 'Sign In';
    toggleBtn.textContent = 'Need an account? Register here';
    nameGroup.classList.add('hidden');
    roleGroup.classList.add('hidden');
    if (segLogin && segReg) {
      segLogin.className = 'py-2 rounded-xl text-xs font-semibold bg-[#21242B] text-[#F3F4F6] transition';
      segReg.className = 'py-2 rounded-xl text-xs font-medium text-[#9CA3AF] hover:text-white transition';
    }
  }
  modal.classList.remove('hidden');
}

function togglePasswordVisibility() {
  const input = document.getElementById('authPasswordInput');
  const icon = document.getElementById('pwdEyeIcon');
  if (!input || !icon) return;
  if (input.type === 'password') {
    input.type = 'text';
    icon.className = 'fa-regular fa-eye-slash text-xs';
  } else {
    input.type = 'password';
    icon.className = 'fa-regular fa-eye text-xs';
  }
}

function toggleAuthMode() {
  showAuthModal(currentAuthMode === 'login' ? 'register' : 'login');
}

function fillDemo(email, pwd) {
  document.getElementById('authEmailInput').value = email;
  document.getElementById('authPasswordInput').value = pwd;
}

async function handleAuthSubmit(e) {
  e.preventDefault();
  const errDiv = document.getElementById('authErrorMsg');
  errDiv.classList.add('hidden');

  const email = document.getElementById('authEmailInput').value;
  const password = document.getElementById('authPasswordInput').value;

  try {
    let res;
    if (currentAuthMode === 'register') {
      const name = document.getElementById('authNameInput').value;
      const role = document.getElementById('authRoleSelect').value;
      res = await fetch('/api/auth/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, email, password, role })
      });
    } else {
      res = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
      });
    }

    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || 'Authentication failed');
    }

    localStorage.setItem('token', data.access_token);
    localStorage.setItem('user', JSON.stringify(data.user));
    currentUser = data.user;
    showAuthenticatedUI();
  } catch (err) {
    errDiv.textContent = err.message;
    errDiv.classList.remove('hidden');
  }
}

function handleLogout() {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
  currentUser = null;
  showLoggedOutUI();
  showAuthModal('login');
}

// ----------------- Tab Navigation ----------------- //

// Theme Manager (Light / Dark Mode)
function applyTheme(mode) {
  const icon = document.getElementById('themeIcon');
  if (mode === 'light') {
    document.body.classList.remove('apple-dark');
    document.body.classList.add('apple-light');
    if (icon) icon.className = 'fa-solid fa-moon text-sm';
  } else {
    document.body.classList.remove('apple-light');
    document.body.classList.add('apple-dark');
    if (icon) icon.className = 'fa-solid fa-sun text-sm';
  }
}

function toggleTheme() {
  const next = document.body.classList.contains('apple-light') ? 'dark' : 'light';
  localStorage.setItem('theme', next);
  applyTheme(next);
  if (currentUser && currentUser.role === 'user') {
    loadDashboard();
  }
}

applyTheme(localStorage.getItem('theme') || 'dark');

// Smart Auto-Hiding Bottom Dock Controller
let _lastScrollY = window.scrollY;
let _dockIdleTimer = null;

function hideDock() {
  const dock = document.getElementById('navTabsBar');
  const revealBtn = document.getElementById('dockRevealBtn');
  if (!dock || dock.classList.contains('hidden')) return;
  dock.classList.add('dock-hidden');
  if (revealBtn) revealBtn.classList.remove('hidden');
}

function revealDock() {
  const dock = document.getElementById('navTabsBar');
  const revealBtn = document.getElementById('dockRevealBtn');
  if (!dock || dock.classList.contains('hidden')) return;
  dock.classList.remove('dock-hidden');
  if (revealBtn) revealBtn.classList.add('hidden');
  clearTimeout(_dockIdleTimer);
  _dockIdleTimer = setTimeout(() => {
    if (window.scrollY > 40) hideDock();
  }, 4500);
}

window.addEventListener('scroll', () => {
  const y = window.scrollY;
  if (y > _lastScrollY + 12 && y > 40) {
    hideDock();
  } else if (y < _lastScrollY - 8 || y <= 20) {
    revealDock();
  }
  _lastScrollY = y;
}, { passive: true });

function switchTab(tabId) {
  const tabs = ['dashboard', 'trends', 'forecast', 'wearables', 'alerts', 'doctor', 'admin', 'info', 'settings', 'diagrams'];
  tabs.forEach(t => {
    const view = document.getElementById(`view-${t}`);
    const btn = document.getElementById(`tabBtn-${t}`);
    if (view) {
      view.classList.add('hidden');
      view.classList.remove('view-animate');
    }
    if (btn) {
      btn.classList.remove('active-tab', 'active-admin', 'font-semibold');
      btn.classList.add('font-medium');
    }
  });

  const activeView = document.getElementById(`view-${tabId}`);
  const activeBtn = document.getElementById(`tabBtn-${tabId}`);
  if (activeView) {
    activeView.classList.remove('hidden');
    void activeView.offsetWidth; // trigger smooth CSS reflow
    activeView.classList.add('view-animate');
  }
  if (activeBtn) {
    activeBtn.classList.remove('font-medium');
    activeBtn.classList.add('font-semibold');
    if (tabId === 'admin') {
      activeBtn.classList.add('active-admin');
    } else {
      activeBtn.classList.add('active-tab');
    }
  }

  // Load relevant tab data
  if (tabId === 'dashboard') loadDashboard();
  else if (tabId === 'trends') loadTrends(currentTrendPeriod);
  else if (tabId === 'forecast') loadForecast();
  else if (tabId === 'wearables') loadWearables();
  else if (tabId === 'alerts') loadAlerts();
  else if (tabId === 'doctor') loadDoctorPortal();
  else if (tabId === 'admin') loadAdminUsers();
  else if (tabId === 'settings') loadSettings();
}

// ----------------- Tab 1: Dashboard ----------------- //

async function loadDashboard() {
  try {
    const data = await apiCall('/twin/dashboard');
    const basePill = document.getElementById('baselineStatePill');
    const baseTitle = document.getElementById('baselineHeaderTitle');
    const baseSub = document.getElementById('baselineHeaderSubtitle');
    const progText = document.getElementById('baselineProgressText');
    const progPct = document.getElementById('baselinePercentText');
    const progBar = document.getElementById('baselineProgressBar');

    const bStatus = data.baseline_status;
    progText.textContent = `Accumulated: ${bStatus.days_accumulated} / 14 Days`;
    progPct.textContent = `${bStatus.progress_percentage}%`;
    progBar.style.width = `${bStatus.progress_percentage}%`;

    if (bStatus.is_established) {
      basePill.textContent = 'ESTABLISHED (READY)';
      basePill.className = 'text-xs font-bold bg-emerald-400 text-slate-900 px-2.5 py-0.5 rounded-full';
      baseTitle.textContent = 'Personal Health Twin Active';
      baseSub.textContent = 'Your baseline is fully calibrated. Deviation detection and 7-day predictive forecasting are operational.';
    } else {
      basePill.textContent = 'CALIBRATING';
      basePill.className = 'text-xs font-bold bg-amber-400 text-slate-900 px-2.5 py-0.5 rounded-full';
      baseTitle.textContent = `Calibrating Baseline (${bStatus.days_remaining} Days Remaining)`;
      baseSub.textContent = `The digital twin requires 14 days of valid wearable data. ${bStatus.days_remaining} more days needed to activate predictions.`;
    }

    if (data.has_data) {
      const obs = data.latest_observation;
      const r = bStatus.ranges;

      // Heart Rate
      document.getElementById('card-hr-val').textContent = obs.heart_rate.value ?? '--';
      document.getElementById('card-hr-base').textContent = r && r.heart_rate ? `${r.heart_rate.min} - ${r.heart_rate.max} bpm` : 'Calibrating';
      document.getElementById('card-hr-mean').textContent = r && r.heart_rate ? `Mean: ${r.heart_rate.mean} bpm` : '';
      updateBadge('badge-hr-status', obs.heart_rate.is_highlighted);

      // Resting Heart Rate
      document.getElementById('card-rhr-val').textContent = obs.resting_heart_rate.value ?? '--';
      document.getElementById('card-rhr-base').textContent = r && r.resting_heart_rate ? `${r.resting_heart_rate.min} - ${r.resting_heart_rate.max} bpm` : 'Calibrating';
      document.getElementById('card-rhr-mean').textContent = r && r.resting_heart_rate ? `Mean: ${r.resting_heart_rate.mean} bpm` : '';
      updateBadge('badge-rhr-status', obs.resting_heart_rate.is_highlighted);

      // Sleep Duration
      document.getElementById('card-sleep-val').textContent = obs.sleep_duration.value ?? '--';
      document.getElementById('card-sleep-base').textContent = r && r.sleep_duration ? `${r.sleep_duration.min} - ${r.sleep_duration.max} hrs` : 'Calibrating';
      document.getElementById('card-sleep-mean').textContent = r && r.sleep_duration ? `Mean: ${r.sleep_duration.mean} hrs` : '';
      updateBadge('badge-sleep-status', obs.sleep_duration.is_highlighted);

      // Steps
      document.getElementById('card-steps-val').textContent = obs.steps.value ?? '--';
      document.getElementById('card-steps-base').textContent = r && r.steps ? `${r.steps.min} - ${r.steps.max}` : 'Calibrating';
      document.getElementById('card-steps-mean').textContent = r && r.steps ? `Mean: ${r.steps.mean}` : '';
      updateBadge('badge-steps-status', obs.steps.is_highlighted);
    }

    // Mini charts for dashboard
    const trendData = await apiCall('/twin/trends?period=7');
    const bands = trendData.baseline_bands;
    renderSingleLineChart('chart-dash-rhr', 'Resting HR', trendData.labels, trendData.metrics.resting_heart_rate.values, 'bpm', '#f43f5e', bands.resting_heart_rate?.min, bands.resting_heart_rate?.max);
    renderSingleLineChart('chart-dash-sleep', 'Sleep', trendData.labels, trendData.metrics.sleep_duration.values, 'hrs', '#6366f1', bands.sleep_duration?.min, bands.sleep_duration?.max);

    await loadDashLiveDatabase();
  } catch (err) {
    console.error(err);
  }
}

async function loadDashLiveDatabase() {
  try {
    const data = await apiCall('/wearables/entries');
    const entries = data.entries || [];
    const countEl = document.getElementById('dashLiveDbCount');
    const tbody = document.getElementById('dashLiveDbTableBody');
    if (countEl) countEl.textContent = `${entries.length} rows`;
    if (!tbody) return;
    if (entries.length === 0) {
      tbody.innerHTML = '<tr><td colspan="5" class="py-4 text-center text-[#6B7280]">No database records yet. Click "+ Add Entry" to log today\'s vitals.</td></tr>';
      return;
    }
    tbody.innerHTML = entries.slice(0, 7).map(row => `
      <tr>
        <td class="py-2 px-2 font-medium">${row.date_str}</td>
        <td class="py-2 px-2">${row.steps !== null ? row.steps.toLocaleString() : '--'}</td>
        <td class="py-2 px-2">${row.heart_rate !== null ? row.heart_rate + ' bpm' : '--'}</td>
        <td class="py-2 px-2">${row.resting_heart_rate !== null ? row.resting_heart_rate + ' bpm' : '--'}</td>
        <td class="py-2 px-2">${row.sleep_duration !== null ? row.sleep_duration + ' hrs' : '--'}</td>
      </tr>
    `).join('');
  } catch (err) {
    console.error(err);
  }
}

function updateBadge(badgeId, isDeviated) {
  const el = document.getElementById(badgeId);
  if (!el) return;
  if (isDeviated) {
    el.textContent = 'DEVIATED (ANOMALY)';
    el.className = 'badge-anomaly';
  } else {
    el.textContent = 'NORMAL';
    el.className = 'badge-normal';
  }
}

// ----------------- Tab 2: Trends ----------------- //

function setTrendPeriod(days) {
  currentTrendPeriod = days;
  document.getElementById('periodBtn-7').className = days === 7 ? 'px-3.5 py-1.5 text-xs font-semibold rounded-md bg-blue-600 text-white transition' : 'px-3.5 py-1.5 text-xs font-medium rounded-md text-slate-600 hover:text-slate-900 transition';
  document.getElementById('periodBtn-30').className = days === 30 ? 'px-3.5 py-1.5 text-xs font-semibold rounded-md bg-blue-600 text-white transition' : 'px-3.5 py-1.5 text-xs font-medium rounded-md text-slate-600 hover:text-slate-900 transition';
  loadTrends(days);
}

async function loadTrends(period) {
  try {
    const data = await apiCall(`/twin/trends?period=${period}`);
    const b = data.baseline_bands;

    renderSingleLineChart('chart-trend-hr', 'Heart Rate', data.labels, data.metrics.heart_rate.values, 'bpm', '#ef4444', b.heart_rate?.min, b.heart_rate?.max);
    renderSingleLineChart('chart-trend-rhr', 'Resting HR', data.labels, data.metrics.resting_heart_rate.values, 'bpm', '#f43f5e', b.resting_heart_rate?.min, b.resting_heart_rate?.max);
    renderSingleLineChart('chart-trend-sleep', 'Sleep Duration', data.labels, data.metrics.sleep_duration.values, 'hrs', '#6366f1', b.sleep_duration?.min, b.sleep_duration?.max);
    renderSingleLineChart('chart-trend-steps', 'Daily Steps', data.labels, data.metrics.steps.values, 'steps', '#10b981', b.steps?.min, b.steps?.max);
  } catch (err) {
    console.error(err);
  }
}

// ----------------- Tab 3: Forecast & Risk ----------------- //

async function loadForecast() {
  try {
    const raw = await apiCall('/twin/forecast');
    const data = raw.is_ready ? raw : raw.preliminary_analysis;
    if (!data) {
      document.getElementById('forecastConfidenceBadge').textContent = '0/14 Days';
      document.getElementById('forecastRiskText').textContent = 'NO DATA YET';
      document.getElementById('forecastScorePill').textContent = 'Log at least 1 entry';
      document.getElementById('forecastAdviceText').textContent = 'Go to Wearables & Sync → Manual Daily Health Entry to enter your readings and see instant predictive analysis.';
      document.getElementById('contributingFactorsList').innerHTML = '<li>No readings logged for this account yet.</li>';
      document.getElementById('forecastTableBody').innerHTML = '<tr><td colspan="4" class="py-4 text-center text-slate-400">Enter your first daily reading to generate your personal prediction.</td></tr>';
      return;
    }

    document.getElementById('forecastConfidenceBadge').textContent = data.is_preliminary
      ? `Preliminary: ${data.confidence_score}`
      : `Confidence: ${data.confidence_score}`;
    const riskText = document.getElementById('forecastRiskText');
    const riskCard = document.getElementById('riskLevelCard');
    const scorePill = document.getElementById('forecastScorePill');
    const adviceText = document.getElementById('forecastAdviceText');

    riskText.textContent = `${data.risk_level.toUpperCase()} RISK`;
    scorePill.textContent = `Risk Score: ${data.risk_score}/10`;
    adviceText.textContent = data.clinical_advice;

    if (data.risk_level === 'High') {
      riskText.className = 'text-2xl font-black text-red-600';
      riskCard.className = 'card p-6 border-l-4 border-l-red-500 bg-red-50/20 shadow-md';
    } else if (data.risk_level === 'Medium') {
      riskText.className = 'text-2xl font-black text-amber-600';
      riskCard.className = 'card p-6 border-l-4 border-l-amber-500 bg-amber-50/20 shadow-md';
    } else {
      riskText.className = 'text-2xl font-black text-emerald-600';
      riskCard.className = 'card p-6 border-l-4 border-l-emerald-500 bg-white shadow-md';
    }

    // NFR-10 Metrics
    const m = data.model_metrics;
    document.getElementById('rhrMaeVal').textContent = `${m.resting_hr_model_mae} bpm`;
    document.getElementById('rhrNaiveVal').textContent = `${m.resting_hr_naive_mae} bpm`;
    document.getElementById('sleepMaeVal').textContent = `${m.sleep_model_mae}h`;
    document.getElementById('sleepNaiveVal').textContent = `${m.sleep_naive_mae}h`;

    // Contributing Factors
    const fList = document.getElementById('contributingFactorsList');
    fList.innerHTML = data.contributing_factors.map(f => `<li>${f}</li>`).join('');

    // Table Schedule
    const tbody = document.getElementById('forecastTableBody');
    tbody.innerHTML = data.forecast_days.map(d => `
      <tr class="hover:bg-slate-50">
        <td class="py-2.5 px-3 font-semibold text-slate-800">Day +${d.day_number}</td>
        <td class="py-2.5 px-3">${d.date}</td>
        <td class="py-2.5 px-3 font-mono font-bold">${d.resting_heart_rate} bpm</td>
        <td class="py-2.5 px-3 font-mono font-bold">${d.sleep_duration} hrs</td>
        <td class="py-2.5 px-3"><span class="badge-normal text-[10px]">Projected</span></td>
      </tr>
    `).join('');
  } catch (err) {
    console.error(err);
  }
}

// ----------------- Tab 4: Wearables ----------------- //

async function loadWearables() {
  try {
    const data = await apiCall('/wearables/status');
    const badge = document.getElementById('wearableConnectionBadge');
    const provider = document.getElementById('wearableProviderName');
    const device = document.getElementById('wearableDeviceName');
    const lastSync = document.getElementById('wearableLastSync');
    const icon = document.getElementById('wearableStatusIcon');
    const btnDisc = document.getElementById('btnDisconnectWearable');

    if (data.is_connected) {
      badge.textContent = 'CONNECTED';
      badge.className = 'text-xs font-bold px-2.5 py-0.5 rounded-full bg-emerald-100 text-emerald-700';
      provider.textContent = data.supported_providers[data.provider] || data.provider;
      device.textContent = data.device_name || 'Wearable Biosensor';
      lastSync.textContent = data.last_sync_time ? data.last_sync_time.replace('T', ' ').slice(0, 19) : 'Just now';
      icon.innerHTML = '<i class="fa-solid fa-check text-emerald-600"></i>';
      btnDisc.classList.remove('hidden');
    } else {
      badge.textContent = 'NOT CONNECTED';
      badge.className = 'text-xs font-bold px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-600';
      provider.textContent = 'None';
      device.textContent = 'No Wearable Connected';
      lastSync.textContent = 'Never';
      icon.innerHTML = '<i class="fa-solid fa-link-slash text-slate-400"></i>';
      btnDisc.classList.add('hidden');
    }

    const dateInput = document.getElementById('manualDate');
    if (dateInput && !dateInput.value) {
      dateInput.value = new Date().toISOString().slice(0, 10);
    }
    await loadManualEntries();
  } catch (err) {
    console.error(err);
  }
}

async function loadManualEntries() {
  try {
    const data = await apiCall('/wearables/entries');
    const tbody = document.getElementById('manualEntriesTableBody');
    if (!tbody) return;
    const entries = data.entries || [];
    if (entries.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" class="py-3 text-center text-slate-400">No entries logged yet. Enter your daily metrics above!</td></tr>';
      return;
    }
    tbody.innerHTML = entries.map(row => `
      <tr class="hover:bg-slate-50">
        <td class="py-2 px-2 font-semibold text-slate-800">${row.date_str}</td>
        <td class="py-2 px-2">${row.steps !== null ? row.steps.toLocaleString() : '--'}</td>
        <td class="py-2 px-2">${row.heart_rate !== null ? row.heart_rate + ' bpm' : '--'}</td>
        <td class="py-2 px-2">${row.resting_heart_rate !== null ? row.resting_heart_rate + ' bpm' : '--'}</td>
        <td class="py-2 px-2">${row.sleep_duration !== null ? row.sleep_duration + ' hrs' : '--'}</td>
        <td class="py-2 px-2"><span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-700">Saved & Encrypted</span></td>
      </tr>
    `).join('');
  } catch (err) {
    console.error(err);
  }
}

async function connectWearable(provider, devName) {
  try {
    const res = await apiCall('/wearables/connect', {
      method: 'POST',
      body: JSON.stringify({ provider, device_name: devName })
    });
    alert(res.message);
    loadWearables();
    loadDashboard();
  } catch (err) {
    alert(err.message);
  }
}

async function disconnectWearable() {
  if (!confirm('Are you sure you want to disconnect this wearable?')) return;
  try {
    const res = await apiCall('/wearables/disconnect', { method: 'POST' });
    alert(res.message);
    loadWearables();
    loadDashboard();
  } catch (err) {
    alert(err.message);
  }
}

async function triggerSyncNow() {
  try {
    const res = await apiCall('/wearables/sync', {
      method: 'POST',
      body: JSON.stringify({ days_to_sync: 1 })
    });
    alert(`${res.message} (Anomalies flagged: ${res.anomalies_flagged})`);
    loadDashboard();
    loadUnreadAlertsCount();
  } catch (err) {
    alert(err.message);
  }
}

async function submitManualHealthEntry(e) {
  e.preventDefault();
  const msgEl = document.getElementById('manualEntryMsg');
  msgEl.classList.add('hidden');

  const dateVal = document.getElementById('manualDate').value || null;
  const stepsVal = document.getElementById('manualSteps').value;
  const hrVal = document.getElementById('manualHR').value;
  const rhrVal = document.getElementById('manualRHR').value;
  const sleepVal = document.getElementById('manualSleep').value;

  const payload = {
    date_str: dateVal,
    steps: stepsVal !== '' ? parseInt(stepsVal, 10) : null,
    heart_rate: hrVal !== '' ? parseFloat(hrVal) : null,
    resting_heart_rate: rhrVal !== '' ? parseFloat(rhrVal) : null,
    sleep_duration: sleepVal !== '' ? parseFloat(sleepVal) : null,
  };

  try {
    const res = await apiCall('/wearables/manual-entry', {
      method: 'POST',
      body: JSON.stringify(payload)
    });
    msgEl.textContent = `${res.message} (Anomalies flagged: ${res.anomalies_flagged})`;
    msgEl.className = 'text-xs mt-3 font-semibold text-emerald-600';
    msgEl.classList.remove('hidden');
    await loadManualEntries();
    loadDashboard();
    loadUnreadAlertsCount();
  } catch (err) {
    msgEl.textContent = err.message;
    msgEl.className = 'text-xs mt-3 font-semibold text-red-600';
    msgEl.classList.remove('hidden');
  }
}

// ----------------- Tab 5: Alerts ----------------- //

async function loadUnreadAlertsCount() {
  try {
    const data = await apiCall('/alerts/');
    const badge = document.getElementById('unreadBadge');
    if (data.unread_count > 0) {
      badge.classList.remove('hidden');
    } else {
      badge.classList.add('hidden');
    }
  } catch (err) {}
}

async function loadAlerts() {
  try {
    const data = await apiCall('/alerts/');
    document.getElementById('emailAlertToggle').checked = data.email_alerts_enabled;
    const container = document.getElementById('alertsListContainer');

    if (!data.alerts || data.alerts.length === 0) {
      container.innerHTML = '<div class="text-xs text-slate-400 py-6 text-center">No alerts logged yet. When an anomaly is detected, an alert will be recorded here.</div>';
      return;
    }

    container.innerHTML = data.alerts.map(a => `
      <div class="py-3 flex items-start justify-between ${a.is_read ? 'opacity-70' : 'bg-red-50/40 p-2 rounded-lg'}">
        <div class="flex items-start space-x-3">
          <div class="w-8 h-8 rounded-lg bg-red-100 text-red-600 flex items-center justify-center text-sm shrink-0 mt-0.5">
            <i class="fa-solid fa-triangle-exclamation"></i>
          </div>
          <div>
            <div class="flex items-center space-x-2">
              <span class="text-xs font-bold text-slate-900">${a.message}</span>
              ${!a.is_read ? '<span class="text-[9px] bg-red-600 text-white font-bold px-1.5 py-0.5 rounded">NEW</span>' : ''}
              ${a.email_sent ? '<span class="text-[9px] bg-blue-100 text-blue-700 font-semibold px-1.5 py-0.5 rounded">Email Sent</span>' : ''}
            </div>
            <div class="text-[11px] text-slate-400 mt-1">${a.created_at.replace('T', ' ').slice(0, 19)}</div>
          </div>
        </div>
        ${!a.is_read ? `<button onclick="markAlertRead(${a.id})" class="text-xs text-blue-600 hover:underline">Mark read</button>` : ''}
      </div>
    `).join('');
  } catch (err) {
    console.error(err);
  }
}

async function markAlertRead(alertId) {
  try {
    await apiCall(`/alerts/${alertId}/read`, { method: 'POST' });
    loadAlerts();
    loadUnreadAlertsCount();
  } catch (err) {
    alert(err.message);
  }
}

async function markAllAlertsRead() {
  try {
    await apiCall('/alerts/mark-all-read', { method: 'POST' });
    loadAlerts();
    loadUnreadAlertsCount();
  } catch (err) {
    alert(err.message);
  }
}

async function toggleEmailAlerts(checked) {
  try {
    await apiCall('/alerts/preferences', {
      method: 'POST',
      body: JSON.stringify({ email_alerts_enabled: checked })
    });
  } catch (err) {
    alert(err.message);
  }
}

// ----------------- Tab 6: Doctor Collaboration ----------------- //

async function loadDoctorPortal() {
  if (currentUser.role === 'doctor') {
    // Doctor View
    try {
      const data = await apiCall('/doctor/patients');
      const list = document.getElementById('doctorPatientList');
      if (!data.shared_patients || data.shared_patients.length === 0) {
        list.innerHTML = '<div class="text-xs text-slate-400 py-4">No patients have shared access with your email yet.</div>';
        return;
      }
      list.innerHTML = data.shared_patients.map(p => `
        <div class="p-4 bg-slate-50 border border-slate-200 rounded-xl flex justify-between items-center">
          <div>
            <div class="font-bold text-xs text-slate-800">${p.patient_name} (${p.patient_email})</div>
            <div class="text-[11px] text-slate-500">Shared since: ${p.shared_since?.slice(0, 10)} | Baseline: ${p.is_established ? 'Established (14+ Days)' : 'Calibrating'}</div>
          </div>
          <button onclick="viewPatientTwinReadOnly(${p.patient_id})" class="px-3 py-1.5 bg-blue-600 text-white rounded text-xs font-bold hover:bg-blue-700">View Twin (Read-Only)</button>
        </div>
      `).join('');
    } catch (err) {
      console.error(err);
    }
  } else {
    // Patient View
    try {
      const data = await apiCall('/doctor/my-shares');
      const list = document.getElementById('activeSharesList');
      if (!data.shares || data.shares.length === 0) {
        list.innerHTML = '<div class="text-xs text-slate-400">No doctors currently have access to your health twin.</div>';
        return;
      }
      list.innerHTML = data.shares.map(s => `
        <div class="p-3 bg-slate-50 border border-slate-200 rounded-lg flex justify-between items-center text-xs">
          <div>
            <span class="font-bold text-slate-800">${s.doctor_email}</span>
            <span class="text-[11px] text-slate-500 ml-2">${s.is_active ? '(Active Read-Only Access)' : '(Revoked)'}</span>
          </div>
          ${s.is_active ? `<button onclick="revokeDoctorShare('${s.doctor_email}')" class="text-xs text-red-600 hover:underline font-semibold">Revoke Access</button>` : ''}
        </div>
      `).join('');
    } catch (err) {
      console.error(err);
    }
  }
}

async function shareWithDoctor() {
  const emailInput = document.getElementById('shareDoctorEmailInput');
  const email = emailInput.value.trim();
  if (!email) return alert('Please enter a doctor email.');

  try {
    const res = await apiCall('/doctor/share', {
      method: 'POST',
      body: JSON.stringify({ doctor_email: email })
    });
    alert(res.message);
    emailInput.value = '';
    loadDoctorPortal();
  } catch (err) {
    alert(err.message);
  }
}

async function revokeDoctorShare(email) {
  if (!confirm(`Revoke access for ${email}?`)) return;
  try {
    const res = await apiCall('/doctor/revoke', {
      method: 'POST',
      body: JSON.stringify({ doctor_email: email })
    });
    alert(res.message);
    loadDoctorPortal();
  } catch (err) {
    alert(err.message);
  }
}

async function viewPatientTwinReadOnly(patientId) {
  try {
    const twin = await apiCall(`/doctor/patient/${patientId}/twin`);
    const card = document.getElementById('doctorSelectedTwinCard');
    const latest = (twin.recent_metrics && twin.recent_metrics[0]) || {};
    const risk = (twin.forecast && twin.forecast.risk_level) || 'Calibrating';
    const rowsHtml = (twin.recent_metrics || []).slice(0, 7).map(m => `
      <tr class="border-b border-slate-100">
        <td class="py-1.5 px-2 font-medium text-slate-700">${m.date_str}</td>
        <td class="py-1.5 px-2">${m.steps !== null ? m.steps.toLocaleString() : '--'}</td>
        <td class="py-1.5 px-2">${m.heart_rate !== null ? m.heart_rate + ' bpm' : '--'}</td>
        <td class="py-1.5 px-2">${m.resting_heart_rate !== null ? m.resting_heart_rate + ' bpm' : '--'}</td>
        <td class="py-1.5 px-2">${m.sleep_duration !== null ? m.sleep_duration + ' hrs' : '--'}</td>
      </tr>
    `).join('');

    card.innerHTML = `
      <div class="bg-slate-50 border border-slate-200 rounded-xl p-4 space-y-3">
        <div class="flex flex-wrap justify-between items-center gap-2">
          <div>
            <h4 class="text-sm font-bold text-slate-900">Patient Digital Twin: ${twin.patient.name}</h4>
            <p class="text-xs text-slate-500">${twin.patient.email} • Strictly Read-Only Clinical View (US-12, NFR-04)</p>
          </div>
          <span class="text-xs font-bold px-2.5 py-1 rounded-full bg-blue-100 text-blue-700">7-Day Risk: ${risk}</span>
        </div>
        <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
          <div class="bg-white p-3 rounded-lg border border-slate-200"><div class="text-slate-400">Latest Heart Rate</div><div class="text-base font-bold text-slate-900">${latest.heart_rate ?? '--'} bpm</div></div>
          <div class="bg-white p-3 rounded-lg border border-slate-200"><div class="text-slate-400">Resting HR</div><div class="text-base font-bold text-slate-900">${latest.resting_heart_rate ?? '--'} bpm</div></div>
          <div class="bg-white p-3 rounded-lg border border-slate-200"><div class="text-slate-400">Sleep Duration</div><div class="text-base font-bold text-slate-900">${latest.sleep_duration ?? '--'} hrs</div></div>
          <div class="bg-white p-3 rounded-lg border border-slate-200"><div class="text-slate-400">Daily Steps</div><div class="text-base font-bold text-slate-900">${latest.steps != null ? latest.steps.toLocaleString() : '--'}</div></div>
        </div>
        <div class="overflow-x-auto bg-white rounded-lg border border-slate-200">
          <table class="w-full text-left text-xs">
            <thead><tr class="border-b border-slate-200 text-slate-500"><th class="py-2 px-2">Date</th><th class="py-2 px-2">Steps</th><th class="py-2 px-2">Heart Rate</th><th class="py-2 px-2">Resting HR</th><th class="py-2 px-2">Sleep</th></tr></thead>
            <tbody>${rowsHtml || '<tr><td colspan="5" class="py-3 text-center text-slate-400">No metrics recorded yet.</td></tr>'}</tbody>
          </table>
        </div>
      </div>
    `;
    card.classList.remove('hidden');
  } catch (err) {
    alert(err.message);
  }
}

// ----------------- Tab 7: Admin Console (FR-16) ----------------- //

async function loadAdminUsers() {
  try {
    const data = await apiCall('/admin/users');
    const tbody = document.getElementById('adminUserTableBody');
    tbody.innerHTML = data.users.map(u => `
      <tr class="hover:bg-slate-50">
        <td class="py-2.5 px-3 font-mono">${u.id}</td>
        <td class="py-2.5 px-3 font-bold text-slate-800">${u.name}</td>
        <td class="py-2.5 px-3">${u.email}</td>
        <td class="py-2.5 px-3 uppercase text-[10px] font-bold"><span class="px-2 py-0.5 rounded bg-slate-100">${u.role}</span></td>
        <td class="py-2.5 px-3">${u.is_active ? '<span class="badge-normal text-[10px]">ACTIVE</span>' : '<span class="badge-anomaly text-[10px]">DEACTIVATED</span>'}</td>
        <td class="py-2.5 px-3">
          ${u.role !== 'admin' ? `
            <button onclick="toggleUserStatus(${u.id}, ${!u.is_active})" class="text-xs ${u.is_active ? 'text-red-600 hover:underline' : 'text-emerald-600 hover:underline'} font-bold">
              ${u.is_active ? 'Deactivate' : 'Reactivate'}
            </button>
          ` : '<span class="text-slate-400 text-[11px]">System Superuser</span>'}
        </td>
      </tr>
    `).join('');
  } catch (err) {
    alert(err.message);
  }
}

async function toggleUserStatus(userId, shouldActivate) {
  try {
    const res = await apiCall('/admin/toggle-status', {
      method: 'POST',
      body: JSON.stringify({ user_id: userId, is_active: shouldActivate })
    });
    alert(res.message);
    loadAdminUsers();
  } catch (err) {
    alert(err.message);
  }
}

// ----------------- Tab 8: Settings & Consent (FR-02, FR-14) ----------------- //

async function loadSettings() {
  try {
    const cData = await apiCall('/consent/status');
    const text = document.getElementById('consentStatusText');
    const dtText = document.getElementById('consentDateText');
    const btn = document.getElementById('toggleConsentBtn');

    if (cData.has_consented) {
      text.textContent = 'Consent Status: Active (Granted)';
      text.className = 'text-xs font-bold text-emerald-700';
      dtText.textContent = `Granted: ${cData.consent_date?.replace('T', ' ').slice(0, 19)}`;
      btn.textContent = 'Withdraw Consent';
      btn.className = 'px-3.5 py-1.5 text-xs font-bold rounded-lg transition bg-red-50 text-red-700 hover:bg-red-100';
    } else {
      text.textContent = 'Consent Status: Withdrawn / Pending';
      text.className = 'text-xs font-bold text-amber-700';
      dtText.textContent = cData.withdrawn_date ? `Withdrawn: ${cData.withdrawn_date?.replace('T', ' ').slice(0, 19)}` : 'Not yet consented';
      btn.textContent = 'Grant Consent';
      btn.className = 'px-3.5 py-1.5 text-xs font-bold rounded-lg transition bg-emerald-50 text-emerald-700 hover:bg-emerald-100';
    }
  } catch (err) {
    console.error(err);
  }
}

async function toggleConsent() {
  try {
    const status = await apiCall('/consent/status');
    if (status.has_consented) {
      if (!confirm('Withdrawing consent will immediately halt all wearable data collection. Continue?')) return;
      const res = await apiCall('/consent/withdraw', { method: 'POST' });
      alert(res.message);
    } else {
      const res = await apiCall('/consent/grant', { method: 'POST' });
      alert(res.message);
    }
    loadSettings();
  } catch (err) {
    alert(err.message);
  }
}

function showDeleteAccountModal() {
  document.getElementById('deleteModal').classList.remove('hidden');
}

function hideDeleteAccountModal() {
  document.getElementById('deleteModal').classList.add('hidden');
  document.getElementById('deleteConfirmPassword').value = '';
  document.getElementById('deleteErrorMsg').classList.add('hidden');
}

async function confirmAccountDeletion() {
  const pwd = document.getElementById('deleteConfirmPassword').value;
  const errDiv = document.getElementById('deleteErrorMsg');
  errDiv.classList.add('hidden');

  if (!pwd) {
    errDiv.textContent = 'Please enter your password.';
    errDiv.classList.remove('hidden');
    return;
  }

  try {
    const res = await apiCall('/auth/delete-account', {
      method: 'POST',
      body: JSON.stringify({ password: pwd })
    });
    alert(res.message);
    hideDeleteAccountModal();
    handleLogout();
  } catch (err) {
    errDiv.textContent = err.message;
    errDiv.classList.remove('hidden');
  }
}

// ----------------- PDF Export (FR-13, US-13) ----------------- //

function exportPdfReport() {
  const token = localStorage.getItem('token');
  if (!token) return alert('Please login first.');

  // Direct download trigger with Authorization
  fetch('/api/reports/export-pdf', {
    headers: { 'Authorization': `Bearer ${token}` }
  })
  .then(async res => {
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Failed to export report');
    }
    return res.blob();
  })
  .then(blob => {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `Digital_Twin_Health_Report_${currentUser.name.replace(/\s+/g, '_')}.pdf`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  })
  .catch(err => {
    alert(err.message);
  });
}
