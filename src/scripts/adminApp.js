// adminApp.js — Controlador del Panel de Administración de Vitralia (cero dependencias externas)

const TOKEN_KEY = 'vitralia_admin_token';

const SECTION_META = {
  overview: {
    title: 'Resumen y Estadísticas',
    subtitle: 'Indicadores clave, ventas diarias y embudo de conversión',
  },
  tickets: {
    title: 'Órdenes / Tickets',
    subtitle: 'Gestión de pedidos, estados operativos y notificaciones WhatsApp',
  },
  encargos: {
    title: 'Encargos a Medida',
    subtitle: 'Solicitudes personalizadas de vitrales, iluminación y proyectos especiales',
  },
  productos: {
    title: 'Catálogo de Productos',
    subtitle: 'Creación, edición, stock y disponibilidad en vivo',
  },
  tendencias: {
    title: 'Tendencias y Telemetría',
    subtitle: 'Productos en tendencia, eventos en vivo y auditoría administrativa',
  },
  usuarios: {
    title: 'Usuarios y Clientes',
    subtitle: 'Equipo administrativo con roles y directorio consolidado de clientes',
  },
  config: {
    title: 'Configuración',
    subtitle: 'Tasa oficial USD → CUP, horarios del taller y salud del sistema',
  },
};

const ESTADOS = ['pendiente', 'confirmado', 'en_proceso', 'completado', 'cancelado'];

const ESTADO_LABELS = {
  pendiente: 'Pendiente',
  confirmado: 'Confirmado',
  en_proceso: 'En proceso',
  completado: 'Completado',
  cancelado: 'Cancelado',
};

const ESTADO_COLORS = {
  pendiente: { bg: '#FEF3C7', text: '#92400E', bar: '#D97706' },
  confirmado: { bg: '#DBEAFE', text: '#1E40AF', bar: '#1D3E78' },
  en_proceso: { bg: '#E0E7FF', text: '#3730A3', bar: '#4F46E5' },
  completado: { bg: '#CCFBF1', text: '#0F766E', bar: '#0F766E' },
  cancelado: { bg: '#FEE2E2', text: '#B91C1C', bar: '#B91C1C' },
};

const EVENT_LABELS = {
  page_view: 'Visitas a la tienda',
  product_view: 'Vista de producto',
  add_to_cart: 'Añadido al carrito',
  currency_switch: 'Cambio de moneda',
  ticket_created: 'Orden creada',
  encargo_created: 'Encargo creado',
};

const ORIGEN_LABELS = {
  compra_rapida: 'Compra rápida',
  carrito: 'Carrito web',
  web: 'Tienda web',
};

const FOCUSABLE_SELECTOR =
  'a[href], button:not([disabled]), textarea:not([disabled]), input:not([type="hidden"]):not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])';

const STAR_SVG =
  '<svg class="w-3 h-3 flex-shrink-0" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"/></svg>';

const state = {
  apiBase: '',
  token: '',
  user: null,
  activeSection: 'overview',
  overviewDays: 30,
  tasaCup: 350,
  tickets: [],
  encargos: [],
  productos: [],
  users: [],
  clients: [],
  usersSubtab: 'team',
  waHealth: null,
  confirmCallback: null,
  openModals: [],
  lastOverviewData: null,
  isMobileViewport: typeof window !== 'undefined' ? window.innerWidth < 640 : false,
};

function formatEventType(type) {
  return EVENT_LABELS[type] || String(type || 'Evento');
}

function formatOrigen(origen) {
  return ORIGEN_LABELS[origen] || String(origen || 'Tienda web');
}

function formatWaDetail(detail) {
  const raw = String(detail || '').trim();
  if (!raw) return 'Estado verificado';
  const low = raw.toLowerCase();
  if (low === 'open' || low === 'status: open' || low === 'connected') {
    return 'Sesión conectada';
  }
  if (low === 'close' || low === 'closed' || low === 'disconnected') {
    return 'Sesión desconectada';
  }
  return raw;
}

// ==================== UTILIDADES ====================
function $(id) {
  return document.getElementById(id);
}

function escapeHtml(val) {
  return String(val ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function fmtUsd(amount) {
  const n = Number(amount || 0);
  return `$${n.toLocaleString('en-US', { minimumFractionDigits: n % 1 === 0 ? 0 : 2, maximumFractionDigits: 2 })} USD`;
}

function fmtCup(amount) {
  const n = Math.round(Number(amount || 0));
  return `$${n.toLocaleString('en-US')} CUP`;
}

function fmtDate(iso) {
  if (!iso) return '—';
  try {
    const normalized = String(iso).includes('T') ? String(iso) : `${String(iso).replace(' ', 'T')}Z`;
    const d = new Date(normalized);
    if (Number.isNaN(d.getTime())) return String(iso);
    return d.toLocaleString('es-ES', {
      day: '2-digit',
      month: 'short',
      hour: '2-digit',
      minute: '2-digit',
    });
  } catch {
    return String(iso);
  }
}

function resolveApiBase() {
  const root = $('admin-app');
  const params = new URLSearchParams(window.location.search);
  const queryApi = params.get('api');
  if (queryApi) return queryApi.replace(/\/+$/, '');

  const attrBase = root?.getAttribute('data-api-base') || '';
  if (attrBase) return attrBase.replace(/\/+$/, '');

  const host = window.location.hostname;
  if (host === 'localhost' || host === '127.0.0.1') {
    return 'http://127.0.0.1:8010';
  }
  return '';
}

function showToast(message, type = 'success') {
  const container = $('toast-container');
  if (!container) return;
  const el = document.createElement('div');
  const styles =
    type === 'error'
      ? 'bg-red-700 text-white border-red-800'
      : type === 'info'
        ? 'bg-sapphire text-white border-cobalt'
        : 'bg-status-success text-white border-teal-800';
  el.className = `pointer-events-auto rounded-xl border px-4 py-3 text-xs sm:text-sm font-medium shadow-lg transition-opacity transition-transform ${styles}`;
  el.textContent = message;
  container.appendChild(el);
  setTimeout(() => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(6px)';
    setTimeout(() => el.remove(), 220);
  }, 3400);
}

function debounce(fn, ms = 260) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), ms);
  };
}

// ==================== API CLIENT ====================
async function apiFetch(path, options = {}) {
  const headers = {
    ...(options.headers || {}),
  };
  if (options.body && !(options.body instanceof FormData) && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json';
  }
  if (state.token) {
    headers['Authorization'] = `Bearer ${state.token}`;
  }

  let res;
  try {
    res = await fetch(`${state.apiBase}${path}`, {
      ...options,
      headers,
    });
  } catch (err) {
    const msg = String(err?.message || '');
    if (err instanceof TypeError || /failed to fetch|networkerror|load failed/i.test(msg)) {
      throw new Error('Error de conexión con el servidor. Verifica tu red e intenta nuevamente.');
    }
    throw err;
  }

  if (res.status === 401 && !options.skipAuthReset) {
    clearSession();
    showLoginView('Tu sesión expiró. Vuelve a iniciar sesión.');
    throw new Error('Sesión expirada');
  }

  let data = null;
  const text = await res.text();
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = { detail: text };
    }
  }

  if (!res.ok) {
    const msg =
      (data && (typeof data.detail === 'string' ? data.detail : data.message)) ||
      `Error HTTP ${res.status}`;
    throw new Error(msg);
  }

  return data;
}

// ==================== AUTH ====================
function saveToken(token) {
  state.token = token;
  try {
    sessionStorage.setItem(TOKEN_KEY, token);
  } catch {
    // ignore
  }
}

function clearSession() {
  state.token = '';
  state.user = null;
  try {
    sessionStorage.removeItem(TOKEN_KEY);
  } catch {
    // ignore
  }
}

function showLoginView(errorMsg = '') {
  $('dashboard-view')?.classList.add('hidden');
  $('login-view')?.classList.remove('hidden');
  const errBox = $('login-error');
  if (errBox) {
    if (errorMsg) {
      errBox.textContent = errorMsg;
      errBox.classList.remove('hidden');
    } else {
      errBox.textContent = '';
      errBox.classList.add('hidden');
    }
  }
}

function showDashboardView() {
  $('login-view')?.classList.add('hidden');
  $('dashboard-view')?.classList.remove('hidden');
  if (state.user) {
    const displayName = state.user.nombre || state.user.username || 'Administrador';
    $('sidebar-user-name').textContent = displayName;
    $('sidebar-user-role').textContent = state.user.rol || 'admin';
    $('sidebar-user-avatar').textContent = displayName.trim().charAt(0).toUpperCase() || 'A';
  }
}

async function checkExistingSession() {
  let saved = '';
  try {
    saved = sessionStorage.getItem(TOKEN_KEY) || '';
  } catch {
    saved = '';
  }
  if (!saved) {
    showLoginView();
    return;
  }
  state.token = saved;
  try {
    const res = await apiFetch('/api/admin/auth/me', { skipAuthReset: true });
    state.user = res.user || res;
    showDashboardView();
    await switchSection('overview');
  } catch {
    clearSession();
    showLoginView();
  }
}

async function handleLoginSubmit(payload, btn) {
  const errBox = $('login-error');
  errBox.classList.add('hidden');
  const originalText = btn.textContent;
  btn.disabled = true;
  btn.textContent = 'Verificando...';
  try {
    const res = await apiFetch('/api/admin/auth/login', {
      method: 'POST',
      body: JSON.stringify(payload),
      skipAuthReset: true,
    });
    if (!res || !res.token) {
      throw new Error('Respuesta de autenticación inválida');
    }
    saveToken(res.token);
    state.user = res.user || { username: 'admin', nombre: 'Administrador', rol: 'owner' };
    showDashboardView();
    showToast(`Bienvenido, ${state.user.nombre || state.user.username}`);
    await switchSection('overview');
  } catch (err) {
    errBox.textContent = err.message || 'Credenciales inválidas';
    errBox.classList.remove('hidden');
  } finally {
    btn.disabled = false;
    btn.textContent = originalText;
  }
}

async function handleQuickLogin(btn) {
  const errBox = $('login-error');
  errBox.classList.add('hidden');
  const originalHtml = btn.innerHTML;
  btn.disabled = true;
  btn.textContent = 'Ingresando...';
  try {
    const res = await apiFetch('/api/admin/auth/quick-login', {
      method: 'POST',
      skipAuthReset: true,
    });
    if (!res || !res.token) {
      throw new Error('No se pudo iniciar el acceso rápido');
    }
    saveToken(res.token);
    state.user = res.user || { username: 'admin', nombre: 'Administrador', rol: 'owner' };
    showDashboardView();
    showToast(`Acceso rápido activo — ${state.user.nombre || state.user.username}`);
    await switchSection('overview');
  } catch (err) {
    errBox.textContent = err.message || 'Acceso rápido no disponible';
    errBox.classList.remove('hidden');
  } finally {
    btn.disabled = false;
    btn.innerHTML = originalHtml;
  }
}

async function handleLogout() {
  try {
    await apiFetch('/api/admin/auth/logout', { method: 'POST', skipAuthReset: true });
  } catch {
    // ignore logout error
  }
  clearSession();
  showLoginView();
  showToast('Sesión cerrada correctamente', 'info');
}

// ==================== NAVEGACIÓN & MODALES ====================
function closeMobileSidebar() {
  $('admin-sidebar')?.classList.add('-translate-x-full');
  $('sidebar-backdrop')?.classList.add('hidden');
}

function openMobileSidebar() {
  $('admin-sidebar')?.classList.remove('-translate-x-full');
  $('sidebar-backdrop')?.classList.remove('hidden');
}

function getFocusableElements(container) {
  if (!container) return [];
  return Array.from(container.querySelectorAll(FOCUSABLE_SELECTOR)).filter(
    (el) => el.getClientRects().length > 0 && !el.hasAttribute('hidden')
  );
}

