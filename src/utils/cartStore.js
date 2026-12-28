// cartStore.js - Manejo del carrito, multimoneda (USD / CUP) y sincronización con API
import { trackEvent } from './telemetry';

const CART_KEY = 'vitralia_cart';
const CURRENCY_KEY = 'vitralia_currency';

export const API_BASE =
  (typeof import.meta !== 'undefined' && import.meta.env && import.meta.env.PUBLIC_API_URL) || '';

export const RATES = {
  USD: { symbol: '$', rate: 1, label: 'USD' },
  CUP: { symbol: '$', rate: 350, label: 'CUP' },
};

export function getSelectedCurrency() {
  if (typeof window === 'undefined') return 'USD';
  const saved = localStorage.getItem(CURRENCY_KEY);
  return saved === 'CUP' ? 'CUP' : 'USD';
}

export function setSelectedCurrency(currency) {
  const valid = currency === 'CUP' ? 'CUP' : 'USD';
  if (typeof window !== 'undefined') {
    localStorage.setItem(CURRENCY_KEY, valid);
    window.dispatchEvent(new CustomEvent('currency-changed', { detail: valid }));
    trackEvent('currency_switch', { metadata: { currency: valid } });
  }
}

export function formatPrice(amountUsd, currency) {
  const curr = currency || getSelectedCurrency();
  const info = RATES[curr] || RATES.USD;
  const converted = Math.round(Number(amountUsd || 0) * info.rate);
  return `${info.symbol}${converted.toLocaleString('en-US')} ${info.label}`;
}

export function formatPriceParts(amountUsd, currency) {
  const curr = currency || getSelectedCurrency();
  const info = RATES[curr] || RATES.USD;
  const converted = Math.round(Number(amountUsd || 0) * info.rate);
  return {
    amount: `${info.symbol}${converted.toLocaleString('en-US')}`,
    label: info.label,
  };
}

/**
 * Sincroniza la tasa CUP/USD desde el microservicio FastAPI si está disponible.
 */
export async function syncConfigFromApi() {
  if (typeof window === 'undefined' || !API_BASE) return;
  try {
    const res = await fetch(`${API_BASE}/api/config`, { signal: AbortSignal.timeout(2500) });
    if (!res.ok) return;
    const data = await res.json();
    if (data && typeof data.tasa_cup === 'number' && data.tasa_cup > 0) {
      RATES.CUP.rate = data.tasa_cup;
      window.dispatchEvent(new CustomEvent('currency-changed', { detail: getSelectedCurrency() }));
    }
  } catch {
    // Fallback silencioso a tasa local por defecto
  }
}

/**
 * Obtiene el mapa de disponibilidad en vivo { [id]: boolean } desde FastAPI.
 */
export async function fetchStockStatus() {
  if (typeof window === 'undefined' || !API_BASE) return null;
  try {
    const res = await fetch(`${API_BASE}/api/productos/estado`, { signal: AbortSignal.timeout(2500) });
    if (!res.ok) return null;
    return await res.json();
  } catch {
    return null;
  }
}

/**
 * Actualiza todos los elementos .price-tag[data-usd] visibles en el DOM.
 */
export function refreshDomPrices(root = document) {
  if (typeof window === 'undefined') return;
  const curr = getSelectedCurrency();
  root.querySelectorAll('.price-tag[data-usd]').forEach((el) => {
    const usd = parseFloat(el.getAttribute('data-usd') || '0');
    const { amount, label } = formatPriceParts(usd, curr);
    const amountEl = el.querySelector('.price-amount');
    const labelEl = el.querySelector('.price-currency');
    if (amountEl && labelEl) {
      amountEl.textContent = amount;
      labelEl.textContent = label;
    } else {
      el.textContent = `${amount} ${label}`;
    }
  });
}

export function getCart() {
  if (typeof window === 'undefined') return [];
  try {
    const stored = localStorage.getItem(CART_KEY);
    return stored ? JSON.parse(stored) : [];
  } catch {
    return [];
  }
}

export function saveCart(items) {
  if (typeof window !== 'undefined') {
    localStorage.setItem(CART_KEY, JSON.stringify(items));
    window.dispatchEvent(new CustomEvent('cart-updated', { detail: items }));
  }
}

export function addToCart(product, quantity = 1) {
  const cart = getCart();
  const index = cart.findIndex((item) => item.id === product.id);
  if (index >= 0) {
    cart[index].quantity += quantity;
  } else {
    cart.push({
      id: product.id,
      nombre: product.nombre,
      precio_usd: product.precio_usd,
      imagen: product.imagen,
      categoria: product.categoria,
      quantity,
    });
  }
  saveCart(cart);
  trackEvent('add_to_cart', {
    producto_id: Number(product.id) || null,
    metadata: {
      nombre: product.nombre || '',
      cantidad: quantity,
      precio_usd: Number(product.precio_usd || 0),
    },
  });
}

export function removeFromCart(id) {
  const cart = getCart().filter((item) => item.id !== id);
  saveCart(cart);
}

export function updateCartQuantity(id, quantity) {
  const cart = getCart();
  const item = cart.find((i) => i.id === id);
  if (item) {
    if (quantity <= 0) {
      removeFromCart(id);
    } else {
      item.quantity = quantity;
      saveCart(cart);
    }
  }
}

export function clearCart() {
  saveCart([]);
}
