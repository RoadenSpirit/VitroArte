# Auditoría Integral UI/UX — Storefront Público de Vitralia

**URL auditada:** `https://vitro-arte.vercel.app`  
**Fecha:** 27 de diciembre de 2026  
**Metodología:** Auditoría visual, técnica y de accesibilidad multi-resolución con Playwright (`/usr/bin/chromium` vía contenedor `n8n-app`) evaluando las guías de marca (`BRAND_VITROARTE.md`: *Porcelana, Zafiro y Bronce Metálico Brillante*) y criterios de craft (`impeccable`, `unslop`, `web-design-guidelines`, `a11y-debugging`).  
**Resoluciones auditadas (6):** `375×812` (Mobile S), `414×896` (Mobile L), `768×1024` (Tablet), `1280×800` (Laptop), `1440×900` (Desktop), `1920×1080` (Wide).  
**Rutas auditadas (4):** `/` (Landing), `/catalogo`, `/producto/2`, `/encargos` + estados interactivos (`CartDrawer`, `ModalCompraRapida`, menú móvil, selector `USD/CUP`, filtros y cambio de imagen en galería).

---

## 1. Resumen Ejecutivo

La tienda pública de **Vitralia** presenta una dirección visual **sólida, auténtica y libre de señales graves de "AI slop"** (0 emojis en interfaz, 0 blobs/neones, 0 gradientes morados, 0 errores de consola y 0 peticiones fallidas, 0% de overflow horizontal en las 6 resoluciones y las 4 rutas). La identidad *Porcelana (`#F8FAFC`), Zafiro (`#0F2342` / `#1D3E78`) y Bronce Metálico Brillante (`#D4AF37` / `#FFF1B8`)* se percibe cohesionada y editorial en Desktop, destacando especialmente la **Ficha de Producto (`/producto/2`)**, la página de **Encargos (`/encargos`)**, el **`CartDrawer`** y el **`ModalCompraRapida`** (con focus trap, cierre con `Escape`, etiquetas asociadas y tipografía tabular).

Sin embargo, la auditoría multi-resolución detectó **1 fallo Crítico y 4 fallos Altos** que impactan directamente la conversión en móvil, la legibilidad del Hero y la regla de viewport:

1. **[Crítico] Precios truncados e ilegibles en tarjetas móviles (`375px` y `414px`):** En `Card.astro` (grid 2 columnas), los precios en `USD` se cortan (`$120 U...`, `$195 U...`) y al activar **CUP** quedan completamente ininteligibles (`$42,0...`, `$68,2...`, `$57,7...`).
2. **[Alto] Clase Tailwind inválida `bg-sapphire-radial/90` en `Hero.astro` + uso de `shadow-2xl`:** En Tailwind v3 los modificadores de opacidad (`/90`) no funcionan sobre `backgroundImage`. El bloque central del Hero queda **sin fondo Zafiro**, dejando pasar manchas amarillas del vitral detrás de *"Hechos a Mano"* y el CTA secundario.
3. **[Alto] Ruptura de `1 Sección = 1 Viewport` en Tablet (`768×1024`) y Laptop (`1280×800`):** `Manufacturas` alcanza **1315 px** en `768×1024` (+373 px sobre los 942 px disponibles) y `ValueProps` alcanza **766 px** en `1280×800` (+48 px).
4. **[Alto] Targets táctiles `< 44×44 px` en móvil:** Los botones de `Card.astro` (`32×32 px` y `52×32 px` con `gap-1`), el selector `USD/CUP` (`45×30 px`) y los iconos del `Nav` móvil (`40×40 px`) quedan por debajo del umbral táctil WCAG/web.dev.
5. **[Alto] Contenido que puede quedar invisible (`opacity: 0`) por `.reveal-on-scroll`:** En navegación rápida o saltos por ancla (`#solicitud-proyecto`) en móvil `375px`, `ConversionFinal` y el paso `03` de `/encargos` quedaron ocultos hasta un segundo desplazamiento lento.

**Calificación Global del Storefront:** **7.9 / 10** (Desktop/Wide: **8.6 / 10** · Móvil/Tablet: **7.1 / 10**).

---

## 2. Tabla de Calificaciones (0–10)

### A. Por Sección / Superficie