function openModal(id) {
  const m = $(id);
  if (!m) return;
  const lastFocused = document.activeElement instanceof HTMLElement ? document.activeElement : null;
  m.classList.remove('hidden');

  const existingIdx = state.openModals.findIndex((entry) => entry.id === id);
  if (existingIdx !== -1) {
    state.openModals.splice(existingIdx, 1);
  }
  state.openModals.push({ id, lastFocused });

  requestAnimationFrame(() => {
    const focusables = getFocusableElements(m);
    const titleEl = m.querySelector('[id$="-title"]');
    if (focusables.length > 0) {
      focusables[0].focus();
    } else if (titleEl instanceof HTMLElement) {
      titleEl.focus();
    }
  });
}

function closeModal(id) {
  const m = $(id);
  if (m) m.classList.add('hidden');

  let restored = null;
  const idx = state.openModals.findIndex((entry) => entry.id === id);
  if (idx !== -1) {
    restored = state.openModals[idx].lastFocused;
    state.openModals.splice(idx, 1);
  }

  if (restored && document.contains(restored) && typeof restored.focus === 'function') {
    requestAnimationFrame(() => restored.focus());
  }
}

function trapModalFocus(e) {
  if (!state.openModals.length) return;
  const top = state.openModals[state.openModals.length - 1];
  const modal = $(top.id);
  if (!modal || modal.classList.contains('hidden')) return;

  const focusables = getFocusableElements(modal);
  if (!focusables.length) {
    e.preventDefault();
    const titleEl = modal.querySelector('[id$="-title"]');
    if (titleEl instanceof HTMLElement) titleEl.focus();
    return;
  }

  const first = focusables[0];
  const last = focusables[focusables.length - 1];
  const active = document.activeElement;

  if (e.shiftKey) {
    if (active === first || !modal.contains(active)) {
      e.preventDefault();
      last.focus();
    }
  } else if (active === last || !modal.contains(active)) {
    e.preventDefault();
    first.focus();
  }
}

function askConfirm(title, message, onConfirm) {
  $('modal-confirm-title').textContent = title;
  $('modal-confirm-msg').textContent = message;
  state.confirmCallback = onConfirm;
  openModal('modal-confirm');
}

async function switchSection(sectionName) {
  if (!SECTION_META[sectionName]) sectionName = 'overview';
  state.activeSection = sectionName;

  document.querySelectorAll('.admin-section').forEach((sec) => {
    sec.classList.toggle('hidden', sec.getAttribute('data-section') !== sectionName);
  });

  document.querySelectorAll('.nav-item').forEach((btn) => {
    btn.classList.toggle('is-active', btn.getAttribute('data-nav') === sectionName);
  });

  $('page-title').textContent = SECTION_META[sectionName].title;
  $('page-subtitle').textContent = SECTION_META[sectionName].subtitle;
  closeMobileSidebar();

  await loadSectionData(sectionName);
}

async function loadSectionData(sectionName) {
  const loader = $('section-loading-bar');
  loader?.classList.remove('hidden');
  try {
    switch (sectionName) {
      case 'overview':
        await loadOverview();
        break;
      case 'tickets':
        await loadTickets();
        break;
      case 'encargos':
        await loadEncargos();
        break;
      case 'productos':
        await loadProductos();
        break;
      case 'tendencias':
        await loadTendencias();
        break;
      case 'usuarios':
        await loadUsuariosYClientes();
        break;
      case 'config':
        await loadConfig();
        break;
    }
  } catch (err) {
    if (err.message !== 'Sesión expirada') {
      showToast(err.message || 'Error al cargar datos', 'error');
    }
  } finally {
    loader?.classList.add('hidden');
  }
}

function updateHeaderWaPill(waHealth) {
  const pill = $('header-wa-pill');
  if (!pill || !waHealth) return;
  const ok = Boolean(waHealth.connected);
  const statusLabel = ok ? 'WhatsApp: Conectado' : 'WhatsApp: Desconectado';
  pill.className = ok
    ? 'inline-flex items-center gap-1.5 px-2.5 sm:px-3 py-1.5 rounded-full text-xs font-semibold bg-teal-50 text-status-success border border-teal-200'
    : 'inline-flex items-center gap-1.5 px-2.5 sm:px-3 py-1.5 rounded-full text-xs font-semibold bg-amber-50 text-amber-800 border border-amber-200';
  pill.setAttribute('aria-label', statusLabel);
  pill.innerHTML = `<span class="h-2 w-2 rounded-full ${ok ? 'bg-status-success' : 'bg-amber-500'}" aria-hidden="true"></span><span class="sm:hidden" aria-hidden="true">WA</span><span class="hidden sm:inline">${statusLabel}</span>`;
  pill.title = formatWaDetail(waHealth.detail);
}

function updateSidebarBadges(kpis) {
  const tBadge = $('badge-tickets-pending');
  const eBadge = $('badge-encargos-pending');
  if (tBadge) {
    const n = Number(kpis?.tickets_pendientes || 0);
    tBadge.textContent = String(n);
    tBadge.classList.toggle('hidden', n <= 0);
  }
  if (eBadge) {
    const n = Number(kpis?.encargos_pendientes || 0);
    eBadge.textContent = String(n);
    eBadge.classList.toggle('hidden', n <= 0);
  }
}

// ==================== 1. RESUMEN Y ESTADÍSTICAS ====================
async function loadOverview() {
  const data = await apiFetch(`/api/admin/analytics/overview?days=${state.overviewDays}`);
  state.lastOverviewData = data;
  state.tasaCup = Number(data.tasa_cup || 350);
  state.waHealth = data.wa_health || { connected: false, detail: 'Sin datos' };

  const kpis = data.kpis || {};
  updateSidebarBadges(kpis);
  updateHeaderWaPill(state.waHealth);

  $('overview-rate-info').innerHTML =
    `Tasa activa: <strong class="text-sapphire tabular-nums">1 USD = ${state.tasaCup.toLocaleString('en-US')} CUP</strong>`;

  $('kpi-ingresos-usd').textContent = fmtUsd(kpis.ingresos_usd);
  $('kpi-ingresos-cup').textContent = `≈ ${fmtCup(kpis.ingresos_cup)}`;
  $('kpi-tickets-total').textContent = String(kpis.total_tickets ?? 0);
  $('kpi-tickets-sub').textContent =
    `${kpis.tickets_pendientes ?? 0} pendientes · ${kpis.tickets_completados ?? 0} completadas`;
  $('kpi-ticket-avg').textContent = fmtUsd(kpis.ticket_promedio_usd);
  $('kpi-productos-sub').textContent =
    `${kpis.productos_disponibles ?? 0} / ${kpis.productos_activos ?? 0} productos disponibles`;
  $('kpi-encargos-total').textContent = String(kpis.total_encargos ?? 0);
  $('kpi-encargos-sub').textContent = `${kpis.encargos_pendientes ?? 0} activos pendientes`;

  const waRateEl = $('kpi-wa-rate');
  const waRate = Number(kpis.wa_delivery_rate ?? 0);
  const totalEnvios = Number(kpis.total_tickets || 0) + Number(kpis.total_encargos || 0);
  waRateEl.textContent = `${waRate.toFixed(1)}%`;
  const waColorClass =
    totalEnvios === 0 && waRate === 0
      ? 'text-ink-muted'
      : waRate >= 80
        ? 'text-status-success'
        : waRate >= 50
          ? 'text-amber-700'
          : 'text-status-error';
  waRateEl.className = `text-2xl sm:text-3xl font-bold mt-2 tabular-nums ${waColorClass}`;

  $('kpi-visitas-total').textContent = Number(kpis.total_visitas ?? 0).toLocaleString('en-US');
  $('kpi-conversion-sub').textContent =
    `${kpis.sesiones_unicas ?? 0} sesiones · ${Number(kpis.tasa_conversion_pct ?? 0).toFixed(1)}% conversión`;

  renderSalesChartSvg(data.sales_series || []);
  renderStatusChartSvg(data.status_breakdown || {});
  renderFunnelSvg(data.funnel || {});
  renderCurrencyAndWaBoxes(data.currency_breakdown || {}, state.waHealth);
}

function renderSalesChartSvg(series) {
  const container = $('chart-sales-container');
  if (!container) return;

  if (!series.length) {
    container.innerHTML = `<p class="text-sm text-ink-muted py-10 text-center">No hay actividad registrada en este período.</p>`;
    return;
  }

  const isMobile = window.innerWidth < 640;
  const isCompactViewport = window.innerWidth < 1024;
  const visibleSeries = isMobile && series.length > 10 ? series.slice(-10) : series;
  const width = isMobile ? 340 : 760;
  const height = isMobile ? 220 : 250;
  const padL = isMobile ? 48 : 56;
  const padR = isMobile ? 28 : 24;
  const padT = 20;
  const padB = 34;
  const chartW = width - padL - padR;
  const chartH = height - padT - padB;
  const fontSize = isCompactViewport ? 13 : 12;

  const maxRev = Math.max(10, ...visibleSeries.map((d) => Number(d.ingresos_usd || 0)));
  const maxTickets = Math.max(1, ...visibleSeries.map((d) => Number(d.tickets || 0)));
  const stepX = visibleSeries.length > 1 ? chartW / (visibleSeries.length - 1) : chartW;
  const barW = Math.max(4, Math.min(18, (chartW / visibleSeries.length) * 0.42));

  const gridLines = [0, 0.25, 0.5, 0.75, 1]
    .map((pct) => {
      const y = padT + chartH - pct * chartH;
      const val = Math.round(maxRev * pct);
      return `
        <line x1="${padL}" y1="${y.toFixed(1)}" x2="${width - padR}" y2="${y.toFixed(1)}" stroke="#DCE4F0" stroke-dasharray="3 3" />
        <text x="${padL - 6}" y="${(y + 4).toFixed(1)}" text-anchor="end" fill="#475569" font-size="${fontSize}">$${val}</text>
      `;
    })
    .join('');

  const points = visibleSeries.map((d, i) => {
    const x = visibleSeries.length === 1 ? padL + chartW / 2 : padL + i * stepX;
    const rev = Number(d.ingresos_usd || 0);
    const y = padT + chartH - (rev / maxRev) * chartH;
    return { x, y, ...d };
  });

  const linePath = points
    .map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`)
    .join(' ');
  const areaPath = `${linePath} L ${points[points.length - 1].x.toFixed(1)} ${(padT + chartH).toFixed(1)} L ${points[0].x.toFixed(1)} ${(padT + chartH).toFixed(1)} Z`;

  const bars = points
    .map((p) => {
      const t = Number(p.tickets || 0);
      if (t <= 0) return '';
      const bh = Math.max(4, (t / maxTickets) * (chartH * 0.55));
      const by = padT + chartH - bh;
      return `
        <rect x="${(p.x - barW / 2).toFixed(1)}" y="${by.toFixed(1)}" width="${barW.toFixed(1)}" height="${bh.toFixed(1)}" rx="3" fill="#1D3E78" opacity="0.28">
          <title>${escapeHtml(p.date)}: ${t} órdenes · ${fmtUsd(p.ingresos_usd)}</title>
        </rect>
      `;
    })
    .join('');

  const dots = points
    .map((p) => {
      const rev = Number(p.ingresos_usd || 0);
      const t = Number(p.tickets || 0);
      if (visibleSeries.length > 35 && rev === 0 && t === 0) return '';
      return `
        <circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="${rev > 0 ? 4 : 2.5}" fill="${rev > 0 ? '#D4AF37' : '#94A3B8'}" stroke="#FFFFFF" stroke-width="1.5">
          <title>${escapeHtml(p.date)}: ${fmtUsd(rev)} (${t} órdenes, ${p.encargos || 0} encargos)</title>
        </circle>
      `;
    })
    .join('');

  const maxLabels = isMobile ? 4 : 7;
  const labelStep = Math.max(1, Math.ceil(visibleSeries.length / maxLabels));
  const xLabels = points
    .filter((_, i) => i % labelStep === 0 || i === points.length - 1)
    .map(
      (p) =>
        `<text x="${p.x.toFixed(1)}" y="${height - 8}" text-anchor="middle" fill="#475569" font-size="${fontSize}">${escapeHtml(String(p.date).slice(5))}</text>`
    )
    .join('');

  const mobileNote =
    isMobile && series.length > 10
      ? `<p class="text-[11px] text-ink-muted mt-2 text-right">Mostrando los últimos 10 días más recientes</p>`
      : '';

  container.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" class="w-full h-auto" role="img" aria-label="Gráfico de evolución diaria de ventas">
      <defs>
        <linearGradient id="vitralia-sales-area" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#D4AF37" stop-opacity="0.34" />
          <stop offset="100%" stop-color="#D4AF37" stop-opacity="0.02" />
        </linearGradient>
      </defs>
      ${gridLines}
      ${bars}
      <path d="${areaPath}" fill="url(#vitralia-sales-area)" />
      <path d="${linePath}" fill="none" stroke="#B88625" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round" />
      ${dots}
      ${xLabels}
    </svg>
    ${mobileNote}
  `;
}

