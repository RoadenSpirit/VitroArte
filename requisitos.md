# Requisitos del Proyecto: Vitralia (E-commerce + Notificación WhatsApp)

**Última actualización:** Diciembre 2026  
**Identidad de Marca:** [BRAND_VITROARTE.md](./BRAND_VITROARTE.md) (*Porcelana, Zafiro y Bronce Metálico Brillante* — Marca oficial **Vitralia**, con logotipo artístico escultórico y fotografías optimizadas WebP)  
**Público Objetivo:** Caribe y Diáspora (Cuba, República Dominicana y clientes en el exterior), tono editorial de lujo artesanal.  
**Canal de Notificación:** Doble notificación automática por servidor vía FastAPI → `baileys-sales-api` (`localhost:3000`) al vendedor y al cliente.

---

## Características Completadas

### Base, Identidad y Planificación
- [x] **Base Frontend Astro + Tailwind:** Estructura de páginas (`/`, `/catalogo`, `/encargos`, `/producto/[product]`), tipografías locales (`Goodnight London Sans`) y compilación estática (`astro check && astro build`).
- [x] **Curaduría de Catálogo de Prueba (`src/data/productos.json`):** 12 piezas pobladas con fotografías reales locales en `public/assets/legacy/` (6 Lámparas, 4 Cristalería, 2 Vitrales por encargo).
- [x] **Definición de Identidad y Paleta (*Porcelana, Zafiro y Oro*):** Documentada en `BRAND_VITROARTE.md` a partir del catálogo físico de referencia.

### Fase A: Sistema de Diseño y Navegación (*Porcelana, Zafiro y Oro*)
- [x] **RF-01.1 — Tokens y Paleta Oficial:** Configurados en `tailwind.config.mjs` (`porcelain`, `sapphire`, `cobalt`, `gold`, `ink`) y aplicados en `Layout.astro` y componentes activos.
- [x] **RF-01.2 — Navegación y Footer Actualizados:** `Nav.astro` sticky en Porcelana/Cobalto y `Footer.astro` en Azul Zafiro Nocturno (`#0F2342`) con alcance Caribe & Diáspora.
- [x] **RF-01.3 — Tipografía Legible:** `Goodnight London Sans` para titulares y sans-serif limpia para cuerpo, precios y formularios.

### Fase B: Multimoneda Global Flotante (`USD` / `CUP`)
- [x] **RF-02.1 — Selector de Moneda Flotante:** `CurrencyFloating.astro` fijo en pantalla para alternar `USD` y `CUP` (eliminado `EUR`).
- [x] **RF-02.2 — Reactividad Total de Precios:** `refreshDomPrices()` y `currency-changed` conectados en `Layout`, `Hero`, `Card`, `/producto/[product]`, `ModalCompraRapida` y `CartDrawer`.
- [x] **RF-02.3 — Tasa Dinámica desde Backend:** `syncConfigFromApi()` en `cartStore.js` con fallback seguro.

### Fase C: Reestructuración Integral de la Landing Page (`/`)
- [x] **RF-03.1 — Hero Innovador "Escaparate de Luz Viva":** Selector interactivo de 3 líneas + interruptor *Luz de Día / Encendida* + precio reactivo en vivo.
- [x] **RF-03.2 — Piezas Disponibles (`Manufacturas.astro`):** Selección de piezas fijas con enlaces por categoría hacia `/catalogo`.
- [x] **RF-03.3 — Propuesta de Valor (`ValueProps.astro`):** 3 pilares adaptados a la paleta azul/dorado y enfoque Caribe & Diáspora.
- [x] **RF-03.4 — Galería Patrimonial (`CarruselPatrimonio.astro`):** Rediseñada en Azul Zafiro Nocturno absorbiendo servicios arquitectónicos y retirando `ServiciosTaller.astro` de `index.astro`.
- [x] **RF-03.5 — Cierre Dual (`ConversionFinal.astro`):** Tarjetas contrastadas hacia `/catalogo` y `/encargos` con textos `USD / CUP`.

