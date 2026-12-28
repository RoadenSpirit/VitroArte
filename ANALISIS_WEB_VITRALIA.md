# Análisis Integral de la Web Actual — Vitralia

**Fecha de auditoría:** Diciembre 2026  
**Marca oficial:** **Vitralia** (*Iluminación de Autor, Cristalería y Vitrales*)  
**Producción Frontend (Vercel):** https://vitro-arte.vercel.app  
**Producción Backend API (HTTPS vía Caddy):** https://vitralina-api.72.62.96.82.nip.io  
**Repositorio Git:** `RoadenSpirit/VitroArte` (rama `main`, commit `6345749`)

---

## 1. Resumen Ejecutivo

La plataforma web de **Vitralia** es un e-commerce editorial de iluminación artesanal, cristalería y encargos arquitectónicos a medida, diseñado específicamente para el **Caribe y la Diáspora** con optimización extrema para conexiones lentas (`< 500 Kbps` en Cuba) y **doble notificación automática por WhatsApp** vía servidor (`FastAPI` + `SQLite` + `baileys-sales-api`, sin redirecciones `wa.me`).

### Indicadores Clave Verificados en Producción (Playwright)
- **Salud técnica (4 rutas `/`, `/catalogo`, `/producto/2`, `/encargos` en Desktop `1440×900` y Mobile `390×844`):**
  - Errores de consola: **`0`**
  - Peticiones fallidas: **`0`**
  - Imágenes rotas: **`0`**
  - Imágenes sin `alt`: **`0`**
  - Desbordamiento horizontal (`overflow-x`): **`false`** en todas las rutas y viewports
  - Enlaces `wa.me` residuales: **`0`**
  - Referencias residuales a nombres anteriores (*VitroArte* / *Vitralina*): **`0`**
  - Diagnóstico TypeScript/Astro (`astro check`): **`0` errores, `0` warnings** en 29 archivos activos.
  - Suite de pruebas Backend (`pytest`): **`7/7` tests en verde**.
- **Regla de layout `1 Sección = 1 Viewport` (Portada `/`):**
  - **5 de 5 secciones** cumplen exactitud de viewport útil (`820px` en Desktop `1440×900` descontando navbar de `82px`; `780px` en Mobile `390×844` descontando navbar de `66px`).

---

## 2. Identidad de Marca, Paleta y Pilares

Referencia completa: [BRAND_VITROARTE.md](./BRAND_VITROARTE.md)

- **Paleta oficial (*Porcelana, Zafiro y Bronce Metálico Brillante*):**
  - Base luminosa: Porcelana (`#F8FAFC`, `#EFF4FA`, `#FFFFFF`, borde `#DCE4F0`).
  - Acento arquitectónico: Azul Zafiro Nocturno (`#0F2342`, `bg-sapphire-radial`) y Cobalto (`#1D3E78`).
  - Acento metálico (regla general: nunca plano/opaco): Bronce Metálico Brillante (`#D4AF37`, `#FFF1B8`, WCAG bronce oscuro `#856014`, utilidades `.bg-bronze-metallic`, `.text-bronze-metallic`, `.btn-bronze-metallic`).
- **Tipografía:** `Goodnight London Sans` (`h1`, `h2`), `Cormorant Garamond` (itálica editorial) y `Plus Jakarta Sans` (cuerpo, tarjetas y formularios).
- **Logotipo artístico (`BrandMark.astro` + `favicon.svg`):** Emblema escultórico Art Nouveau de lámpara de vitral sin caja rígida, con gajos de cristal zafiro/ámbar, nervaduras en bronce metálico, rayos de luz y variante adaptada para fondo claro (Navbar) y oscuro (Footer).
- **3 Pilares Oficiales de la Marca:**
  1. **Experiencia:** `+14 Años de Oficio`
  2. **Fabricación:** `Manual & Acabado Pulido con Estética Moderna` (sin restringir el taller a solo dos técnicas).
  3. **Iluminación:** `Eficiente & A Medida` (sin promesas de envío en portada, propuestas de valor, footer ni encargos).