| Sección / Ruta | Diseño & Marca | Usabilidad & UX | Accesibilidad | Responsive | Calificación |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Navbar (`Nav.astro`)** | 8.5 | 8.0 | 7.0 | 7.0 | **7.6** |
| **Hero (`/`)** | 7.0 | 8.5 | 7.5 | 8.5 | **7.9** |
| **Muestra de 4 Productos (`Manufacturas`)** | 8.0 | 6.0 | 6.5 | 5.5 | **6.5** |
| **Propuesta de Valor (`ValueProps`)** | 9.0 | 8.5 | 8.5 | 7.8 | **8.5** |
| **Galería Patrimonial (`CarruselPatrimonio`)** | 9.0 | 8.5 | 8.0 | 8.2 | **8.4** |
| **Cierre Dual (`ConversionFinal`)** | 9.0 | 8.0 | 8.5 | 7.5 | **8.3** |
| **Footer (`Footer.astro`)** | 9.0 | 8.5 | 8.5 | 9.0 | **8.8** |
| **CartDrawer (`CartDrawer.astro`)** | 9.2 | 9.2 | 9.2 | 9.0 | **9.2** |
| **ModalCompraRapida (`ModalCompraRapida.astro`)** | 9.2 | 9.2 | 9.2 | 9.0 | **9.2** |
| **Catálogo (`/catalogo`)** | 8.5 | 7.5 | 8.0 | 6.8 | **7.7** |
| **Ficha de Producto (`/producto/2`)** | 9.2 | 8.8 | 8.5 | 8.0 | **8.6** |
| **Encargos (`/encargos`)** | 9.2 | 8.8 | 8.8 | 8.0 | **8.7** |

### B. Por Resolución

| Resolución | Overflow H. | `1 Sección = 1 VP` (`/`) | Targets `<44px` (`/`) | Errores Consola/Red | Calificación |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **375×812 (Mobile S)** | 0 px (OK) | 5/5 (Carrusel +21px) | 36 elementos | 0 / 0 | **6.9** |
| **414×896 (Mobile L)** | 0 px (OK) | 5/5 (Exacto 832px) | 37 elementos | 0 / 0 | **7.2** |
| **768×1024 (Tablet)** | 0 px (OK) | 4/5 (`Manufacturas` 1315px) | 30 elementos | 0 / 0 | **7.3** |
| **1280×800 (Laptop)** | 0 px (OK) | 4/5 (`ValueProps` 766px) | 30 elementos | 0 / 0 | **8.2** |
| **1440×900 (Desktop)** | 0 px (OK) | 5/5 (Exacto 820px) | 30 elementos | 0 / 0 | **8.7** |
| **1920×1080 (Wide)** | 0 px (OK) | 5/5 (Exacto 1000px) | 30 elementos | 0 / 0 | **8.8** |

---

## 3. Evaluación Detallada Sección por Sección

### 3.1 Landing `/`

#### Navbar (`src/component/Nav.astro`)
- **Qué funciona bien:** Sticky traslúcido (`bg-porcelain/95 backdrop-blur-md`) con filete inferior en bronce metálico brillante, `BrandMark` artesanal nítido, indicador activo con barra de bronce, selector `USD/CUP` siempre accesible que actualiza precios en vivo (`$120 USD` → `$42,000 CUP`) y menú móvil funcional con `aria-expanded`, `aria-controls` y cierre por `Escape`/clic exterior.
- **Problemas detectados:**
  - El subtítulo `ILUMINACIÓN & VITRALES` se parte en 2 líneas en `375px` y `768px` (en tablet, `md:col-span-3` comprime el logo).
  - En móvil, los botones `USD`/`CUP` miden `45×30 px` y los botones de carrito y hamburguesa `40×40 px` (`< 44 px`).
  - Los enlaces desktop (`Inicio`, `Catálogo`, `Encargos a Medida`) no definen anillo `focus-visible` explícito y falta un *skip link* al inicio del documento.

#### Hero (`src/component/Hero.astro`)
- **Qué funciona bien:** El concepto del arco arquitectónico edge-to-edge enmarcando un vitral real es altamente distintivo y cumple el ajuste `1 Sección = 1 Viewport` en las 6 resoluciones (`h-[calc(100dvh-4rem)] sm:h-[calc(100dvh-5rem)]`). Buena jerarquía de titular (`Goodnight London Sans` + `Cormorant Garamond` cursiva) y presencia clara de los 3 pilares oficiales (+14 años, Manual & Pulida, Eficiente & A Medida).
- **Problemas detectados:**
  - **Bug visual principal:** La clase `bg-sapphire-radial/90` no genera regla CSS en Tailwind v3 (los modificadores de opacidad solo aplican a `background-color`, no a `background-image`). La tarjeta central queda completamente translúcida solo con `backdrop-blur-md`, permitiendo que las zonas amarillas/verdes del vitral reduzcan el contraste detrás de *"Hechos a Mano"* y el botón *"ENCARGAR A MEDIDA"*.
  - Usa `shadow-2xl`, prohibido explícitamente en `BRAND_VITROARTE.md`.
  - En `375px`, los dos botones CTA miden `40–42 px` de alto (rozando por debajo el mínimo de `44 px`).