### Fase D: Catálogo, Fichas Técnicas e Inventario Híbrido (Cliente)
- [x] **RF-04.1 — Catálogo `/catalogo`:** Paleta Porcelana/Zafiro/Oro, soporte de filtro por URL `?cat=...` y sincronización de disponibilidad vía `fetchStockStatus()`.
- [x] **RF-04.2 — Ficha Técnica `/producto/[product]`:** Enlace corregido a `/encargos`, precio reactivo `USD`/`CUP` y bloqueo de compra si la pieza figura agotada en API.

### Fase E: Carrito, Compra Rápida y Encargos (Cliente, sin `wa.me`)
- [x] **RF-05.1 — Carrito (`CartDrawer.astro`):** Validación obligatoria de Nombre + WhatsApp con código de país, envío a `POST /api/tickets` y comprobante `#VA-XXXX` en pantalla.
- [x] **RF-05.2 — Compra Rápida (`ModalCompraRapida.astro`):** Conectado a `POST /api/tickets` con precio reactivo y comprobante `#VA-XXXX`.
- [x] **RF-05.3 — Encargos (`/encargos`):** Conectado a `POST /api/encargos` con confirmación `#ENC-XXXX` en pantalla.

---

## Características Pendientes

### Fase F: Microservicio Backend (`FastAPI` + `SQLite` + `baileys-sales-api`)
- [x] **RF-06.1 — Estructura y Base de Datos (`backend/`):** FastAPI modular (`config`, `database`, `schemas`, `routers/public|admin`, `services/whatsapp`) con SQLite WAL (`tickets`, `ticket_items`, `encargos`, `productos_estado`, `configuracion`), seed desde `productos.json`.
- [x] **RF-06.2 — Endpoints Públicos:** `GET /api/health`, `GET /api/config`, `GET /api/productos/estado`, `POST /api/tickets` (precios oficiales recalculados en servidor, 409 si la pieza está vendida), `POST /api/encargos`.
- [x] **RF-06.3 — Notificación Automática Doble WhatsApp:** `BaileysWhatsAppService` despacha en `BackgroundTasks` de forma secuencial (vendedor `+53 59253999` y cliente) con timeout de `180s` alineado a la cola FIFO de Baileys; respuesta `201 Created` inmediata y persistencia del estado de entrega en SQLite. Entrega real confirmada por WhatsApp.
- [x] **RF-06.4 — Gestión Ligera de Pedidos y Stock:** `/api/admin/*` protegido con `x-admin-key` (listar/actualizar tickets y encargos, stock por pieza, tasa CUP).
- [x] **RF-06.5 — Tests:** 7 tests `pytest` en verde (`backend/tests/test_api.py`) con WhatsApp simulado.

### Fase G: Limpieza, Despliegue y Verificación E2E
- [x] **RF-07.1 — Limpieza de Código Legado:** Retirados 11 componentes huérfanos en `src/component/` y 14 scripts JS muertos en `src/utils/` (antiguo `localhost:8000`). `astro check` ahora reporta 0 errores, 0 warnings y solo 1 hint menor.
- [x] **RF-07.2 — Despliegue y Proxy:** Servicio `systemd --user` (`vitralina-api.service` en `127.0.0.1:8010`), proxy inverso HTTPS en Caddy (`https://vitralina-api.72.62.96.82.nip.io`) y `PUBLIC_API_URL` configurado en Vercel.
- [x] **RF-07.3 — Pruebas E2E:** Flujo completo verificado en producción (Frontend Vercel → Caddy HTTPS → FastAPI → SQLite → Baileys WhatsApp con entrega real confirmada en `+53 59253999`).

---