- **Multimoneda:** Exclusivamente **`USD` y `CUP`** (eliminado `EUR`), controlada por un selector `USD | CUP` integrado permanentemente en el Navbar y sincronizado con `/api/config` (`tasa_cup: 350`).

---

## 3. Arquitectura Activa y Limpieza Realizada

Tras retirar **25 archivos legados sin uso** (`-1,200` líneas: 11 componentes huérfanos en `src/component/` y 14 scripts muertos en `src/utils/` del antiguo `localhost:8000`), la estructura activa es limpia y mantenible:

- **Frontend (Astro 4.4 SSG + Tailwind CSS 3.4 + TypeScript):**
  - Páginas (`src/pages/`): `index.astro`, `catalogo.astro`, `encargos.astro`, `producto/[product].astro`.
  - Componentes (`src/component/` — 12 activos): `BrandMark`, `Nav`, `Hero`, `Manufacturas`, `Card`, `ValueProps`, `CarruselPatrimonio`, `ConversionFinal`, `Footer`, `Heroshop`, `CartDrawer`, `ModalCompraRapida`.
  - Utilidades (`src/utils/` — 2 activas): `cartStore.js`, `imgOpt.ts`.
  - Datos (`src/data/`): `productos.json` (12 productos 100% comprables), `imageManifest.json` (mapa de WebP responsive y dimensiones exactas).
- **Backend (`backend/` — FastAPI + SQLite WAL + httpx):**
  - Servicio persistente `systemd --user` (`vitralina-api.service` en `127.0.0.1:8010`, `Restart=always`, `Linger=yes`).
  - Proxy inverso HTTPS en `/etc/caddy/Caddyfile` (`https://vitralina-api.72.62.96.82.nip.io`).
  - Integración local con Docker `baileys-sales-api` (`http://localhost:3000/send`, header `x-api-key`, sesión `default`).

---

## 4. Auditoría de Rendimiento (< 500 Kbps — Mercado Cubano)

### Cuellos de botella detectados originalmente
1. Imágenes sin comprimir de hasta `2.4 MB` (`IMG5.jpg` en el Hero) y `500–609 KB` por producto (`10.7 MB` totales en el sitio).
2. Descarga fantasma de `img_dos` en `Card.astro` (en el DOM con `opacity-0`, duplicando el tráfico en móvil aunque no exista hover).
3. Google Fonts render-blocking con 10 variantes.
4. Ausencia de `Cache-Control: immutable` para assets estáticos.

### Optimizaciones aplicadas
- Pipeline WebP responsive con `sharp` (`scripts/optimize-images.mjs`): variantes `400w` / `760w` / `1440w` en `public/assets/opt/` con reducción de **90% a 98%** del peso.
- Eliminación de `img_dos` del HTML inicial en `Card.astro` (inyectada solo bajo demanda en `mouseenter` con ratón `pointer: fine`; **0 bytes extra en móvil**).
- Vista secundaria en `/producto/[id]` cargada bajo demanda al pulsar el interruptor *Vista encendida*.
- Atributos `width` y `height` reales (`CLS = 0`), `decoding="async"` y `preloadImage` (`fetchpriority="high"`) para el LCP.
- Google Fonts reducido a 4 variantes con carga no bloqueante (`media="print" onload="this.media='all'"`).
- `vercel.json` con `Cache-Control: public, max-age=31536000, immutable` para `/assets/opt/*` y `/Fonts/*`.

### Benchmark Real en Playwright @ `500 Kbps` (`62.5 KB/s`, `250 ms` latencia, Móvil `390×844`, sin caché)

| Página | FCP (primer pintado) | Carga completa (`load`) | Peso de imágenes | Peso total transferido | Caché HTTP |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`/catalogo` (12 productos)** | **1.65 s** | **4.59 s** | **134.2 KB** (`~11 KB`/foto) | **385.2 KB** | `immutable` (1 año) |
| **`/` (Portada)** | **1.71 s** | **5.62 s** | **205.0 KB** | **462.8 KB** | `immutable` (1 año) |
| **`/producto/2` (Ficha)** | **1.41 s** | **3.04 s** | **76.3 KB** | **282.2 KB** | `immutable` (1 año) |

---

## 5. Evaluación Detallada Sección por Sección

