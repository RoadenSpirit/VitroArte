// store.js - Manejo del carrito y multimoneda en cliente
const CART_KEY = 'vitroarte_cart';
const CURRENCY_KEY = 'vitroarte_currency';

export const RATES = {
  USD: { symbol: '$', rate: 1, label: 'USD' },
  EUR: { symbol: '€', rate: 0.92, label: 'EUR' },
  CUP: { symbol: '$', rate: 350, label: 'CUP' }
};

export function getSelectedCurrency() {
  if (typeof window === 'undefined') return 'USD';
  return localStorage.getItem(CURRENCY_KEY) || 'USD';
}

export function setSelectedCurrency(currency) {
  if (typeof window !== 'undefined') {
    localStorage.setItem(CURRENCY_KEY, currency);
    window.dispatchEvent(new CustomEvent('currency-changed', { detail: currency }));
  }
}

export function formatPrice(amountUsd, currency) {
  const curr = currency || getSelectedCurrency();
  const info = RATES[curr] || RATES.USD;
  const converted = Math.round(amountUsd * info.rate);
  return `${info.symbol} ${converted.toLocaleString()} ${info.label}`;
}

export function getCart() {
  if (typeof window === 'undefined') return [];
  const stored = localStorage.getItem(CART_KEY);
  return stored ? JSON.parse(stored) : [];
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
      quantity
    });
  }
  saveCart(cart);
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