## Mapa de Revisión Sección por Sección (UI/UX en Vivo)
- [x] **1. Hero (`src/component/Hero.astro`):** Aprobado en producción (`https://vitro-arte.vercel.app`) — Arco gigante edge-to-edge en viewport exacto, bloque Azul Zafiro Radial centrado, efecto bronce metálico brillante y los 3 pilares oficiales (+14 años, fabricación manual & pulida, iluminación eficiente & a medida).
- [x] **2. Navegación y Moneda (`src/component/Nav.astro`):** Aprobado en producción — Sin logo, menú centrado, selector `USD | CUP` integrado siempre visible, filete bronce metálico y diseño responsive mobile-first.
- [x] **3. Piezas Disponibles y Tarjetas (`Manufacturas.astro` + `Card.astro`):** Aprobado en producción — Muestra curada de 4 piezas, card comprimida centrada en fotografía con botón directo al carrito y "Pedir/Hazla Tuya", grid 2×2 en móvil y regla `1 Sección = 1 Viewport` aplicada.
- [ ] **4. Propuesta de Valor (`ValueProps.astro`)** — *Rediseñada por swarm y aprobada en doble verificación (A11Y + Unslop); pendiente aprobación visual final*
- [ ] **5. Galería Patrimonial (`CarruselPatrimonio.astro`)** — *Rediseñada por swarm y aprobada en doble verificación (A11Y + Unslop); pendiente aprobación visual final*
- [ ] **6. Cierre Dual y Pie de Página (`ConversionFinal.astro` + `Footer.astro`)** — *Rediseñada por swarm y aprobada en doble verificación (A11Y + Unslop); pendiente aprobación visual final*
- [ ] **7. Página de Catálogo (`Heroshop.astro` + `catalogo.astro`)** — *Separación estricta de Catálogo vs Servicios + Pinterest Masonry real (`aspectRatio="natural"`, `0%` recorte, `3` cols desktop / `2` cols móvil) + curaduría de fotos reales y editoriales aplicada; pendiente aprobación visual final*
- [ ] **8. Ficha de Producto (`/producto/[product].astro`)** — *Vocabulario alineado a productos y fotos curadas de alta resolución; pendiente aprobación visual final*
- [ ] **9. Página de Encargos (`/encargos.astro`)** — *Separación estricta aplicada (Hero 100% enfocado en encargos, acceso al catálogo apartado al pie)*
- [ ] **10. Carrito y Compra Rápida (`CartDrawer.astro` + `ModalCompraRapida.astro`)** — *Rediseñada por swarm y aprobada en doble verificación (A11Y + Unslop); pendiente aprobación visual final*
- [ ] **10.1. Rediseño de Logo Artístico Vitralia (`BrandMark.astro`, `Nav.astro`, `Footer.astro`, `favicon.svg`)** — *Opción B (Lámpara Escultórica Art Nouveau con rayos de luz en bronce metálico y cristal zafiro) implementada; pendiente aprobación visual*
- [ ] **10.2. Estilo de Imágenes y Curaduría Real de Productos (`catalogo.astro`, `Card.astro`, `productos.json`)** — *Pinterest Masonry real con altura natural (`0%` recorte) y fotos de mala calidad/vitrales reemplazadas; pendiente aprobación visual*
- [x] **10.3. Optimización Extrema de Rendimiento (< 500 Kbps — Mercado Cubano):** Conversión de todas las imágenes activas a WebP responsive (`400w`/`760w`/`1440w`) en `public/assets/opt/` (-90% a -98% de peso), eliminación de descarga fantasma de `img_dos` en `Card.astro` (carga solo en hover de escritorio, 0 bytes extra en móvil), carga bajo demanda de vista secundaria en `/producto/[id]`, atributos `width`/`height` + `decoding="async"` + `preloadImage` en LCP, Google Fonts reducido y no bloqueante, y `vercel.json` con `Cache-Control: immutable`.
- [x] **11. Backend FastAPI + Doble Notificación WhatsApp (`baileys-sales-api`):** Desplegado en producción (`vitralina-api.service` + Caddy HTTPS + `BackgroundTasks` 180s + entrega WhatsApp confirmada en `+53 59253999`).
- [x] **12. Panel de Administración Completo (`/admin`) + Telemetría + Analíticas:**
  - [x] **Autenticación dual y Roles (`owner`, `admin`, `operador`):** Login con usuario/contraseña (PBKDF2-HMAC-SHA256 + sesiones Bearer 24h) y soporte retroactivo `x-admin-key`.
  - [x] **Gestión de Órdenes (`#VL-XXXX`) y Encargos (`#ENC-XXXX`):** Filtros, búsqueda, cambio de estado inline, notas internas del taller, reenvío manual de WhatsApp, exportación CSV y eliminación con auditoría.
  - [x] **CRUD Completo de Productos:** Crear, editar, alternar `Disponible / Vendido`, destacar y eliminar piezas sincronizadas con SQLite WAL (`productos` y `productos_estado`).
  - [x] **Estadísticas de Venta, Tendencias y Telemetría Real:** KPIs en USD/CUP, gráficos SVG nativos ligeros (`< 500 Kbps`), embudo de conversión (`page_view` → `product_view` → `add_to_cart` → `ticket_created`), ranking de tendencia de productos y log de auditoría administrativa.
  - [x] **Gestión de Usuarios Admin, Directorio de Clientes y Configuración:** CRUD completo de equipo administrativo (con protección del último `owner`), historial consolidado de clientes y ajuste en vivo de `tasa_cup`, horario y banner.
  - [x] **Pruebas Integrales:** 16/16 `pytest` en verde, `astro check && astro build` con 0 errores y E2E Playwright (Desktop + Mobile, 0 errores de consola, 0 overflow horizontal).