function renderStatusChartSvg(breakdown) {
  const container = $('chart-status-container');
  if (!container) return;

  const entries = ESTADOS.map((key) => ({
    key,
    label: ESTADO_LABELS[key],
    count: Number(breakdown[key] || 0),
    color: ESTADO_COLORS[key].bar,
  }));
  const total = entries.reduce((sum, e) => sum + e.count, 0);

  const isMobile = window.innerWidth < 640;
  const rowH = 38;
  const width = isMobile ? 320 : 460;
  const height = entries.length * rowH + 10;
  const barX = isMobile ? 88 : 112;
  const maxBarW = isMobile ? 158 : 260;
  const fontSize = 12;

  const rowsSvg = entries
    .map((e, idx) => {
      const y = idx * rowH + 14;
      const pct = total > 0 ? (e.count / total) * 100 : 0;
      const w = total > 0 ? Math.max(e.count > 0 ? 6 : 0, (e.count / total) * maxBarW) : 0;
      return `
        <g>
          <text x="0" y="${y + 13}" fill="#0F2342" font-size="${fontSize}" font-weight="600">${escapeHtml(e.label)}</text>
          <rect x="${barX}" y="${y}" width="${maxBarW}" height="18" rx="9" fill="#EFF4FA" />
          <rect x="${barX}" y="${y}" width="${w.toFixed(1)}" height="18" rx="9" fill="${e.color}">
            <title>${escapeHtml(e.label)}: ${e.count} (${pct.toFixed(1)}%)</title>
          </rect>
          <text x="${barX + maxBarW + 8}" y="${y + 13}" fill="#475569" font-size="${fontSize}" font-weight="600">${e.count} (${pct.toFixed(0)}%)</text>
        </g>
      `;
    })
    .join('');

  container.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" class="w-full h-auto" role="img" aria-label="Distribución de órdenes por estado">
      ${rowsSvg}
    </svg>
  `;
}

function renderFunnelSvg(funnel) {
  const container = $('chart-funnel-container');
  if (!container) return;

  const steps = [
    { key: 'page_view', label: 'Visitas a la tienda', value: Number(funnel.page_view || 0), color: '#0F2342' },
    { key: 'product_view', label: 'Vistas producto', value: Number(funnel.product_view || 0), color: '#1D3E78' },
    { key: 'add_to_cart', label: 'Añadidos carrito', value: Number(funnel.add_to_cart || 0), color: '#B88625' },
    { key: 'ticket_created', label: 'Órdenes creadas', value: Number(funnel.ticket_created || 0), color: '#0F766E' },
  ];

  const maxVal = Math.max(1, ...steps.map((s) => s.value));
  const isMobile = window.innerWidth < 640;
  const width = isMobile ? 320 : 460;
  const rowH = 36;
  const height = steps.length * rowH + 6;
  const barX = isMobile ? 124 : 148;
  const maxBarW = isMobile ? 122 : 225;
  const fontSize = 12;

  const svgRows = steps
    .map((s, idx) => {
      const y = idx * rowH + 8;
      const w = s.value > 0 ? Math.max(8, (s.value / maxVal) * maxBarW) : 0;
      const prev = idx > 0 ? steps[idx - 1].value : s.value;
      const conv = idx === 0 ? '100%' : prev > 0 ? `${Math.min(100, (s.value / prev) * 100).toFixed(0)}%` : '0%';
      return `
        <g>
          <text x="0" y="${y + 14}" fill="#0F172A" font-size="${fontSize}" font-weight="600">${escapeHtml(s.label)}</text>
          <rect x="${barX}" y="${y}" width="${maxBarW}" height="19" rx="6" fill="#EFF4FA" />
          <rect x="${barX}" y="${y}" width="${w.toFixed(1)}" height="19" rx="6" fill="${s.color}">
            <title>${escapeHtml(s.label)}: ${s.value}</title>
          </rect>
          <text x="${barX + maxBarW + 8}" y="${y + 14}" fill="#475569" font-size="${fontSize}" font-weight="600">${s.value} · ${conv}</text>
        </g>
      `;
    })
    .join('');

  container.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" class="w-full h-auto" role="img" aria-label="Embudo de conversión de telemetría">
      ${svgRows}
    </svg>
  `;
}

function renderCurrencyAndWaBoxes(currency, waHealth) {
  const currBox = $('currency-breakdown-box');
  const waBox = $('wa-health-box');
  const usd = currency.USD || { count: 0, usd: 0 };
  const cup = currency.CUP || { count: 0, usd: 0 };
  const totalCount = Number(usd.count || 0) + Number(cup.count || 0);
  const usdPct = totalCount > 0 ? Math.round((Number(usd.count || 0) / totalCount) * 100) : 50;
  const cupPct = 100 - usdPct;

  if (currBox) {
    currBox.innerHTML = `
      <p class="text-xs font-semibold text-ink-muted">Reparto de moneda</p>
      <div class="mt-2 h-2.5 w-full rounded-full bg-white overflow-hidden flex border border-porcelain-border">
        <div style="width:${usdPct}%" class="bg-sapphire h-full"></div>
        <div style="width:${cupPct}%" class="bg-gold h-full"></div>
      </div>
      <div class="mt-2 flex items-center justify-between text-xs">
        <span class="font-semibold text-sapphire tabular-nums">USD: ${usd.count || 0} (${fmtUsd(usd.usd)})</span>
        <span class="font-semibold text-gold-dark tabular-nums">CUP: ${cup.count || 0}</span>
      </div>
    `;
  }

  if (waBox) {
    const ok = Boolean(waHealth?.connected);
    const detailText = formatWaDetail(waHealth?.detail);
    waBox.innerHTML = `
      <p class="text-xs font-semibold text-ink-muted">WhatsApp Baileys</p>
      <div class="mt-2 flex items-center gap-2">
        <span class="h-2.5 w-2.5 rounded-full ${ok ? 'bg-status-success' : 'bg-amber-500'}"></span>
        <span class="text-sm font-bold ${ok ? 'text-status-success' : 'text-amber-700'}">${ok ? 'En línea' : 'Sin conexión'}</span>
      </div>
      <p class="text-xs text-ink-muted mt-1 truncate" title="${escapeHtml(detailText)}">${escapeHtml(detailText)}</p>
    `;
  }
}

// ==================== 2. ÓRDENES / TICKETS ====================
async function loadTickets() {
  const q = encodeURIComponent($('tickets-search')?.value.trim() || '');
  const estado = encodeURIComponent($('tickets-filter-estado')?.value || '');
  const moneda = encodeURIComponent($('tickets-filter-moneda')?.value || '');
  const data = await apiFetch(`/api/admin/tickets?estado=${estado}&moneda=${moneda}&q=${q}&limit=100`);
  state.tickets = data.tickets || [];
  renderTicketsTable();
}

function renderStatusSelect(codigo, current, type, fullWidth = false) {
  const options = ESTADOS.map(
    (st) => `<option value="${st}" ${st === current ? 'selected' : ''}>${ESTADO_LABELS[st]}</option>`
  ).join('');
  const sizeClass = fullWidth ? 'w-full min-h-[44px] px-3 py-2 text-sm' : 'min-h-[38px] px-2.5 py-1.5 text-xs';
  return `
    <select
      data-inline-status="${type}"
      data-codigo="${escapeHtml(codigo)}"
      aria-label="Cambiar estado de ${escapeHtml(codigo)}"
      class="${sizeClass} rounded-lg border border-porcelain-border bg-white font-semibold text-sapphire focus:border-cobalt focus:outline-none cursor-pointer"
    >
      ${options}
    </select>
  `;
}

function renderWaBadges(row) {
  const vOk = Boolean(row.wa_vendedor_enviado);
  const cOk = Boolean(row.wa_cliente_enviado);
  return `
    <div class="flex flex-wrap gap-1">
      <span class="px-2 py-0.5 rounded-full text-[11px] font-semibold ${vOk ? 'bg-teal-50 text-status-success border border-teal-200' : 'bg-amber-50 text-amber-800 border border-amber-200'}">
        V: ${vOk ? 'OK' : 'Pend'}
      </span>
      <span class="px-2 py-0.5 rounded-full text-[11px] font-semibold ${cOk ? 'bg-teal-50 text-status-success border border-teal-200' : 'bg-amber-50 text-amber-800 border border-amber-200'}">
        C: ${cOk ? 'OK' : 'Pend'}
      </span>
    </div>
  `;
}

function renderTicketsTable() {
  const tbody = $('tickets-tbody');
  const mobileBox = $('tickets-mobile-cards');
  if (!tbody) return;
  if (!state.tickets.length) {
    tbody.innerHTML = `<tr><td colspan="7" class="py-10 text-center text-sm text-ink-muted">No se encontraron órdenes con los filtros actuales.</td></tr>`;
    if (mobileBox) {
      mobileBox.innerHTML = `<p class="py-10 px-4 text-center text-sm text-ink-muted">No se encontraron órdenes con los filtros actuales.</p>`;
    }
    return;
  }

  tbody.innerHTML = state.tickets
    .map((t) => {
      const itemsCount = (t.items || []).reduce((sum, it) => sum + Number(it.cantidad || 1), 0);
      const isUsd = String(t.moneda || 'USD').toUpperCase() === 'USD';
      const totalSubHtml = isUsd
        ? ''
        : `<p class="text-[11px] text-ink-muted tabular-nums">≈ ${fmtUsd(t.total_usd)}</p>`;
      return `
        <tr class="hover:bg-porcelain/70 transition-colors">
          <td class="py-3 px-4">
            <p class="font-bold text-sapphire tabular-nums">${escapeHtml(t.codigo)}</p>
            <p class="text-xs text-ink-muted">${fmtDate(t.created_at)}</p>
          </td>
          <td class="py-3 px-4">
            <p class="font-semibold text-ink">${escapeHtml(t.cliente)}</p>
            <p class="text-xs text-ink-muted tabular-nums">${escapeHtml(t.telefono_normalizado || t.telefono_raw)}</p>
          </td>
          <td class="py-3 px-4 text-xs text-ink-muted tabular-nums">${itemsCount} pieza(s)</td>
          <td class="py-3 px-4">
            <p class="font-bold text-sapphire tabular-nums">${escapeHtml(t.total_formateado || fmtUsd(t.total_usd))}</p>
            ${totalSubHtml}
          </td>
          <td class="py-3 px-4">${renderWaBadges(t)}</td>
          <td class="py-3 px-4">${renderStatusSelect(t.codigo, t.estado, 'ticket', false)}</td>
          <td class="py-3 px-4 text-right whitespace-nowrap">
            <button
              type="button"
              data-open-ticket="${escapeHtml(t.codigo)}"
              class="min-h-[38px] px-3 py-1.5 rounded-lg text-xs font-semibold bg-cobalt-soft text-sapphire hover:bg-sapphire hover:text-white transition-colors cursor-pointer"
            >
              Ver Detalle
            </button>
          </td>
        </tr>
      `;
    })
    .join('');

  if (mobileBox) {
    mobileBox.innerHTML = state.tickets
      .map((t) => {
        const itemsCount = (t.items || []).reduce((sum, it) => sum + Number(it.cantidad || 1), 0);
        const isUsd = String(t.moneda || 'USD').toUpperCase() === 'USD';
        const totalSubHtml = isUsd
          ? ''
          : `<span class="text-xs text-ink-muted tabular-nums">≈ ${fmtUsd(t.total_usd)}</span>`;
        return `
          <article class="p-4 space-y-3">
            <div class="flex items-start justify-between gap-2">
              <div class="min-w-0">
                <p class="font-bold text-sapphire text-base tabular-nums">${escapeHtml(t.codigo)}</p>
                <p class="text-xs text-ink-muted">${fmtDate(t.created_at)}</p>
              </div>
              <div class="text-right flex-shrink-0">
                <p class="font-bold text-sapphire text-base tabular-nums">${escapeHtml(t.total_formateado || fmtUsd(t.total_usd))}</p>
                ${totalSubHtml}
              </div>
            </div>
            <div class="flex flex-wrap items-center justify-between gap-2 text-xs">
              <div class="min-w-0">
                <p class="font-semibold text-ink text-sm">${escapeHtml(t.cliente)}</p>
                <p class="text-ink-muted tabular-nums">${escapeHtml(t.telefono_normalizado || t.telefono_raw)} · ${itemsCount} pieza(s)</p>
              </div>
              ${renderWaBadges(t)}
            </div>
            <div class="grid grid-cols-1 gap-2 pt-1">
              ${renderStatusSelect(t.codigo, t.estado, 'ticket', true)}
              <button
                type="button"
                data-open-ticket="${escapeHtml(t.codigo)}"
                class="w-full min-h-[44px] px-4 py-2 rounded-xl text-sm font-semibold bg-cobalt-soft text-sapphire hover:bg-sapphire hover:text-white transition-colors cursor-pointer"
              >
                Ver Detalle
              </button>
            </div>
          </article>
        `;
      })
      .join('');
  }
}

