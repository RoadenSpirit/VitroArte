/// <reference types="astro/client" />

interface Window {
  openQuickPurchaseModal: (productId: number, productName: string, productPrice: number, productImg: string) => void;
}