- [x] **13. Upload de Imágenes con Optimización Automática a WebP y Aspect Ratio (`/admin`):**
  - [x] `POST /api/admin/upload-image` + `/uploads/*.webp` (`Cache-Control: immutable`) usando Pillow (`exif_transpose`, recorte `auto` Masonry `0.68..1.45` o `4:5`/`1:1`/`4:3`, `max 1200px`, WebP `q=80`), drag & drop en modal de productos y preview + badge de ahorro KB. **17/17 `pytest`** y probado en producción (`28 ms`).
- [x] **14. Auditorías Multi-Resolución UI/UX y QA Lógica E2E Real (`+53 59253999`):**
  - [x] [REPORTE_UIUX_STOREFRONT.md](./REPORTE_UIUX_STOREFRONT.md) (6 resoluciones, calificación `7.9/10`, hallazgos priorizados).
  - [x] [REPORTE_UIUX_ADMIN.md](./REPORTE_UIUX_ADMIN.md) (6 resoluciones, calificación `7.4/10`, hallazgos priorizados).
  - [x] [REPORTE_LOGICA_E2E_VITRALIA.md](./REPORTE_LOGICA_E2E_VITRALIA.md) (`35/35` endpoints PASS, `17/17` enlaces 200 OK, 3 pruebas reales `#VL-9397`, `#VL-4810`, `#ENC-7301` con `59253999` entregadas al 100% vía WhatsApp).
- [x] **15. Corrección Integral UI/UX (33/33 ítems) + Re-Validación Multi-Resolución:**
  - [x] Plan maestro [PLAN_CORRECCIONES_VITRALIA.md](./PLAN_CORRECCIONES_VITRALIA.md) ejecutado al 100% (14 ítems Storefront + 19 ítems Admin + 6 micro-fixes de pulido final).
  - [x] Re-validación estricta en 6 resoluciones: [REPORTE_REVALIDACION_STOREFRONT.md](./REPORTE_REVALIDACION_STOREFRONT.md) y [REPORTE_REVALIDACION_ADMIN.md](./REPORTE_REVALIDACION_ADMIN.md).
