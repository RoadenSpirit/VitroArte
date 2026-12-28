// telemetry.js — Telemetría ligera y no bloqueante para Vitralia Storefront
const SESSION_KEY = 'vitralia_sid';

function resolveApiBase() {
  if (typeof window === 'undefined') return '';
  const envUrl =
    (typeof import.meta !== 'undefined' && import.meta.env && import.meta.env.PUBLIC_API_URL) || '';
  if (envUrl) return envUrl.replace(/\/+$/, '');
  const host = window.location.hostname;
  if (host === 'localhost' || host === '127.0.0.1') {
    return 'http://127.0.0.1:8010';
  }
  return '';
}

export function getTelemetrySessionId() {
  if (typeof window === 'undefined') return '';
  try {
    let sid = sessionStorage.getItem(SESSION_KEY);
    if (!sid) {
      if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') {
        sid = crypto.randomUUID();
      } else {
        sid = `vl_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 10)}`;
      }
      sessionStorage.setItem(SESSION_KEY, sid);
    }
    return sid;
  } catch {
    return `vl_${Date.now().toString(36)}`;
  }
}

/**
 * Envía un evento ligero de telemetría a `${API_BASE}/api/telemetry` sin bloquear la UI.
 * Omite automáticamente rutas del panel `/admin`.
 */
export function trackEvent(eventType, options = {}) {
  if (typeof window === 'undefined') return;
  const currentPath = options.path || window.location.pathname || '/';
  if (currentPath.startsWith('/admin')) return;

  const apiBase = resolveApiBase();
  if (!apiBase) return;

  const payload = {
    event_type: eventType,
    path: currentPath,
    producto_id:
      options.producto_id !== undefined && options.producto_id !== null
        ? Number(options.producto_id)
        : null,
    session_id: getTelemetrySessionId(),
    metadata: options.metadata && typeof options.metadata === 'object' ? options.metadata : {},
  };

  try {
    fetch(`${apiBase}/api/telemetry`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      keepalive: true,
    }).catch(() => {
      // Fallo silencioso: la telemetría jamás interrumpe la experiencia
    });
  } catch {
    // Fallo silencioso
  }
}

/**
 * Inicializa telemetría de página (`page_view` y `product_view` en `/producto/*`).
 */
export function initPageTelemetry() {
  if (typeof window === 'undefined') return;
  const pathname = window.location.pathname || '/';
  if (pathname.startsWith('/admin')) return;

  trackEvent('page_view', {
    path: pathname,
    metadata: {
      referrer: document.referrer || '',
    },
  });

  const prodMatch = pathname.match(/^\/producto\/(\d+)\/?$/);
  if (prodMatch) {
    const productId = Number(prodMatch[1]);
    if (Number.isFinite(productId) && productId > 0) {
      trackEvent('product_view', {
        path: pathname,
        producto_id: productId,
      });
    }
  }
}