### 1. Navegación (`Nav.astro` + `BrandMark.astro`) — **Excelente**
- **Dimensiones:** `82px` (Desktop) / `66px` (Mobile).
- **Fortalezas:** Emblema artístico nítido sin caja rígida, menú centrado, selector `USD | CUP` siempre visible en zafiro/bronce, contador de carrito oculto en `0`, menú móvil accesible (cierre con Escape y click fuera) y filete inferior en bronce metálico.
- **Compatibilidad marca/paleta:** Total (Porcelana + Zafiro + Bronce Metálico Brillante, WCAG AA+).

### 2. Hero (`Hero.astro`) — **Excelente**
- **Dimensiones:** `820px` (Desktop) / `780px` (Mobile) — *1 viewport exacto*.
- **Fortalezas:** Arco gigante edge-to-edge con foto real (`IMG5`, `53.5 KB` en móvil / `113 KB` en desktop), bloque central `bg-sapphire-radial` de alta legibilidad, titular con bronce metálico brillante, doble CTA clara (`Ver Piezas Disponibles` / `Encargar a Medida`) y los 3 pilares oficiales.
- **Compatibilidad marca/paleta:** Total.

### 3. Selección del Taller (`Manufacturas.astro` + `Card.astro`) — **Excelente**
- **Dimensiones:** `820px` (Desktop) / `780px` (Mobile) — *1 viewport exacto*.
- **Fortalezas:** Muestra curada de 4 piezas leídas desde `"destacado": true` en `productos.json`, grid `2×2` en móvil y `4` columnas en desktop, tarjetas comprimidas centradas en la fotografía (sin badge redundante "Pieza Única"), botones directos de carrito y compra rápida (`Pedir` / `Hazla Tuya`), y cero descargas ocultas en móvil.

### 4. Propuesta de Valor (`ValueProps.astro`) — **Excelente**
- **Dimensiones:** `820px` (Desktop) / `780px` (Mobile) — *1 viewport exacto*.
- **Fortalezas:** Layout asimétrico con monolito zafiro + arco fotográfico real (`IMG9`) y ledger interactivo de los 3 pilares oficiales con filamento vertical de bronce (`scaleY`), `aria-pressed` y región `aria-live="polite"`.

### 5. Galería Patrimonial (`CarruselPatrimonio.astro`) — **Excelente**
- **Dimensiones:** `820px` (Desktop) / `780px` (Mobile) — *1 viewport exacto*.
- **Fortalezas:** 5 obras reales del taller en marcos de arco de museo sobre `bg-sapphire-radial`, despertar metálico en la obra activa, navegación táctil, botones anterior/siguiente, teclado (`ArrowLeft`/`ArrowRight`) e indicadores accesibles `≥28px`.

### 6. Cierre Dual (`ConversionFinal.astro`) — **Excelente**
- **Dimensiones:** `820px` (Desktop) / `780px` (Mobile) — *1 viewport exacto*.
- **Fortalezas:** Díptico 50/50 equilibrado con doble arco metálico a idéntica escala (folio Porcelana para Catálogo y folio Zafiro para Encargos), separando claramente ambos caminos sin desbalance visual.

### 7. Pie de Página (`Footer.astro`) — **Excelente**
- **Dimensiones:** `307px` (Desktop) / `610px` (Mobile).
- **Fortalezas:** Variante oscura del `BrandMark`, identidad `VITRALIA`, `contacto@vitralia.com`, teléfono clicable `+53 5925 3999`, navegación limpia y cero promesas de envío.

### 8. Catálogo (`Heroshop.astro` + `catalogo.astro`) — **Muy Bueno**
- **Dimensiones:** Header `258px` + Grid `2324px` (Desktop) / Header `327px` + Grid `1884px` (Mobile).
- **Fortalezas:**
  - **Separación estricta de Catálogo vs. Servicios:** 100% productos comprables (`12` piezas: `8` Lámparas y `4` Cristalería), vocabulario limpio (*"Productos Disponibles · 12 productos"*) y acceso discreto apartado al final de la página hacia `/encargos`.
  - **Pinterest Masonry real (`columns-2 lg:columns-3 gap-6`, `aspectRatio="natural"`):** `0%` de recorte en fotos horizontales y `4%–11%` máximo en verticales altas (antes `44%–53%`).
  - Filtros interactivos con sincronización por URL (`?cat=`) y disponibilidad en vivo desde `/api/productos/estado`.