#### Muestra de 4 Productos (`src/component/Manufacturas.astro` + `src/component/Card.astro`)
- **Qué funciona bien:** Cuatro piezas reales sin duplicar fotografías, con carga perezosa de imagen secundaria en hover de escritorio (`0 bytes` extra en móvil), buena proporción `aspect-[4/5]` en Desktop `1440px` y `1920px`, y accesos rápidos a `Lámparas`, `Cristalería` y `Ver Catálogo`.
- **Problemas detectados:**
  - **Crítico en móvil (`375px`/`414px`):** Al compartir fila el precio + carrito + botón `PEDIR`, los precios se truncan en `USD` (`$120 U...`, `$195 U...`) y quedan **ilegibles en `CUP`** (`$42,0...`, `$68,2...`, `$57,7...`, `$33,2...`).
  - **Alto en Tablet (`768×1024`):** La sección mide **1315 px** (1.40× el viewport disponible) porque sigue en 2 columnas con `sm:aspect-[4/5]`.
  - **Targets pequeños:** `btn-add-cart` (`32×32 px`), `btn-quick-buy` (`52×32 px`) y píldoras superiores (`29–31 px` de alto) en móvil.
  - Uso de `transition-all duration-300` en `Card.astro` (contra `unslop` / performance).

#### Propuesta de Valor (`src/component/ValueProps.astro`)
- **Qué funciona bien:** Excelente composición asimétrica editorial. El monolito en Zafiro con arco fotográfico en bronce y cifra tabular `+14` sincronizada con el ledger interactivo (`aria-live="polite"`, `aria-pressed`, teclado + hover + tap) es uno de los puntos más altos de craft del sitio.
- **Problemas detectados:**
  - En `1280×800` (Laptop), la sección mide **766 px** frente a **718 px** disponibles (+48 px), superando ligeramente 1 viewport.

#### Galería Patrimonial (`src/component/CarruselPatrimonio.astro`)
- **Qué funciona bien:** Marcos de arco en bronce que iluminan la obra activa, navegación accesible (`role="region"`, `aria-roledescription="carrusel"`, flechas de teclado, `aria-live="polite"` en `01 / 05`), animaciones GPU-friendly (`scaleX`/`opacity`), respeto a `prefers-reduced-motion` y 5 obras patrimoniales reales sin duplicación de imágenes.
- **Problemas detectados:**
  - Indicadores de puntos `.patrimonio-dot` de `28×28 px` y flechas prev/next de `40×40 px` en móvil (`< 44 px`).
  - Desborde vertical leve en `375×812` (`767 px` vs `746 px`, +21 px) y `1280×800` (`731 px` vs `718 px`, +13 px).

#### Cierre Dual (`src/component/ConversionFinal.astro`)
- **Qué funciona bien:** Díptico 50/50 muy equilibrado entre Porcelana (Catálogo) y Zafiro (Encargos), ambos con arcos fotográficos a escala idéntica, metadatos claros (`USD · CUP en vivo`, `Ticket #VL-XXXX`) y CTAs bien diferenciados.
- **Problemas detectados:**
  - Al depender de `.reveal-on-scroll` (`opacity: 0`), en `375×812` la sección entera puede quedar invisible tras un desplazamiento rápido hasta que el `IntersectionObserver` vuelve a evaluarla.

#### Footer (`src/component/Footer.astro`)
- **Qué funciona bien:** Sobrio, limpio y fiel al sistema Zafiro + filete superior en bronce metálico. Buena legibilidad, enlaces con `focus-visible:ring-2` y firma artesanal sin ruido visual.
- **Problemas detectados:** Enlaces de navegación y teléfono/correo miden `18–20 px` de alto (típico en enlaces de texto, aunque en móvil convendría darles `py-1.5 inline-block` para facilitar el toque).