function openTicketDetailModal(codigo) {
  const t = state.tickets.find((x) => x.codigo === codigo);
  if (!t) return;
  $('modal-ticket-title').textContent = `Orden ${t.codigo}`;
  $('modal-ticket-sub').textContent = `${t.cliente} · ${fmtDate(t.created_at)}`;

  const itemsHtml = (t.items || [])
    .map(
      (it) => `
      <tr class="border-b border-porcelain-border">
        <td class="py-2 pr-3 font-medium text-ink">${escapeHtml(it.nombre)}</td>
        <td class="py-2 px-2 text-center tabular-nums">${Number(it.cantidad || 1)}</td>
        <td class="py-2 pl-3 text-right font-semibold tabular-nums">${fmtUsd(it.subtotal_usd)}</td>
      </tr>
    `
    )
    .join('');

  $('modal-ticket-body').innerHTML = `
    <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 bg-porcelain-soft p-4 rounded-xl border border-porcelain-border">
      <div><span class="text-xs text-ink-muted block">Cliente</span><strong class="text-sapphire">${escapeHtml(t.cliente)}</strong></div>
      <div><span class="text-xs text-ink-muted block">Teléfono</span><strong class="tabular-nums">${escapeHtml(t.telefono_normalizado || t.telefono_raw)}</strong></div>
      <div><span class="text-xs text-ink-muted block">Total</span><strong class="text-sapphire tabular-nums">${escapeHtml(t.total_formateado || fmtUsd(t.total_usd))}</strong></div>
      <div><span class="text-xs text-ink-muted block">Origen / Moneda</span><strong>${escapeHtml(formatOrigen(t.origen))} · ${escapeHtml(t.moneda)}</strong></div>
    </div>

    <div>
      <h4 class="text-xs font-semibold text-ink-muted mb-2">Piezas del pedido</h4>
      <table class="w-full text-xs">
        <thead><tr class="text-ink-muted border-b border-porcelain-border"><th class="text-left py-1.5">Producto</th><th class="text-center py-1.5">Cant.</th><th class="text-right py-1.5">Subtotal</th></tr></thead>
        <tbody>${itemsHtml || '<tr><td colspan="3" class="py-2 text-ink-muted">Sin ítems</td></tr>'}</tbody>
      </table>
    </div>

    <div class="space-y-2">
      <label for="ticket-notas-input" class="block text-xs font-semibold text-ink-muted">Notas internas administrativas</label>
      <textarea id="ticket-notas-input" rows="3" class="w-full rounded-xl border border-porcelain-border p-3 text-sm focus:border-cobalt focus:outline-none" placeholder="Añade notas internas sobre entrega, pago o seguimiento...">${escapeHtml(t.notas_admin || '')}</textarea>
    </div>
  `;

  $('modal-ticket-footer').innerHTML = `
    <div class="flex flex-wrap gap-2">
      <button type="button" id="btn-ticket-reenviar-wa" class="min-h-[44px] px-3.5 py-2 rounded-xl text-xs sm:text-sm font-semibold bg-cobalt-soft text-sapphire hover:bg-cobalt hover:text-white transition-colors cursor-pointer">
        Reenviar WhatsApp
      </button>
      <button type="button" id="btn-ticket-delete" class="min-h-[44px] px-3.5 py-2 rounded-xl text-xs sm:text-sm font-semibold bg-red-50 text-status-error hover:bg-status-error hover:text-white transition-colors cursor-pointer">
        Eliminar Orden
      </button>
    </div>
    <button type="button" id="btn-ticket-save-notes" class="btn-bronze-metallic min-h-[44px] px-4 py-2 rounded-xl text-xs sm:text-sm font-bold cursor-pointer">
      Guardar Notas
    </button>
  `;

  $('btn-ticket-save-notes').onclick = async () => {
    const notas_admin = $('ticket-notas-input').value;
    try {
      await apiFetch(`/api/admin/tickets/${encodeURIComponent(t.codigo)}`, {
        method: 'PATCH',
        body: JSON.stringify({ estado: t.estado, notas_admin }),
      });
      showToast('Notas de orden guardadas');
      await loadTickets();
      closeModal('modal-ticket');
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  $('btn-ticket-reenviar-wa').onclick = async () => {
    try {
      await apiFetch(`/api/admin/tickets/${encodeURIComponent(t.codigo)}/reenviar-wa`, { method: 'POST' });
      showToast(`WhatsApp re-encolado para ${t.codigo}`);
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  $('btn-ticket-delete').onclick = () => {
    askConfirm('Eliminar Orden', `¿Seguro que deseas eliminar permanentemente la orden ${t.codigo}?`, async () => {
      try {
        await apiFetch(`/api/admin/tickets/${encodeURIComponent(t.codigo)}`, { method: 'DELETE' });
        showToast(`Orden ${t.codigo} eliminada`);
        closeModal('modal-ticket');
        await loadTickets();
      } catch (err) {
        showToast(err.message, 'error');
      }
    });
  };

  openModal('modal-ticket');
}

function exportTicketsCsv() {
  if (!state.tickets.length) {
    showToast('No hay órdenes para exportar', 'info');
    return;
  }
  const headers = ['Codigo', 'Fecha', 'Cliente', 'Telefono', 'Moneda', 'Total_USD', 'Total_Formateado', 'Estado', 'Notas'];
  const rows = state.tickets.map((t) =>
    [
      t.codigo,
      t.created_at,
      t.cliente,
      t.telefono_normalizado || t.telefono_raw,
      t.moneda,
      t.total_usd,
      t.total_formateado,
      t.estado,
      (t.notas_admin || '').replace(/\r?\n/g, ' '),
    ]
      .map((cell) => `"${String(cell ?? '').replace(/"/g, '""')}"`)
      .join(',')
  );
  const csv = [headers.join(','), ...rows].join('\n');
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `vitralia-ordenes-${new Date().toISOString().slice(0, 10)}.csv`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
  showToast('CSV exportado correctamente');
}

// ==================== 3. ENCARGOS A MEDIDA ====================
async function loadEncargos() {
  const q = encodeURIComponent($('encargos-search')?.value.trim() || '');
  const estado = encodeURIComponent($('encargos-filter-estado')?.value || '');
  const data = await apiFetch(`/api/admin/encargos?estado=${estado}&q=${q}&limit=100`);
  state.encargos = data.encargos || [];
  renderEncargosTable();
}

function renderEncargosTable() {
  const tbody = $('encargos-tbody');
  const mobileBox = $('encargos-mobile-cards');
  if (!tbody) return;
  if (!state.encargos.length) {
    tbody.innerHTML = `<tr><td colspan="7" class="py-10 text-center text-sm text-ink-muted">No se encontraron encargos con los filtros actuales.</td></tr>`;
    if (mobileBox) {
      mobileBox.innerHTML = `<p class="py-10 px-4 text-center text-sm text-ink-muted">No se encontraron encargos con los filtros actuales.</p>`;
    }
    return;
  }

  tbody.innerHTML = state.encargos
    .map(
      (e) => `
      <tr class="hover:bg-porcelain/70 transition-colors">
        <td class="py-3 px-4">
          <p class="font-bold text-sapphire tabular-nums">${escapeHtml(e.codigo)}</p>
          <p class="text-xs text-ink-muted">${fmtDate(e.created_at)}</p>
        </td>
        <td class="py-3 px-4">
          <p class="font-semibold text-ink">${escapeHtml(e.cliente)}</p>
          <p class="text-xs text-ink-muted tabular-nums">${escapeHtml(e.telefono_normalizado || e.telefono_raw)}</p>
        </td>
        <td class="py-3 px-4">
          <p class="font-medium text-ink">${escapeHtml(e.tipo_proyecto)}</p>
          <p class="text-xs text-ink-muted">${escapeHtml(e.dimensiones || 'A coordinar')}</p>
        </td>
        <td class="py-3 px-4 text-xs text-ink-muted">${escapeHtml(e.ubicacion || '—')}</td>
        <td class="py-3 px-4">${renderWaBadges(e)}</td>
        <td class="py-3 px-4">${renderStatusSelect(e.codigo, e.estado, 'encargo', false)}</td>
        <td class="py-3 px-4 text-right whitespace-nowrap">
          <button
            type="button"
            data-open-encargo="${escapeHtml(e.codigo)}"
            class="min-h-[38px] px-3 py-1.5 rounded-lg text-xs font-semibold bg-cobalt-soft text-sapphire hover:bg-sapphire hover:text-white transition-colors cursor-pointer"
          >
            Ver Detalle
          </button>
        </td>
      </tr>
    `
    )
    .join('');

  if (mobileBox) {
    mobileBox.innerHTML = state.encargos
      .map(
        (e) => `
        <article class="p-4 space-y-3">
          <div class="flex items-start justify-between gap-2">
            <div class="min-w-0">
              <p class="font-bold text-sapphire text-base tabular-nums">${escapeHtml(e.codigo)}</p>
              <p class="text-xs text-ink-muted">${fmtDate(e.created_at)}</p>
            </div>
            ${renderWaBadges(e)}
          </div>
          <div class="space-y-1 text-xs">
            <p class="font-semibold text-ink text-sm">${escapeHtml(e.cliente)}</p>
            <p class="text-ink-muted tabular-nums">${escapeHtml(e.telefono_normalizado || e.telefono_raw)}</p>
            <p class="font-medium text-sapphire pt-1">${escapeHtml(e.tipo_proyecto)} · ${escapeHtml(e.dimensiones || 'A coordinar')}</p>
            ${e.ubicacion ? `<p class="text-ink-muted">Ubicación: ${escapeHtml(e.ubicacion)}</p>` : ''}
          </div>
          <div class="grid grid-cols-1 gap-2 pt-1">
            ${renderStatusSelect(e.codigo, e.estado, 'encargo', true)}
            <button
              type="button"
              data-open-encargo="${escapeHtml(e.codigo)}"
              class="w-full min-h-[44px] px-4 py-2 rounded-xl text-sm font-semibold bg-cobalt-soft text-sapphire hover:bg-sapphire hover:text-white transition-colors cursor-pointer"
            >
              Ver Detalle
            </button>
          </div>
        </article>
      `
      )
      .join('');
  }
}

function openEncargoDetailModal(codigo) {
  const e = state.encargos.find((x) => x.codigo === codigo);
  if (!e) return;
  $('modal-encargo-title').textContent = `Encargo ${e.codigo}`;
  $('modal-encargo-sub').textContent = `${e.cliente} · ${fmtDate(e.created_at)}`;

  $('modal-encargo-body').innerHTML = `
    <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 bg-porcelain-soft p-4 rounded-xl border border-porcelain-border">
      <div><span class="text-xs text-ink-muted block">Cliente</span><strong class="text-sapphire">${escapeHtml(e.cliente)}</strong></div>
      <div><span class="text-xs text-ink-muted block">Teléfono</span><strong class="tabular-nums">${escapeHtml(e.telefono_normalizado || e.telefono_raw)}</strong></div>
      <div><span class="text-xs text-ink-muted block">Tipo de proyecto</span><strong>${escapeHtml(e.tipo_proyecto)}</strong></div>
      <div><span class="text-xs text-ink-muted block">Ubicación</span><strong>${escapeHtml(e.ubicacion || 'No especificada')}</strong></div>
      <div class="sm:col-span-2"><span class="text-xs text-ink-muted block">Dimensiones</span><strong>${escapeHtml(e.dimensiones || 'A coordinar')}</strong></div>
    </div>

    <div class="bg-white rounded-xl border border-porcelain-border p-4">
      <p class="text-xs font-semibold text-ink-muted mb-1">Mensaje del cliente</p>
      <p class="text-sm text-ink whitespace-pre-line">${escapeHtml(e.mensaje || '')}</p>
    </div>

    <div class="space-y-2">
      <label for="encargo-notas-input" class="block text-xs font-semibold text-ink-muted">Notas internas del taller</label>
      <textarea id="encargo-notas-input" rows="3" class="w-full rounded-xl border border-porcelain-border p-3 text-sm focus:border-cobalt focus:outline-none" placeholder="Presupuesto estimado, materiales o fecha de visita...">${escapeHtml(e.notas_admin || '')}</textarea>
    </div>
  `;

  $('modal-encargo-footer').innerHTML = `
    <div class="flex flex-wrap gap-2">
      <button type="button" id="btn-encargo-reenviar-wa" class="min-h-[44px] px-3.5 py-2 rounded-xl text-xs sm:text-sm font-semibold bg-cobalt-soft text-sapphire hover:bg-cobalt hover:text-white transition-colors cursor-pointer">
        Reenviar WhatsApp
      </button>
      <button type="button" id="btn-encargo-delete" class="min-h-[44px] px-3.5 py-2 rounded-xl text-xs sm:text-sm font-semibold bg-red-50 text-status-error hover:bg-status-error hover:text-white transition-colors cursor-pointer">
        Eliminar Encargo
      </button>
    </div>
    <button type="button" id="btn-encargo-save-notes" class="btn-bronze-metallic min-h-[44px] px-4 py-2 rounded-xl text-xs sm:text-sm font-bold cursor-pointer">
      Guardar Notas
    </button>
  `;

  $('btn-encargo-save-notes').onclick = async () => {
    const notas_admin = $('encargo-notas-input').value;
    try {
      await apiFetch(`/api/admin/encargos/${encodeURIComponent(e.codigo)}`, {
        method: 'PATCH',
        body: JSON.stringify({ estado: e.estado, notas_admin }),
      });
      showToast('Notas de encargo guardadas');
      await loadEncargos();
      closeModal('modal-encargo');
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  $('btn-encargo-reenviar-wa').onclick = async () => {
    try {
      await apiFetch(`/api/admin/encargos/${encodeURIComponent(e.codigo)}/reenviar-wa`, { method: 'POST' });
      showToast(`WhatsApp re-encolado para ${e.codigo}`);
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  $('btn-encargo-delete').onclick = () => {
    askConfirm('Eliminar Encargo', `¿Seguro que deseas eliminar permanentemente el encargo ${e.codigo}?`, async () => {
      try {
        await apiFetch(`/api/admin/encargos/${encodeURIComponent(e.codigo)}`, { method: 'DELETE' });
        showToast(`Encargo ${e.codigo} eliminado`);
        closeModal('modal-encargo');
        await loadEncargos();
      } catch (err) {
        showToast(err.message, 'error');
      }
    });
  };

  openModal('modal-encargo');
}

// ==================== 4. CATÁLOGO DE PRODUCTOS ====================
async function loadProductos() {
  const q = encodeURIComponent($('productos-search')?.value.trim() || '');
  const cat = encodeURIComponent($('productos-filter-cat')?.value || '');
  const disp = encodeURIComponent($('productos-filter-disp')?.value || '');
  const data = await apiFetch(`/api/admin/productos?categoria=${cat}&disponible=${disp}&q=${q}`);
  state.productos = data.productos || [];
  renderProductosGrid();
}

function renderProductosGrid() {
  const grid = $('productos-grid');
  if (!grid) return;

  if (!state.productos.length) {
    grid.innerHTML = `<div class="col-span-full bg-white rounded-2xl border border-porcelain-border p-10 text-center text-sm text-ink-muted">No se encontraron productos en el catálogo.</div>`;
    return;
  }

  grid.innerHTML = state.productos
    .map((p) => {
      const disp = Boolean(p.disponible);
      const dest = Boolean(p.destacado);
      const cupVal = Math.round(Number(p.precio_usd || 0) * state.tasaCup);
      const imgHtml = p.imagen
        ? `<img src="${escapeHtml(p.imagen)}" alt="${escapeHtml(p.nombre)}" class="h-full w-full object-contain" loading="lazy" />`
        : `<div class="h-full w-full flex items-center justify-center text-xs text-ink-muted">Sin foto</div>`;
      return `
        <article class="bg-white rounded-2xl border border-porcelain-border shadow-xs overflow-hidden flex flex-col">
          <div class="relative h-48 w-full bg-porcelain-soft p-2 overflow-hidden flex items-center justify-center">
            ${imgHtml}
            <div class="absolute top-2.5 left-2.5 flex flex-wrap gap-1.5">
              <span class="px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-sapphire/90 text-white">${escapeHtml(p.categoria)}</span>
              ${dest ? `<span class="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-gold text-sapphire">${STAR_SVG}<span>Destacado</span></span>` : ''}
            </div>
            <span class="absolute top-2.5 right-2.5 px-2.5 py-0.5 rounded-full text-[11px] font-bold ${disp ? 'bg-teal-600 text-white' : 'bg-red-600 text-white'}">
              ${disp ? 'Disponible' : 'Vendido'}
            </span>
          </div>
          <div class="p-4 flex-1 flex flex-col justify-between gap-3">
            <div>
              <h4 class="font-bold text-sapphire text-base leading-snug">${escapeHtml(p.nombre)}</h4>
              <p class="text-xs text-ink-muted mt-0.5">${escapeHtml(p.subcategoria || p.tecnica || 'Pieza artesanal Vitralia')}</p>
              <div class="mt-2.5 flex items-baseline justify-between gap-2">
                <span class="text-lg font-bold text-sapphire tabular-nums">${fmtUsd(p.precio_usd)}</span>
                <span class="text-xs text-ink-muted tabular-nums">${fmtCup(cupVal)}</span>
              </div>
              <p class="text-xs text-ink-muted mt-1 tabular-nums">Stock: <strong>${Number(p.stock ?? 1)}</strong>${p.dimensiones ? ` · ${escapeHtml(p.dimensiones)}` : ''}</p>
            </div>
            <div class="pt-3 border-t border-porcelain-border flex flex-wrap items-center justify-between gap-2">
              <button
                type="button"
                data-toggle-prod="${p.id}"
                data-next-disp="${disp ? '0' : '1'}"
                class="min-h-[44px] sm:min-h-[38px] px-3 py-1.5 rounded-lg text-xs font-semibold border transition-colors cursor-pointer ${disp ? 'border-amber-300 bg-amber-50 text-amber-800 hover:bg-amber-100' : 'border-teal-300 bg-teal-50 text-status-success hover:bg-teal-100'}"
              >
                ${disp ? 'Marcar Vendido' : 'Marcar Disponible'}
              </button>
              <div class="flex items-center gap-1.5">
                <button
                  type="button"
                  data-edit-prod="${p.id}"
                  class="min-h-[44px] sm:min-h-[38px] px-3 py-1.5 rounded-lg text-xs font-semibold bg-cobalt-soft text-sapphire hover:bg-sapphire hover:text-white transition-colors cursor-pointer"
                >
                  Editar
                </button>
                <button
                  type="button"
                  data-delete-prod="${p.id}"
                  class="min-h-[44px] sm:min-h-[38px] px-3 py-1.5 rounded-lg text-xs font-semibold bg-red-50 text-status-error hover:bg-status-error hover:text-white transition-colors cursor-pointer"
                >
                  Eliminar
                </button>
              </div>
            </div>
          </div>
        </article>
      `;
    })
    .join('');
}

function updateImagePreview(inputId, imgId, emptyId) {
  const url = $(inputId)?.value.trim() || '';
  const img = $(imgId);
  const empty = $(emptyId);
  if (!img || !empty) return;
  if (url) {
    img.src = url;
    img.classList.remove('hidden');
    empty.classList.add('hidden');
  } else {
    img.src = '';
    img.classList.add('hidden');
    empty.classList.remove('hidden');
  }
}

function resetImageUploadSlot(slot) {
  const statusEl = $(`prod-upload-status-${slot}`);
  const metaEl = $(`prod-upload-meta-${slot}`);
  const fileEl = $(`prod-file-${slot}`);
  const aspectEl = $(`prod-aspect-${slot}`);
  const btnEl = $(`prod-upload-btn-${slot}`);
  if (statusEl) statusEl.classList.add('hidden');
  if (metaEl) {
    metaEl.textContent = '';
    metaEl.classList.add('hidden');
  }
  if (fileEl) fileEl.value = '';
  if (aspectEl) aspectEl.value = 'auto';
  if (btnEl) btnEl.disabled = false;
}

async function handleImageUpload(slot, file) {
  if (!file) return;
  const inputId = slot === '1' ? 'prod-imagen' : 'prod-imagen-sec';
  const imgId = `prod-preview-${slot}`;
  const emptyId = `prod-preview-${slot}-empty`;
  const aspectEl = $(`prod-aspect-${slot}`);
  const statusEl = $(`prod-upload-status-${slot}`);
  const metaEl = $(`prod-upload-meta-${slot}`);
  const btnEl = $(`prod-upload-btn-${slot}`);

  const aspectMode = aspectEl?.value || 'auto';
  const formData = new FormData();
  formData.append('file', file);
  formData.append('aspect_mode', aspectMode);

  if (btnEl) btnEl.disabled = true;
  if (metaEl) metaEl.classList.add('hidden');
  if (statusEl) {
    statusEl.textContent = 'Optimizando a WebP...';
    statusEl.classList.remove('hidden');
  }

  try {
    const res = await apiFetch('/api/admin/upload-image', {
      method: 'POST',
      body: formData,
    });
    if (!res || !res.url) {
      throw new Error('No se recibió la URL de la imagen optimizada');
    }

    const inputEl = $(inputId);
    if (inputEl) inputEl.value = res.url;
    updateImagePreview(inputId, imgId, emptyId);

    if (metaEl) {
      const savings = Number(res.savings_pct || 0);
      const savingsPart = savings > 0 ? ` (-${Math.round(savings)}%)` : '';
      metaEl.textContent = `WebP ${res.width}×${res.height} · ${res.size_kb} KB${savingsPart}`;
      metaEl.classList.remove('hidden');
    }
    showToast(`Imagen optimizada a WebP (${res.size_kb} KB)`);
  } catch (err) {
    showToast(err.message || 'Error al subir y optimizar la imagen', 'error');
  } finally {
    if (statusEl) statusEl.classList.add('hidden');
    if (btnEl) btnEl.disabled = false;
  }
}

function openProductoModal(prod = null) {
  $('modal-producto-title').textContent = prod ? `Editar Producto #${prod.id}` : 'Nuevo Producto';
  $('prod-id').value = prod ? String(prod.id) : '';
  $('prod-nombre').value = prod?.nombre || '';
  $('prod-categoria').value = prod?.categoria || 'Lámparas';
  $('prod-subcategoria').value = prod?.subcategoria || '';
  $('prod-precio').value = prod ? String(prod.precio_usd ?? 0) : '';
  $('prod-stock').value = prod ? String(prod.stock ?? 1) : '1';
  $('prod-dimensiones').value = prod?.dimensiones || '';
  $('prod-tecnica').value = prod?.tecnica || '';
  $('prod-descripcion').value = prod?.descripcion || '';
  $('prod-imagen').value = prod?.imagen || '';
  $('prod-imagen-sec').value = prod?.imagen_secundaria || '';
  $('prod-disponible').checked = prod ? Boolean(prod.disponible) : true;
  $('prod-destacado').checked = prod ? Boolean(prod.destacado) : false;

  resetImageUploadSlot('1');
  resetImageUploadSlot('2');
  updateImagePreview('prod-imagen', 'prod-preview-1', 'prod-preview-1-empty');
  updateImagePreview('prod-imagen-sec', 'prod-preview-2', 'prod-preview-2-empty');
  openModal('modal-producto');
}

async function handleSaveProducto(e) {
  e.preventDefault();
  const id = $('prod-id').value.trim();
  const payload = {
    nombre: $('prod-nombre').value.trim(),
    categoria: $('prod-categoria').value,
    subcategoria: $('prod-subcategoria').value.trim(),
    precio_usd: Number($('prod-precio').value || 0),
    stock: Number($('prod-stock').value || 0),
    dimensiones: $('prod-dimensiones').value.trim(),
    tecnica: $('prod-tecnica').value.trim(),
    descripcion: $('prod-descripcion').value.trim(),
    imagen: $('prod-imagen').value.trim(),
    imagen_secundaria: $('prod-imagen-sec').value.trim(),
    disponible: $('prod-disponible').checked,
    destacado: $('prod-destacado').checked,
  };

  const btn = $('btn-save-producto');
  btn.disabled = true;
  try {
    if (id) {
      await apiFetch(`/api/admin/productos/${encodeURIComponent(id)}`, {
        method: 'PUT',
        body: JSON.stringify(payload),
      });
      showToast('Producto actualizado correctamente');
    } else {
      await apiFetch('/api/admin/productos', {
        method: 'POST',
        body: JSON.stringify(payload),
      });
      showToast('Producto creado correctamente');
    }
    closeModal('modal-producto');
    await loadProductos();
  } catch (err) {
    showToast(err.message, 'error');
  } finally {
    btn.disabled = false;
  }
}

// ==================== 5. TENDENCIAS Y TELEMETRÍA ====================
async function loadTendencias() {
  const days = $('trending-days')?.value || '30';
  const eventType = encodeURIComponent($('telemetry-filter-type')?.value || '');
  const [trendData, telData, auditData] = await Promise.all([
    apiFetch(`/api/admin/analytics/trending?days=${days}`),
    apiFetch(`/api/admin/telemetry/events?limit=80&event_type=${eventType}`),
    apiFetch('/api/admin/audit?limit=80'),
  ]);
  renderTrendingList(trendData.trending || []);
  renderTelemetryTable(telData.events || []);
  renderAuditTable(auditData.logs || []);
}

function renderTrendingList(items) {
  const box = $('trending-list');
  if (!box) return;
  if (!items.length) {
    box.innerHTML = `<p class="text-sm text-ink-muted py-6 text-center">Sin datos suficientes de tendencia todavía.</p>`;
    return;
  }
  const maxScore = Math.max(1, ...items.map((x) => Number(x.trend_score || 0)));

  box.innerHTML = items
    .slice(0, 12)
    .map((item, i) => {
      const score = Number(item.trend_score || 0);
      const pct = score <= 0 ? 0 : Math.min(100, Math.round((score / maxScore) * 100));
      return `
        <div class="rounded-xl border border-porcelain-border p-3.5 bg-porcelain/40 flex flex-col sm:flex-row sm:items-center gap-3">
          <div class="flex items-center gap-3 min-w-0 sm:w-64 flex-shrink-0">
            <span class="h-7 w-7 rounded-lg bg-sapphire text-gold-champagne text-xs font-bold flex items-center justify-center flex-shrink-0 tabular-nums">#${i + 1}</span>
            <div class="min-w-0">
              <p class="font-bold text-sm text-sapphire truncate">${escapeHtml(item.nombre)}</p>
              <p class="text-xs text-ink-muted">${escapeHtml(item.categoria)} · ${fmtUsd(item.precio_usd)}</p>
            </div>
          </div>
          <div class="flex-1 min-w-0">
            <div class="flex items-center justify-between text-xs text-ink-muted mb-1">
              <span class="font-semibold text-sapphire tabular-nums">Score: ${score.toFixed(1)}</span>
              <span class="tabular-nums">Conv: ${Number(item.conversion_pct || 0).toFixed(1)}%</span>
            </div>
            <div class="h-2.5 w-full rounded-full bg-porcelain-soft overflow-hidden border border-porcelain-border">
              <div style="width:${pct}%" class="h-full rounded-full bg-bronze-metallic"></div>
            </div>
          </div>
          <div class="grid grid-cols-4 gap-2 sm:w-72 text-right text-xs text-ink-muted tabular-nums flex-shrink-0">
            <span><strong class="text-sapphire">${item.unidades_vendidas || 0}</strong> vend.</span>
            <span><strong class="text-sapphire">${fmtUsd(item.ingresos_usd)}</strong></span>
            <span><strong>${item.vistas || 0}</strong> vistas</span>
            <span><strong>${item.carritos || 0}</strong> carr.</span>
          </div>
        </div>
      `;
    })
    .join('');
}

function renderTelemetryTable(events) {
  const tbody = $('telemetry-tbody');
  if (!tbody) return;
  if (!events.length) {
    tbody.innerHTML = `<tr><td colspan="4" class="py-8 text-center text-ink-muted">No hay eventos de telemetría registrados.</td></tr>`;
    return;
  }
  tbody.innerHTML = events
    .map(
      (ev) => `
      <tr class="hover:bg-porcelain/60">
        <td class="py-2.5 px-3"><span class="px-2 py-0.5 rounded-md font-semibold bg-cobalt-soft text-sapphire">${escapeHtml(formatEventType(ev.event_type))}</span></td>
        <td class="py-2.5 px-3 text-ink">${escapeHtml(ev.path || '/')}${ev.producto_id ? ` <span class="text-ink-muted">(#${ev.producto_id})</span>` : ''}</td>
        <td class="py-2.5 px-3 font-mono text-[11px] text-ink-muted">${escapeHtml(String(ev.session_id || '').slice(0, 12))}</td>
        <td class="py-2.5 px-3 text-ink-muted whitespace-nowrap">${fmtDate(ev.created_at)}</td>
      </tr>
    `
    )
    .join('');
}

function renderAuditTable(logs) {
  const tbody = $('audit-tbody');
  if (!tbody) return;
  if (!logs.length) {
    tbody.innerHTML = `<tr><td colspan="4" class="py-8 text-center text-ink-muted">Sin registros de auditoría todavía.</td></tr>`;
    return;
  }
  tbody.innerHTML = logs
    .map(
      (log) => `
      <tr class="hover:bg-porcelain/60">
        <td class="py-2.5 px-3 font-semibold text-sapphire">${escapeHtml(log.actor)}</td>
        <td class="py-2.5 px-3 text-ink">${escapeHtml(log.action)}</td>
        <td class="py-2.5 px-3 text-ink-muted">${escapeHtml(log.entity_type)} #${escapeHtml(log.entity_id)}</td>
        <td class="py-2.5 px-3 text-ink-muted whitespace-nowrap">${fmtDate(log.created_at)}</td>
      </tr>
    `
    )
    .join('');
}

// ==================== 6. USUARIOS Y CLIENTES ====================
async function loadUsuariosYClientes() {
  const q = encodeURIComponent($('clients-search')?.value.trim() || '');
  const [usersData, clientsData] = await Promise.all([
    apiFetch('/api/admin/users'),
    apiFetch(`/api/admin/clientes?q=${q}`),
  ]);
  state.users = usersData.users || [];
  state.clients = clientsData.clientes || [];
  renderUsersTable();
  renderClientsTable();
}

function renderUsersTable() {
  const tbody = $('users-tbody');
  const mobileBox = $('users-mobile-cards');
  if (!tbody) return;
  if (!state.users.length) {
    tbody.innerHTML = `<tr><td colspan="6" class="py-8 text-center text-sm text-ink-muted">No hay usuarios registrados.</td></tr>`;
    if (mobileBox) {
      mobileBox.innerHTML = `<p class="py-8 px-4 text-center text-sm text-ink-muted">No hay usuarios registrados.</p>`;
    }
    return;
  }
  tbody.innerHTML = state.users
    .map((u) => {
      const activo = Boolean(u.activo);
      return `
        <tr class="hover:bg-porcelain/70">
          <td class="py-3 px-4 font-bold text-sapphire">${escapeHtml(u.username)}</td>
          <td class="py-3 px-4">
            <p class="font-semibold text-ink">${escapeHtml(u.nombre)}</p>
            <p class="text-xs text-ink-muted">${escapeHtml(u.email || '—')}</p>
          </td>
          <td class="py-3 px-4">
            <span class="px-2.5 py-0.5 rounded-full text-xs font-semibold uppercase tracking-wider ${u.rol === 'owner' ? 'bg-gold/25 text-gold-dark' : u.rol === 'admin' ? 'bg-cobalt-soft text-sapphire' : 'bg-porcelain-soft text-ink-muted'}">
              ${escapeHtml(u.rol)}
            </span>
          </td>
          <td class="py-3 px-4">
            <span class="px-2.5 py-0.5 rounded-full text-xs font-semibold ${activo ? 'bg-teal-50 text-status-success' : 'bg-red-50 text-status-error'}">
              ${activo ? 'Activo' : 'Inactivo'}
            </span>
          </td>
          <td class="py-3 px-4 text-xs text-ink-muted whitespace-nowrap">${fmtDate(u.last_login_at)}</td>
          <td class="py-3 px-4 text-right whitespace-nowrap space-x-1">
            <button type="button" data-toggle-user="${u.id}" data-next-activo="${activo ? '0' : '1'}" class="min-h-[38px] px-2.5 py-1.5 rounded-lg text-xs font-semibold bg-porcelain-soft text-sapphire hover:bg-cobalt-soft transition-colors cursor-pointer">
              ${activo ? 'Desactivar' : 'Activar'}
            </button>
            <button type="button" data-edit-user="${u.id}" class="min-h-[38px] px-2.5 py-1.5 rounded-lg text-xs font-semibold bg-cobalt-soft text-sapphire hover:bg-sapphire hover:text-white transition-colors cursor-pointer">
              Editar
            </button>
            <button type="button" data-delete-user="${u.id}" class="min-h-[38px] px-2.5 py-1.5 rounded-lg text-xs font-semibold bg-red-50 text-status-error hover:bg-status-error hover:text-white transition-colors cursor-pointer">
              Eliminar
            </button>
          </td>
        </tr>
      `;
    })
    .join('');

  if (mobileBox) {
    mobileBox.innerHTML = state.users
      .map((u) => {
        const activo = Boolean(u.activo);
        return `
          <article class="p-4 space-y-3">
            <div class="flex items-start justify-between gap-2">
              <div class="min-w-0">
                <p class="font-bold text-sapphire text-base">@${escapeHtml(u.username)}</p>
                <p class="font-semibold text-sm text-ink">${escapeHtml(u.nombre)}</p>
                <p class="text-xs text-ink-muted truncate">${escapeHtml(u.email || '—')}</p>
              </div>
              <div class="flex flex-col items-end gap-1 flex-shrink-0">
                <span class="px-2.5 py-0.5 rounded-full text-xs font-semibold uppercase tracking-wider ${u.rol === 'owner' ? 'bg-gold/25 text-gold-dark' : u.rol === 'admin' ? 'bg-cobalt-soft text-sapphire' : 'bg-porcelain-soft text-ink-muted'}">
                  ${escapeHtml(u.rol)}
                </span>
                <span class="px-2.5 py-0.5 rounded-full text-xs font-semibold ${activo ? 'bg-teal-50 text-status-success' : 'bg-red-50 text-status-error'}">
                  ${activo ? 'Activo' : 'Inactivo'}
                </span>
              </div>
            </div>
            <p class="text-xs text-ink-muted">Último acceso: ${fmtDate(u.last_login_at)}</p>
            <div class="grid grid-cols-3 gap-2 pt-1">
              <button type="button" data-toggle-user="${u.id}" data-next-activo="${activo ? '0' : '1'}" class="min-h-[44px] px-2 py-2 rounded-xl text-xs font-semibold bg-porcelain-soft text-sapphire hover:bg-cobalt-soft transition-colors cursor-pointer">
                ${activo ? 'Desactivar' : 'Activar'}
              </button>
              <button type="button" data-edit-user="${u.id}" class="min-h-[44px] px-2 py-2 rounded-xl text-xs font-semibold bg-cobalt-soft text-sapphire hover:bg-sapphire hover:text-white transition-colors cursor-pointer">
                Editar
              </button>
              <button type="button" data-delete-user="${u.id}" class="min-h-[44px] px-2 py-2 rounded-xl text-xs font-semibold bg-red-50 text-status-error hover:bg-status-error hover:text-white transition-colors cursor-pointer">
                Eliminar
              </button>
            </div>
          </article>
        `;
      })
      .join('');
  }
}

function renderClientsTable() {
  const tbody = $('clients-tbody');
  const mobileBox = $('clients-mobile-cards');
  if (!tbody) return;
  if (!state.clients.length) {
    tbody.innerHTML = `<tr><td colspan="6" class="py-8 text-center text-sm text-ink-muted">No se encontraron clientes en el directorio.</td></tr>`;
    if (mobileBox) {
      mobileBox.innerHTML = `<p class="py-8 px-4 text-center text-sm text-ink-muted">No se encontraron clientes en el directorio.</p>`;
    }
    return;
  }
  tbody.innerHTML = state.clients
    .map(
      (c) => `
      <tr class="hover:bg-porcelain/70">
        <td class="py-3 px-4 font-semibold text-sapphire">${escapeHtml(c.nombre)}</td>
        <td class="py-3 px-4 text-xs text-ink-muted tabular-nums">${escapeHtml(c.telefono_normalizado)}</td>
        <td class="py-3 px-4 font-semibold tabular-nums">${Number(c.total_tickets || 0)}</td>
        <td class="py-3 px-4 font-semibold tabular-nums">${Number(c.total_encargos || 0)}</td>
        <td class="py-3 px-4 font-bold text-sapphire tabular-nums">${fmtUsd(c.total_gastado_usd)}</td>
        <td class="py-3 px-4 text-xs text-ink-muted whitespace-nowrap">${fmtDate(c.ultima_actividad)}</td>
      </tr>
    `
    )
    .join('');

  if (mobileBox) {
    mobileBox.innerHTML = state.clients
      .map(
        (c) => `
        <article class="p-4 space-y-2">
          <div class="flex items-start justify-between gap-2">
            <div class="min-w-0">
              <p class="font-bold text-sapphire text-sm">${escapeHtml(c.nombre)}</p>
              <p class="text-xs text-ink-muted tabular-nums">${escapeHtml(c.telefono_normalizado)}</p>
            </div>
            <p class="font-bold text-sapphire text-base tabular-nums flex-shrink-0">${fmtUsd(c.total_gastado_usd)}</p>
          </div>
          <div class="flex flex-wrap items-center justify-between gap-2 text-xs text-ink-muted pt-1">
            <span class="tabular-nums"><strong class="text-ink">${Number(c.total_tickets || 0)}</strong> órdenes · <strong class="text-ink">${Number(c.total_encargos || 0)}</strong> encargos</span>
            <span>${fmtDate(c.ultima_actividad)}</span>
          </div>
        </article>
      `
      )
      .join('');
  }
}

function openUserModal(user = null) {
  $('modal-user-title').textContent = user ? `Editar Usuario @${user.username}` : 'Nuevo Usuario';
  $('usr-id').value = user ? String(user.id) : '';
  $('usr-username').value = user?.username || '';
  $('usr-username').disabled = Boolean(user);
  $('usr-nombre').value = user?.nombre || '';
  $('usr-email').value = user?.email || '';
  $('usr-rol').value = user?.rol || 'operador';
  $('usr-activo').checked = user ? Boolean(user.activo) : true;
  $('usr-password').value = '';
  $('usr-password').required = !user;
  $('usr-password-hint').textContent = user ? '(dejar vacío para mantener actual)' : '(mínimo 6 caracteres)';
  openModal('modal-user');
}

async function handleSaveUser(e) {
  e.preventDefault();
  const id = $('usr-id').value.trim();
  const password = $('usr-password').value;
  const btn = $('btn-save-user');
  btn.disabled = true;
  try {
    if (id) {
      const payload = {
        nombre: $('usr-nombre').value.trim(),
        email: $('usr-email').value.trim(),
        rol: $('usr-rol').value,
        activo: $('usr-activo').checked,
      };
      if (password) payload.password = password;
      await apiFetch(`/api/admin/users/${encodeURIComponent(id)}`, {
        method: 'PATCH',
        body: JSON.stringify(payload),
      });
      showToast('Usuario actualizado');
    } else {
      await apiFetch('/api/admin/users', {
        method: 'POST',
        body: JSON.stringify({
          username: $('usr-username').value.trim(),
          nombre: $('usr-nombre').value.trim(),
          email: $('usr-email').value.trim(),
          rol: $('usr-rol').value,
          activo: $('usr-activo').checked,
          password,
        }),
      });
      showToast('Usuario creado correctamente');
    }
    closeModal('modal-user');
    await loadUsuariosYClientes();
  } catch (err) {
    showToast(err.message, 'error');
  } finally {
    btn.disabled = false;
  }
}

// ==================== 7. CONFIGURACIÓN ====================
async function loadConfig() {
  const cfg = await apiFetch('/api/admin/config');
  state.tasaCup = Number(cfg.tasa_cup || 350);
  $('cfg-tasa-cup').value = String(cfg.tasa_cup ?? 350);
  $('cfg-seller-phone').value = cfg.seller_phone || 'No configurado';
  $('cfg-horario').value = cfg.horario_taller || '';
  $('cfg-aviso').value = cfg.aviso_banner || '';

  let apiHealthOk = true;
  let apiDetail = 'Operativa';
  try {
    const h = await fetch(`${state.apiBase}/api/health`);
    apiHealthOk = h.ok;
    apiDetail = h.ok ? `HTTP ${h.status} · FastAPI activa` : `HTTP ${h.status}`;
  } catch {
    apiHealthOk = false;
    apiDetail = 'No responde /api/health';
  }

  let wa = state.waHealth;
  if (!wa) {
    try {
      const ov = await apiFetch('/api/admin/analytics/overview?days=7');
      wa = ov.wa_health;
      state.waHealth = wa;
      updateHeaderWaPill(wa);
    } catch {
      wa = { connected: false, detail: 'No disponible' };
    }
  }

  const box = $('config-health-cards');
  if (box) {
    const waOk = Boolean(wa?.connected);
    const waDetailText = formatWaDetail(wa?.detail);
    box.innerHTML = `
      <div class="rounded-xl p-4 border ${apiHealthOk ? 'bg-teal-50/70 border-teal-200' : 'bg-red-50 border-red-200'}">
        <div class="flex items-center justify-between">
          <span class="text-xs font-bold text-sapphire">Backend FastAPI</span>
          <span class="px-2 py-0.5 rounded-full text-[11px] font-bold ${apiHealthOk ? 'bg-status-success text-white' : 'bg-status-error text-white'}">${apiHealthOk ? 'OK' : 'Error'}</span>
        </div>
        <p class="text-xs text-ink-muted mt-1.5">${escapeHtml(apiDetail)}</p>
        <p class="text-xs font-mono text-ink-muted mt-1 truncate">${escapeHtml(state.apiBase || window.location.origin)}</p>
      </div>
      <div class="rounded-xl p-4 border ${waOk ? 'bg-teal-50/70 border-teal-200' : 'bg-amber-50 border-amber-200'}">
        <div class="flex items-center justify-between">
          <span class="text-xs font-bold text-sapphire">WhatsApp Baileys</span>
          <span class="px-2 py-0.5 rounded-full text-[11px] font-bold ${waOk ? 'bg-status-success text-white' : 'bg-amber-600 text-white'}">${waOk ? 'Conectado' : 'Sin enlace'}</span>
        </div>
        <p class="text-xs text-ink-muted mt-1.5">${escapeHtml(waDetailText)}</p>
      </div>
    `;
  }
}

async function handleSaveConfig(e) {
  e.preventDefault();
  const btn = $('btn-save-config');
  btn.disabled = true;
  try {
    const payload = {
      tasa_cup: Number($('cfg-tasa-cup').value || 350),
      horario_taller: $('cfg-horario').value.trim(),
      aviso_banner: $('cfg-aviso').value.trim(),
    };
    const res = await apiFetch('/api/admin/config', {
      method: 'PATCH',
      body: JSON.stringify(payload),
    });
    state.tasaCup = Number(res.tasa_cup || payload.tasa_cup);
    showToast(`Configuración guardada (1 USD = ${state.tasaCup} CUP)`);
  } catch (err) {
    showToast(err.message, 'error');
  } finally {
    btn.disabled = false;
  }
}

// ==================== EVENT LISTENERS ====================
function bindEvents() {
  // Login tabs
  document.querySelectorAll('.login-tab-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const tab = btn.getAttribute('data-login-tab');
      document.querySelectorAll('.login-tab-btn').forEach((b) => {
        const active = b.getAttribute('data-login-tab') === tab;
        b.setAttribute('aria-selected', String(active));
        b.className = active
          ? 'login-tab-btn min-h-[44px] py-3 px-4 text-xs sm:text-sm font-semibold text-sapphire bg-white border-b-2 border-gold transition-colors cursor-pointer'
          : 'login-tab-btn min-h-[44px] py-3 px-4 text-xs sm:text-sm font-medium text-ink-muted hover:text-sapphire border-b-2 border-transparent transition-colors cursor-pointer';
      });
      $('login-credentials-form').classList.toggle('hidden', tab !== 'credentials');
      $('login-apikey-form').classList.toggle('hidden', tab !== 'apikey');
      $('login-error').classList.add('hidden');
    });
  });

  // Login forms
  $('login-credentials-form')?.addEventListener('submit', (e) => {
    e.preventDefault();
    handleLoginSubmit(
      {
        username: $('login-username').value.trim(),
        password: $('login-password').value,
      },
      $('btn-login-credentials')
    );
  });

  $('login-apikey-form')?.addEventListener('submit', (e) => {
    e.preventDefault();
    handleLoginSubmit(
      { admin_key: $('login-admin-key').value.trim() },
      $('btn-login-apikey')
    );
  });

  $('btn-quick-login')?.addEventListener('click', (e) => {
    handleQuickLogin(e.currentTarget);
  });

  // Logout & mobile sidebar
  $('btn-logout')?.addEventListener('click', handleLogout);
  $('mobile-menu-btn')?.addEventListener('click', openMobileSidebar);
  $('btn-close-sidebar')?.addEventListener('click', closeMobileSidebar);
  $('sidebar-backdrop')?.addEventListener('click', closeMobileSidebar);

  // Sidebar navigation
  document.querySelectorAll('.nav-item').forEach((btn) => {
    btn.addEventListener('click', () => {
      const target = btn.getAttribute('data-nav');
      if (target) switchSection(target);
    });
  });

  // Global refresh
  $('btn-global-refresh')?.addEventListener('click', () => {
    loadSectionData(state.activeSection);
  });

  // Overview period selector
  document.querySelectorAll('.overview-period-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.overviewDays = Number(btn.getAttribute('data-overview-days') || 30);
      document.querySelectorAll('.overview-period-btn').forEach((b) => {
        const active = Number(b.getAttribute('data-overview-days')) === state.overviewDays;
        b.className = active
          ? 'overview-period-btn min-h-[44px] sm:min-h-[36px] px-3.5 py-1.5 rounded-lg text-xs font-semibold bg-sapphire text-white shadow-xs transition-colors cursor-pointer'
          : 'overview-period-btn min-h-[44px] sm:min-h-[36px] px-3.5 py-1.5 rounded-lg text-xs font-semibold text-ink-muted hover:text-sapphire transition-colors cursor-pointer';
      });
      loadOverview();
    });
  });

  // Re-render responsive SVG charts when crossing mobile/desktop breakpoint
  window.addEventListener(
    'resize',
    debounce(() => {
      const nowMobile = window.innerWidth < 640;
      if (nowMobile !== state.isMobileViewport) {
        state.isMobileViewport = nowMobile;
        if (state.activeSection === 'overview' && state.lastOverviewData) {
          renderSalesChartSvg(state.lastOverviewData.sales_series || []);
          renderStatusChartSvg(state.lastOverviewData.status_breakdown || {});
          renderFunnelSvg(state.lastOverviewData.funnel || {});
        }
      }
    }, 180)
  );

  // Tickets filters & export
  $('tickets-search')?.addEventListener('input', debounce(loadTickets));
  $('tickets-filter-estado')?.addEventListener('change', loadTickets);
  $('tickets-filter-moneda')?.addEventListener('change', loadTickets);
  $('btn-export-tickets-csv')?.addEventListener('click', exportTicketsCsv);

  // Encargos filters
  $('encargos-search')?.addEventListener('input', debounce(loadEncargos));
  $('encargos-filter-estado')?.addEventListener('change', loadEncargos);

  // Productos filters & modal
  $('productos-search')?.addEventListener('input', debounce(loadProductos));
  $('productos-filter-cat')?.addEventListener('change', loadProductos);
  $('productos-filter-disp')?.addEventListener('change', loadProductos);
  $('btn-new-producto')?.addEventListener('click', () => openProductoModal(null));
  $('producto-form')?.addEventListener('submit', handleSaveProducto);
  $('prod-imagen')?.addEventListener('input', () =>
    updateImagePreview('prod-imagen', 'prod-preview-1', 'prod-preview-1-empty')
  );
  $('prod-imagen-sec')?.addEventListener('input', () =>
    updateImagePreview('prod-imagen-sec', 'prod-preview-2', 'prod-preview-2-empty')
  );

  // Image upload controls (file picker + drag & drop + full dropzone click/keyboard)
  ['1', '2'].forEach((slot) => {
    const fileInput = $(`prod-file-${slot}`);
    const triggerBtn = $(`prod-upload-btn-${slot}`);
    const dropzone = $(`prod-dropzone-${slot}`);

    triggerBtn?.addEventListener('click', (e) => {
      e.stopPropagation();
      fileInput?.click();
    });

    fileInput?.addEventListener('change', (e) => {
      const file = e.target.files?.[0];
      if (file) handleImageUpload(slot, file);
      e.target.value = '';
    });

    if (dropzone) {
      dropzone.addEventListener('click', (e) => {
        if (e.target.closest('select') || e.target.closest('[data-trigger-upload]') || e.target === fileInput) {
          return;
        }
        fileInput?.click();
      });

      dropzone.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          fileInput?.click();
        }
      });

      ['dragenter', 'dragover'].forEach((evt) => {
        dropzone.addEventListener(evt, (e) => {
          e.preventDefault();
          e.stopPropagation();
          dropzone.classList.add('border-cobalt', 'bg-cobalt-soft/40');
        });
      });

      ['dragleave', 'drop'].forEach((evt) => {
        dropzone.addEventListener(evt, (e) => {
          e.preventDefault();
          e.stopPropagation();
          dropzone.classList.remove('border-cobalt', 'bg-cobalt-soft/40');
        });
      });

      dropzone.addEventListener('drop', (e) => {
        const file = e.dataTransfer?.files?.[0];
        if (file) handleImageUpload(slot, file);
      });
    }
  });

  // Tendencias filters
  $('trending-days')?.addEventListener('change', loadTendencias);
  $('telemetry-filter-type')?.addEventListener('change', loadTendencias);

  // Usuarios subtabs & modal
  document.querySelectorAll('.users-subtab-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const sub = btn.getAttribute('data-users-subtab');
      state.usersSubtab = sub;
      document.querySelectorAll('.users-subtab-btn').forEach((b) => {
        const active = b.getAttribute('data-users-subtab') === sub;
        b.setAttribute('aria-selected', String(active));
        b.className = active
          ? 'users-subtab-btn min-h-[44px] sm:min-h-[38px] px-4 py-2 rounded-lg text-xs sm:text-sm font-semibold bg-sapphire text-white transition-colors cursor-pointer'
          : 'users-subtab-btn min-h-[44px] sm:min-h-[38px] px-4 py-2 rounded-lg text-xs sm:text-sm font-semibold text-ink-muted hover:text-sapphire transition-colors cursor-pointer';
      });
      $('subview-team').classList.toggle('hidden', sub !== 'team');
      $('subview-clients').classList.toggle('hidden', sub !== 'clients');
      $('btn-new-user').classList.toggle('hidden', sub !== 'team');
    });
  });
  $('btn-new-user')?.addEventListener('click', () => openUserModal(null));
  $('user-form')?.addEventListener('submit', handleSaveUser);
  $('clients-search')?.addEventListener('input', debounce(loadUsuariosYClientes));

  // Config form
  $('config-form')?.addEventListener('submit', handleSaveConfig);

  // Delegación de eventos en tablas y grids
  document.addEventListener('change', async (e) => {
    const sel = e.target.closest('select[data-inline-status]');
    if (!sel) return;
    const type = sel.getAttribute('data-inline-status');
    const codigo = sel.getAttribute('data-codigo');
    const estado = sel.value;
    try {
      const endpoint =
        type === 'ticket'
          ? `/api/admin/tickets/${encodeURIComponent(codigo)}`
          : `/api/admin/encargos/${encodeURIComponent(codigo)}`;
      await apiFetch(endpoint, {
        method: 'PATCH',
        body: JSON.stringify({ estado }),
      });
      // Sincronizar estado entre vista móvil y tabla desktop
      document
        .querySelectorAll(`select[data-inline-status="${type}"][data-codigo="${CSS.escape(codigo)}"]`)
        .forEach((otherSel) => {
          if (otherSel !== sel) otherSel.value = estado;
        });
      const list = type === 'ticket' ? state.tickets : state.encargos;
      const item = list.find((x) => x.codigo === codigo);
      if (item) item.estado = estado;
      showToast(`Estado de ${codigo} actualizado a ${ESTADO_LABELS[estado] || estado}`);
    } catch (err) {
      showToast(err.message, 'error');
      if (type === 'ticket') loadTickets();
      else loadEncargos();
    }
  });

  document.addEventListener('click', async (e) => {
    const openTicketBtn = e.target.closest('[data-open-ticket]');
    if (openTicketBtn) {
      openTicketDetailModal(openTicketBtn.getAttribute('data-open-ticket'));
      return;
    }

    const openEncargoBtn = e.target.closest('[data-open-encargo]');
    if (openEncargoBtn) {
      openEncargoDetailModal(openEncargoBtn.getAttribute('data-open-encargo'));
      return;
    }

    const toggleProdBtn = e.target.closest('[data-toggle-prod]');
    if (toggleProdBtn) {
      const id = toggleProdBtn.getAttribute('data-toggle-prod');
      const nextDisp = toggleProdBtn.getAttribute('data-next-disp') === '1';
      try {
        await apiFetch(`/api/admin/productos/${encodeURIComponent(id)}/estado`, {
          method: 'PATCH',
          body: JSON.stringify({ disponible: nextDisp }),
        });
        showToast(nextDisp ? 'Producto marcado como Disponible' : 'Producto marcado como Vendido');
        await loadProductos();
      } catch (err) {
        showToast(err.message, 'error');
      }
      return;
    }

    const editProdBtn = e.target.closest('[data-edit-prod]');
    if (editProdBtn) {
      const id = Number(editProdBtn.getAttribute('data-edit-prod'));
      const prod = state.productos.find((p) => Number(p.id) === id);
      if (prod) openProductoModal(prod);
      return;
    }

    const deleteProdBtn = e.target.closest('[data-delete-prod]');
    if (deleteProdBtn) {
      const id = Number(deleteProdBtn.getAttribute('data-delete-prod'));
      const prod = state.productos.find((p) => Number(p.id) === id);
      askConfirm(
        'Eliminar Producto',
        `¿Seguro que deseas eliminar "${prod?.nombre || `#${id}`}" del catálogo?`,
        async () => {
          try {
            await apiFetch(`/api/admin/productos/${encodeURIComponent(id)}`, { method: 'DELETE' });
            showToast('Producto eliminado');
            await loadProductos();
          } catch (err) {
            showToast(err.message, 'error');
          }
        }
      );
      return;
    }

    const toggleUserBtn = e.target.closest('[data-toggle-user]');
    if (toggleUserBtn) {
      const id = Number(toggleUserBtn.getAttribute('data-toggle-user'));
      const nextActivo = toggleUserBtn.getAttribute('data-next-activo') === '1';
      try {
        await apiFetch(`/api/admin/users/${encodeURIComponent(id)}`, {
          method: 'PATCH',
          body: JSON.stringify({ activo: nextActivo }),
        });
        showToast(nextActivo ? 'Usuario activado' : 'Usuario desactivado');
        await loadUsuariosYClientes();
      } catch (err) {
        showToast(err.message, 'error');
      }
      return;
    }

    const editUserBtn = e.target.closest('[data-edit-user]');
    if (editUserBtn) {
      const id = Number(editUserBtn.getAttribute('data-edit-user'));
      const u = state.users.find((x) => Number(x.id) === id);
      if (u) openUserModal(u);
      return;
    }

    const deleteUserBtn = e.target.closest('[data-delete-user]');
    if (deleteUserBtn) {
      const id = Number(deleteUserBtn.getAttribute('data-delete-user'));
      const u = state.users.find((x) => Number(x.id) === id);
      askConfirm(
        'Eliminar Usuario',
        `¿Seguro que deseas eliminar la cuenta administrativa "@${u?.username || id}"?`,
        async () => {
          try {
            await apiFetch(`/api/admin/users/${encodeURIComponent(id)}`, { method: 'DELETE' });
            showToast('Usuario eliminado');
            await loadUsuariosYClientes();
          } catch (err) {
            showToast(err.message, 'error');
          }
        }
      );
      return;
    }

    const closeBtn = e.target.closest('[data-close-modal]');
    if (closeBtn) {
      closeModal(closeBtn.getAttribute('data-close-modal'));
      return;
    }

    if (e.target.classList.contains('admin-modal') && e.target.id) {
      closeModal(e.target.id);
    }
  });

  // Confirm modal OK
  $('btn-confirm-ok')?.addEventListener('click', async () => {
    const cb = state.confirmCallback;
    state.confirmCallback = null;
    closeModal('modal-confirm');
    if (typeof cb === 'function') await cb();
  });

  // Keyboard navigation: Escape closes topmost modal & Tab traps focus inside open modal
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Tab' && state.openModals.length > 0) {
      trapModalFocus(e);
      return;
    }
    if (e.key === 'Escape') {
      if (state.openModals.length > 0) {
        const top = state.openModals[state.openModals.length - 1];
        closeModal(top.id);
      } else {
        closeMobileSidebar();
      }
    }
  });
}

// ==================== INIT ====================
function init() {
  state.apiBase = resolveApiBase();
  const ind = $('login-api-indicator');
  if (ind) {
    ind.textContent = state.apiBase ? `API: ${state.apiBase.replace(/^https?:\/\//, '')}` : 'API: mismo origen';
  }
  bindEvents();
  checkExistingSession();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', init);
} else {
  init();
}