- **Área de mejora:** 2–3 fotografías heredadas del taller tienen fondos domésticos menos homogéneos que las piezas de estudio; se resolverá al cargar el catálogo fotográfico definitivo del cliente.

### 9. Ficha de Producto (`producto/[product].astro`) — **Muy Bueno**
- **Fortalezas:** Galería con interruptor *Luz de día / Vista encendida* (carga bajo demanda), marco metálico que se ilumina al activar la segunda vista, precio reactivo `USD`/`CUP`, ficha técnica artesanal, bloqueo automático si el stock en API figura agotado y productos relacionados.

### 10. Encargos a Medida (`encargos.astro`) — **Bueno (mejorable en móvil)**
- **Dimensiones:** Hero `641px` (Desktop) / `1085px` (Mobile).
- **Fortalezas:** Separación limpia del catálogo (acceso cruzado apartado al pie), proceso en 3 etapas interactivas, soporte `?obra=` de continuidad y formulario validado conectado a `POST /api/encargos` con comprobante `#ENC-XXXX` y doble WhatsApp en segundo plano.
- **Área de mejora:** En móvil (`390×844`), el Hero mide `1085px` porque el arco fotográfico se apila debajo de las métricas; conviene compactar la presentación del arco en móvil para que quepa en 1 viewport.

### 11. Carrito y Compra Rápida (`CartDrawer.astro` + `ModalCompraRapida.astro`) — **Excelente**
- **Fortalezas:** Focus trap, restauración de foco, cierre con `Escape` y click exterior, inputs `text-base sm:text-sm` (evita zoom automático en iOS), validación estricta de teléfono internacional, respuesta `201 Created` inmediata contra FastAPI y comprobante visual `#VL-XXXX` con cero enlaces `wa.me`.

---

## 6. Estado del Backend e Integración WhatsApp

- **Endpoints públicos:** `GET /api/health`, `GET /api/config`, `GET /api/productos/estado`, `POST /api/tickets`, `POST /api/encargos`.
- **Endpoints administrativos (protegidos con `x-admin-key`):** `GET/PATCH /api/admin/tickets`, `GET/PATCH /api/admin/encargos`, `PATCH /api/admin/productos/{id}/estado`, `PATCH /api/admin/config`.
- **Seguridad e integridad:** Los precios se recalculan en servidor contra SQLite (`productos_estado`), devolviendo `409 Conflict` si una pieza única ya fue vendida.
- **Notificaciones WhatsApp (Baileys):**
  - Despacho en `BackgroundTasks` de forma **secuencial** (primero vendedor `5359253999`, luego cliente) con timeout de **`180s`** alineado a la cola FIFO de `baileys-sales-api`.
  - Entrega real confirmada en `+53 5925 3999`.

---

## 7. Mejoras Priorizadas (Próximas Iteraciones)

| Prioridad | Mejora | Impacto |
| :---: | :--- | :--- |
| **P1** | **Compactar Hero de `/encargos` en móvil** (`1085px` → `~780px`) para alinear con `1 Sección = 1 Viewport`. | Mejor conversión y experiencia mobile-first. |
| **P1** | **Panel de Administración ligero** (consumiendo `/api/admin/*`) para gestionar pedidos, encargos, stock (`disponible`/`vendido`) y tasa `CUP` sin usar `curl`. | Operación autónoma diaria para el dueño del taller. |
| **P2** | **Reemplazo con catálogo fotográfico definitivo del cliente** y re-ejecución de `node scripts/optimize-images.mjs`. | Cohesión visual 100% uniforme en `/catalogo`. |
| **P3** | **Dominio definitivo de Vitralia** (ej. `vitralia.com` / `vitralia.vercel.app` y subdominio API `api.vitralia...`) + renombrar `BRAND_VITROARTE.md` a `BRAND_VITRALIA.md`. | Consistencia total de URL y marca. |