#### CartDrawer & ModalCompraRapida (`CartDrawer.astro`, `ModalCompraRapida.astro`)
- **Qué funciona bien:** Sobresalientes en diseño, UX y accesibilidad. Implementan `role="dialog"`, `aria-modal="true"`, `aria-labelledby`, trapping de foco con `Tab`/`Shift+Tab`, restauración de foco al cerrar, cierre por `Escape` y clic en backdrop, etiquetas `<label for>` en todos los inputs, validación con `aria-invalid` + `role="alert"`, precios en `tabular-nums` que reaccionan a `USD/CUP` (`$42,000 CUP` se ve perfecto en móvil) y comprobante oficial `#VL-XXXX`.
- **Observaciones menores:** El botón de eliminar ítem en `CartDrawer` mide `40×40 px` y los botones `-`/`+` de cantidad `36×36 px` (`h-9 w-9`); elevarlos a `44×44 px` completaría el 10/10 en accesibilidad táctil.

---

### 3.2 Catálogo `/catalogo` (`Heroshop.astro` + `catalogo.astro`)
- **Qué funciona bien:** `Heroshop` es elegante, compacto y muestra conteos reales en vivo (`12 Productos`, `8 Lámparas`, `4 Cristalería`) con firma geométrica de arco emplomado. Los botones de filtro cumplen `min-h-[44px]`, `aria-pressed`, actualizan URL (`?cat=`) y anuncian el conteo con `aria-live="polite"`. El bloque discreto de Encargos al pie está bien jerarquizado sin competir con el catálogo.
- **Problemas detectados:**
  - **Truncamiento de precios en móvil** heredado de `Card.astro` en las 12 tarjetas (`columns-2`).
  - **Desbalance del Masonry en Desktop (`columns-3`):** La columna 1 queda con 3 piezas y deja un espacio vacío de ~450 px abajo a la izquierda frente a las 4 y 5 piezas de las columnas 2 y 3.
  - **Contraste insuficiente (`4.30:1`):** El eyebrow `Apartado de servicios del taller` (`text-ink-subtle` sobre `bg-porcelain-soft`) queda por debajo de WCAG AA `4.5:1`.

---

### 3.3 Ficha de Producto `/producto/2` (`src/pages/producto/[product].astro`)
- **Qué funciona bien:** Excelente página de producto. Layout sticky en escritorio, breadcrumb semántico, cambio fluido entre vista principal y secundaria (tanto por miniaturas como por el botón *"Ver vista encendida"* con activación del marco de bronce `.is-lit`), precio reactivo `USD/CUP`, CTAs generosos (`min-h-[52px]`), ficha técnica tabular (`Ref. VL-002`) y banda de 3 pilares del taller.
- **Problemas detectados:**
  - `#main-image-secondary` se renderiza sin atributo `src` inicial (`data-src` únicamente), reportándose como imagen con `naturalWidth === 0` antes de interactuar.
  - En móvil `375px`, las tarjetas de **Productos relacionados** repiten el truncamiento de precios (`$120 U...`, `$165 U...`) y al ser 3 ítems en `grid-cols-2` dejan una tarjeta huérfana en la segunda fila.
  - La fotografía secundaria actual de `/producto/2` (*Lámpara Colgante Flor de Loto*) muestra una luminaria distinta (araña negra con hojas), lo que resta coherencia al botón *"Vista encendida"*.

---

### 3.4 Encargos `/encargos` (`src/pages/encargos.astro`)
- **Qué funciona bien:** Diseño editorial impecable. Hero en Zafiro con arco fotográfico real, secuencia de proceso en 3 etapas, formulario ejemplarmente accesible (`<fieldset>`, `<legend>`, `<label for>` en todos los campos, `autocomplete`, `inputmode="tel"`, `aria-describedby`, `role="alert"`, comprobante `#ENC-XXXX` con foco programático) y bloque discreto hacia el Catálogo al pie.
- **Problemas detectados:**
  - La etapa `03 Manufactura manual y acabado pulido` quedó invisible (`opacity: 0`) en `375×812` al no disparar `.reveal-on-scroll` durante el scroll rápido.
  - Contraste `4.30:1` (< `4.5:1`) en el eyebrow `Tienda de productos terminados` (`text-ink-subtle` sobre `bg-porcelain-soft`).
  - Los 3 sellos del Hero tienen alturas desiguales (`+14 años` en 1 línea vs `Fabricación manual` e `Iluminación a medida` en 2 líneas).

---

## 4. Listado Priorizado de Errores y Soluciones Recomendadas

| # | Severidad | Problema | Resoluciones | Archivo / Componente | Solución Recomendada |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | **Crítico** | **Precios truncados e ilegibles en tarjetas móviles** (`$120 U...` en USD; `$42,0...`, `$68,2...` en CUP). | `375×812`, `414×896` | `src/component/Card.astro` (L79–L130) | En `< sm`, apilar precio sobre la barra de botones (`flex-col items-stretch gap-2 sm:flex-row sm:items-center sm:justify-between`) y quitar `truncate` del `.price-tag`. |
| 2 | **Alto** | **Clase inválida `bg-sapphire-radial/90` deja el Hero sin fondo Zafiro** + uso de `shadow-2xl` prohibido por marca. | Todas (6) | `src/component/Hero.astro` (L32) | Reemplazar `bg-sapphire-radial/90` por `bg-sapphire/88` (o un gradiente radial explícito con `rgba(15,35,66,0.92)`) y cambiar `shadow-2xl` por `shadow-xl`. |
| 3 | **Alto** | **Incumplimiento de `1 Sección = 1 Viewport`:** `Manufacturas` mide `1315px` en Tablet y `ValueProps` `766px` en Laptop. | `768×1024`, `1280×800` | `src/component/Manufacturas.astro` (L49), `src/component/ValueProps.astro` (L34–L56) | En `Manufacturas`, usar `grid-cols-2 md:grid-cols-4` (o `aspect-square md:aspect-[4/5]`). En `ValueProps`, compactar `py-4 lg:py-6` y `mb-4 lg:mb-6` para caber en `718px` útiles. |
| 4 | **Alto** | **Targets táctiles `< 44×44 px`:** botones de `Card` (`32×32` y `52×32` con `gap-1`), `USD/CUP` (`45×30`), carrito/menú (`40×40`), dots de carrusel (`28×28`). | `375×812`, `414×896` | `Card.astro`, `Nav.astro`, `Manufacturas.astro`, `CarruselPatrimonio.astro` | Elevar botones de `Card` en móvil a `h-10`/`h-11` con `gap-2` (al pasar a fila propia), carrito/hamburguesa a `min-h-[44px] min-w-[44px]`, y dots del carrusel a `min-h-[44px] min-w-[36px]`. |
| 5 | **Alto** | **Elementos `.reveal-on-scroll` pueden quedar en `opacity: 0`** tras scroll rápido o anclas (`ConversionFinal` y paso `03` de `/encargos`). | `375×812`, `414×896` | `src/layout/Layout.astro` (L62–L84) | Cambiar `IntersectionObserver` a `rootMargin: '0px 0px 80px 0px'`, `threshold: 0.01`, y revelar también elementos que ya hayan quedado por encima del viewport (`rect.bottom < window.innerHeight`) en evento `scroll` pasivo o tras `hashchange`. |
| 6 | **Medio** | **Desbalance visual en columna 1 del Masonry** de `/catalogo` (~450 px vacíos al pie izquierdo). | `1280×800`, `1440×900`, `1920×1080` | `src/pages/catalogo.astro` (L68), `src/component/Card.astro` (L56) | Ajustar `max-h-[380px]` en modo `natural` o distribuir los 12 ítems por altura acumulada en 3 columnas flex para nivelar el pie del catálogo. |
| 7 | **Medio** | **Subtítulo `ILUMINACIÓN & VITRALES` parte en 2 líneas** en móvil y tablet. | `375×812`, `768×1024` | `src/component/Nav.astro` (L13–L28) | Añadir `whitespace-nowrap` con `text-[8.5px] tracking-[0.12em] sm:text-[10px] lg:text-[11px]` y usar `flex items-center justify-between` en `md` en lugar de `md:col-span-3`. |
| 8 | **Medio** | **Contraste WCAG AA `< 4.5:1` (`4.30:1`)** en eyebrows `text-ink-subtle` sobre `bg-porcelain-soft`. | Todas (6) | `src/pages/catalogo.astro` (L110), `src/pages/encargos.astro` (L464) | Sustituir `text-ink-subtle` por `text-ink-muted` (`6.87:1`) o `text-gold-dark` (`5.12:1`). |
| 9 | **Medio** | **`<img id="main-image-secondary">` sin atributo `src` inicial** en el DOM de `/producto/2`. | Todas (6) | `src/pages/producto/[product].astro` (L92) | Usar `src` con `loading="lazy"` o añadir `hidden` hasta que se active la vista secundaria (evitando un `<img>` roto en el DOM inicial). |
| 10 | **Medio** | **Sin *Skip Link* de teclado y sin `focus-visible:ring` en enlaces del Nav desktop.** | `768×1024` a `1920×1080` | `src/layout/Layout.astro` (L47), `src/component/Nav.astro` (L34–L56) | Agregar `<a href="#main-content" class="sr-only focus:not-sr-only ...">Saltar al contenido</a>` y `focus-visible:ring-2 focus-visible:ring-cobalt rounded` en los links del `<nav>`. |
| 11 | **Bajo** | **Desalineación vertical de los 3 sellos** en el Hero de `/encargos` (`+14 años` 1 línea vs 2 líneas). | Todas (6) | `src/pages/encargos.astro` (L31–L44) | Homogeneizar el largo del titular de los 3 sellos (ej. `+14 años`, `Hecho a mano`, `Luz a medida`) para alinear las líneas base. |
| 12 | **Bajo** | **Tarjeta huérfana en "Productos relacionados"** en móvil (3 ítems en `grid-cols-2`). | `375×812`, `414×896` | `src/pages/producto/[product].astro` (L14–L16, L324) | Mostrar 4 relacionados en móvil (ocultando el 4º con `sm:hidden` si se mantienen 3 en desktop) o usar scroll horizontal `snap-x` en `< sm`. |
| 13 | **Bajo** | **Foto secundaria de `/producto/2` no corresponde a la Lámpara Flor de Loto encendida.** | Todas (6) | `src/data/productos.json` | Reemplazar `imagen_secundaria` del producto `#2` por una fotografía real de la misma lámpara encendida o retirar la vista secundaria hasta disponer del asset. |
| 14 | **Bajo** | **`transition-all` residuales, copy dispar (`Pedir`/`Hazla Tuya`) y `DESIGN.md` desactualizado.** | Todas (6) | `Card.astro`, `Nav.astro`, `DESIGN.md` | Reemplazar `transition-all` por propiedades explícitas (`transition-[transform,border-color,box-shadow]`), unificar el CTA de `Card` a *"Reservar"* y sincronizar `DESIGN.md` con `BRAND_VITROARTE.md`. |

---

## 5. Evidencias Visuales Capturadas

Todas las capturas representativas fueron generadas con Playwright Chromium en `docker exec n8n-app` y guardadas en `/home/carmay-dev/.gemini/antigravity/brain/755ed5d9-50d7-4583-8bc8-6d3c9a369f2b/`:

- `landing-desktop-1440-hero.png` — Hero Desktop 1440×900 (evidencia de `bg-sapphire-radial/90` transparente)
- `landing-desktop-1440-full.png` — Landing completa Desktop 1440×900
- `landing-laptop-1280-hero.png` — Hero Laptop 1280×800
- `landing-wide-1920-hero.png` — Hero Wide 1920×1080
- `landing-tablet-768-hero.png` — Hero Tablet 768×1024 (subtítulo Nav en 2 líneas)
- `landing-mobile-s-375-hero.png` — Hero Mobile S 375×812
- `landing-mobile-menu-375.png` — Menú móvil desplegado 375×812
- `manufacturas-mobile-375-cup.png` — Manufacturas móvil 375×812 en CUP (precios truncados `$42,0...`)
- `conversion-final-mobile-375.png` — Cierre Dual `ConversionFinal` móvil 375×812
- `cart-drawer-desktop-1440.png` — `CartDrawer` abierto Desktop 1440×900
- `cart-drawer-mobile-375.png` — `CartDrawer` abierto móvil 375×812 en CUP
- `modal-compra-rapida-desktop-1440.png` — `ModalCompraRapida` abierto Desktop 1440×900
- `catalogo-desktop-1440-full.png` — `/catalogo` Masonry 3 columnas Desktop 1440×900
- `catalogo-mobile-375-top.png` — `/catalogo` Hero y filtros móvil 375×812
- `producto-2-desktop-1440-full.png` — `/producto/2` Desktop 1440×900
- `producto-2-mobile-375-full.png` — `/producto/2` móvil 375×812
- `encargos-desktop-1440-full.png` — `/encargos` Desktop 1440×900
- `encargos-mobile-375-full.png` — `/encargos` móvil 375×812 (paso 03 oculto por reveal)
