# Auditoría Experta UI/UX — Panel de Administración de Vitralia (`/admin`)

- **URL auditada:** `https://vitro-arte.vercel.app/admin` (producción en Vercel + backend FastAPI en `https://vitralina-api.72.62.96.82.nip.io`)
- **Fecha:** Diciembre 2026
- **Resoluciones evaluadas (Playwright Chromium en `n8n-app`):** `375×812` (Mobile S), `414×896` (Mobile L), `768×1024` (Tablet), `1280×800` (Laptop), `1440×900` (Desktop), `1920×1080` (Wide)
- **Frameworks de evaluación aplicados:** `BRAND_VITROARTE.md` (*Porcelana, Zafiro y Bronce Metálico Brillante*), *Impeccable* (modo **Operate**), *Unslop*, *Web Interface Guidelines* y *WCAG 2.1 AA / a11y*.
- **Archivos de código inspeccionados (solo lectura):** `src/pages/admin.astro` y `src/scripts/adminApp.js`.

---

## 1. Resumen Ejecutivo

El Panel de Administración de **Vitralia** presenta una **identidad visual sólida y muy bien alineada** con la guía de marca *Porcelana, Zafiro y Bronce Metálico Brillante* (`#F8FAFC`, `#0F2342`, `#1D3E78`, `#D4AF37`), con excelente claridad estructural en escritorio (`1280px–1920px`), cero desbordamiento horizontal del documento (`docOverflow: false` en las 6 resoluciones) y un nuevo flujo de subida de imágenes WebP en el modal de Productos limpio y bien integrado.

Sin embargo, la auditoría multi-resolución y de accesibilidad detectó **brechas importantes en experiencia móvil, accesibilidad de teclado/ARIA y micro-detalles operativos** que reducen la eficacia en pantallas táctiles y con tecnologías de asistencia:

1. **Accesibilidad de Modales y Teclado (Crítico):** Al abrir cualquier modal (`#modal-producto`, `#modal-ticket`, `#modal-encargo`, `#modal-user`, `#modal-confirm`), el foco del teclado permanece en el botón disparador detrás del overlay y `Tab` navega por el fondo (`inModal: false`), sin *focus trap* ni restauración de foco al cerrar.
2. **Gráfico de Ventas cortado en móvil (Alto):** `#chart-sales-container svg` fuerza `min-w-[460px]` con scroll horizontal sin indicador visual; en `375×812` y `414×896` el extremo derecho (donde están las ventas más recientes, ej. `12-27` con `$240 USD`) queda oculto fuera del viewport, haciendo que el gráfico parezca completamente plano (`$0`). Además, sus etiquetas `<text>` se renderizan a **7px**.
3. **Tablas sin adaptación móvil ni pista de scroll (Alto):** En `Órdenes / Tickets`, `Encargos a Medida` y `Usuarios y Clientes`, las tablas de 6–7 columnas ocultan las columnas críticas (`WhatsApp`, `Estado`, `Acciones`) fuera de pantalla en `375px` y `414px`, y fuerzan saltos de línea incómodos en `Código` y `Total`.
4. **Targets táctiles `< 44×44px` generalizados (Alto):** Botones de cierre de modal (`24×36px`), botones de acción en tarjetas de producto y tablas (`24–32px` de alto), nuevos controles de subida WebP (`119×28px` y `<select>` `112×25px`), ítems del drawer (`40px`) y tabs de filtros (`32px`).
5. **Accesibilidad ARIA y Contraste WCAG AA (Alto/Medio):** Ausencia total de `<h1>` visible dentro del dashboard (`#page-title` es `<h2>`), 4 inputs de búsqueda huérfanos sin `<label>` ni `aria-label`, `role="tablist"` sin hijos `role="tab"` en Usuarios, `#toast-container` sin `aria-live="polite"`, y contraste insuficiente (`4.30:1 < 4.5:1`) de `text-ink-subtle` (`#64748B`) sobre `bg-porcelain-soft` (`#EFF4FA`).
6. **Detalles de UX/Copy y Consistencia (Medio):** Footer de `#modal-producto` no pegajoso (*sticky*), ocultando `Guardar Producto` debajo del scroll; `0.0%` de Entrega WhatsApp coloreado en verde éxito; barras del ranking de tendencias dibujando relleno dorado con `Score: 0.0`; texto técnico crudo (`page_view`, `compra_rapida`, `open`, `Failed to fetch`); iconos duplicados en Sidebar (`Encargos` y `Productos`); y uso de `shadow-2xl` prohibido en `BRAND_VITROARTE.md`.

**Calificación Global del Panel `/admin`:** **7.4 / 10** *(Escritorio: 8.3/10 · Tablet: 7.5/10 · Móvil: 6.2/10)*

---

## 2. Tabla de Calificaciones (0–10)

### A. Calificación por Módulo y Resolución

| # | Módulo / Vista | `375×812` (Mob S) | `414×896` (Mob L) | `768×1024` (Tab) | `1280×800` (Lap) | `1440×900` (Desk) | `1920×1080` (Wide) | Promedio |
| :-: | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| 1 | **Pantalla de Login** | 8.0 | 8.2 | 8.5 | 8.8 | 8.8 | 8.8 | **8.5** |
| 2 | **Shell, Sidebar Zafiro y Drawer** | 6.5 | 6.8 | 7.4 | 8.3 | 8.4 | 8.4 | **7.6** |
| 3 | **Resumen y Estadísticas (KPIs + 3 SVGs)** | 5.8 | 6.2 | 7.6 | 8.2 | 8.4 | 8.4 | **7.4** |
| 4 | **Órdenes / Tickets + Modal Detalle** | 5.6 | 5.8 | 7.2 | 8.0 | 8.2 | 8.2 | **7.2** |
| 5 | **Encargos a Medida + Modal Detalle** | 5.8 | 6.0 | 7.2 | 7.8 | 8.0 | 8.0 | **7.1** |
| 6 | **Catálogo de Productos + Modal WebP** | 6.4 | 6.6 | 7.6 | 8.2 | 8.3 | 8.4 | **7.6** |
| 7 | **Tendencias, Telemetría y Auditoría** | 6.2 | 6.5 | 7.4 | 7.9 | 8.0 | 8.0 | **7.3** |
| 8 | **Usuarios y Clientes + Modal Usuario** | 5.8 | 6.0 | 7.2 | 7.8 | 8.0 | 8.0 | **7.1** |
| 9 | **Configuración y Salud del Sistema** | 7.6 | 7.8 | 8.2 | 8.6 | 8.7 | 8.7 | **8.3** |
| — | **Promedio por Resolución** | **6.4** | **6.7** | **7.6** | **8.2** | **8.3** | **8.3** | **7.6** |

*(Penalización transversal por accesibilidad de teclado/focus trap en modales y falta de estados de carga: **−0.2** → **Calificación Final Ponderada: 7.4 / 10**).*

### B. Calificación por Dimensión de Calidad

| Dimensión | Puntaje | Diagnóstico breve |
| :--- | :-: | :--- |
| Identidad de Marca (*Porcelana, Zafiro, Bronce*) | **8.8 / 10** | Paleta, tipografía `Goodnight London Sans` y botones metálicos muy fieles; restan `shadow-2xl` y blobs `blur-3xl`. |
| Layout y Densidad en Desktop (`1280–1920px`) | **8.4 / 10** | Jerarquía clara, `max-w-[1440px]`, cero overflow, buena respiración en cards y grids. |
| Responsividad Móvil (`375–414px`) | **6.1 / 10** | Gráfico de ventas recorta el presente, tablas ocultan acciones, modal de producto muy largo sin footer fijo. |
| Targets Táctiles (`>= 44×44px`) | **5.5 / 10** | Múltiples botones, selects, cerrar modal (`24×36px`) y controles de upload WebP (`25–28px` alto) bajo el umbral. |
| Accesibilidad (WCAG 2.1 AA, ARIA, Teclado) | **5.8 / 10** | Sin focus trap en modales, sin `<h1>` en dashboard, 4 inputs huérfanos, `tablist` inválido, contraste `4.30:1` en `text-ink-subtle` sobre `porcelain-soft`. |
| Microcopy, Estados Vacíos y Feedback | **7.2 / 10** | Sin skeletons de carga, fuga de strings técnicos (`page_view`, `compra_rapida`, `open`, `Failed to fetch`). |

---

## 3. Evaluación Detallada Vista por Vista

### 1. Pantalla de Login (`#login-view`) — **8.5 / 10**
- **Aciertos:** Centrado limpio, excelente contraste de marca sobre `bg-sapphire-radial`, tabs `Usuario y Contraseña` / `Clave Maestra API` con `role="tablist"` y `role="tab"` + `aria-selected` correctamente implementados, y botón temporal `Entrar sin usuario (Acceso rápido)` bien diferenciado visualmente con advertencia contextual.
- **Problemas detectados:**
  - `shadow-2xl` en la tarjeta principal contradice la regla de `BRAND_VITROARTE.md` (*"no usar sombras hipertrofiadas (`shadow-2xl`)"*).
  - Dos blobs decorativos `blur-3xl` (`bg-gold/10`, `bg-cobalt/30`) en el fondo (señal menor de *Unslop*).
  - En móvil (`375×812`): `#btn-quick-login` mide `38px` de alto (`<44px`), los inputs `42px` (`<44px`) y el enlace `← Volver a la tienda` solo `16px` de alto táctil.
  - Los tabs carecen de `aria-controls` y los formularios no llevan `role="tabpanel"`.
  - `#login-api-indicator` expone la URL técnica truncada `API: vitralina-api.72.62.96.82....` al pie del login.

### 2. Shell, Sidebar Zafiro y Drawer Móvil (`#admin-sidebar`, `header`) — **7.6 / 10**
- **Aciertos:** Proporciones reales de app (`w-72` / `288px` sidebar + contenido fluido `max-w-[1440px]`), header sticky con backdrop blur y píldora de estado WhatsApp en `sm+`, cierre de drawer por botón, backdrop y tecla `Escape`.
- **Problemas detectados:**
  - **Sin `<h1>` visible en el dashboard:** `#page-title` es `<h2>` mientras `#login-view h1` está en `display: none`. Rompe la jerarquía de encabezados para lectores de pantalla.
  - **Iconos duplicados:** `Encargos a Medida` y `Catálogo de Productos` usan dos iconos de cubo 3D casi idénticos, dificultando el escaneo rápido.
  - **Indicador activo con recorte visual:** `.nav-item.is-active` usa `box-shadow: inset 3px 0 0 #d4af37` sobre `rounded-xl`, generando una línea vertical dorada cortada de forma abrupta en la curvatura de la esquina izquierda.
  - **Solapamiento del Toast sobre el Drawer móvil:** `#toast-container` (`z-[60]`, `bottom-4 right-4`) cubre los botones `Ver Tienda` y `Cerrar Sesión` al abrir el menú lateral en `375×812`.
  - **Targets táctiles en Drawer:** `#btn-close-sidebar` mide `36×36px`, los `.nav-item` miden `40px` de alto, y `Ver Tienda` / `Cerrar Sesión` miden `34px`.
  - **Animación no específica:** `.nav-item` aplica `transition-all` en lugar de `transition-colors`.
  - **Píldora de WhatsApp oculta en móvil (`hidden sm:inline-flex`):** En `375×812` y `414×896` el operador pierde la visibilidad rápida del estado de WhatsApp en el header.

### 3. Resumen y Estadísticas (`[data-section="overview"]`) — **7.4 / 10**
- **Aciertos:** Grilla KPI limpia (1 col móvil, 2 cols tablet, 3 cols desktop) con `tabular-nums`, selector de período (`7 / 30 / 90 días`), 3 gráficos SVG nativos sin dependencias y bloques de resumen de moneda y WhatsApp.
- **Problemas detectados:**
  - **Crítico/Alto en Móvil — Gráfico de Ventas oculta los datos recientes:** `#chart-sales-container svg` tiene `min-w-[460px]` dentro de `overflow-x-auto`. En `375×812` (contenedor `301px`), el scroll inicia en `scrollLeft = 0` (`11-28` a `12-13`), dejando completamente fuera de vista el pico real de `$240 USD` del `12-27` sin ningún indicador visual de scroll horizontal. Además, sus `<text>` se escalan a **7px** de altura real.
  - **Color semántico incorrecto en KPI:** `#kpi-wa-rate` tiene clase fija `text-status-success` (verde esmeralda) incluso cuando el valor es **`0.0%`**, transmitiendo una falsa señal positiva.
  - **Jerga técnica en Embudo SVG:** La primera barra muestra `Visitas (page_view)` en lugar de `Visitas a la tienda`.
  - **Etiquetas SVG pequeñas en móvil:** En `375×812`, `Distribución de Órdenes` y `Embudo` escalan el texto a `10px`.
  - **Contraste en cajas inferiores (`#currency-breakdown-box`, `#wa-health-box`):** `text-ink-subtle` (`#64748B`) sobre `bg-porcelain-soft` (`#EFF4FA`) mide **4.30:1** (por debajo de 4.5:1 AA). Además, `#wa-health-box` imprime `"open"` en inglés crudo.
  - **Selector de período `< 44px`:** Los botones `7 días`, `30 días`, `90 días` miden ~`30px` de alto.

### 4. Órdenes / Tickets (`[data-section="tickets"]` + `#modal-ticket`) — **7.2 / 10**
- **Aciertos:** Filtros combinables (búsqueda, estado, moneda), cambio de estado inline, exportación CSV con un clic y modal de detalle estructurado con notas internas y reenvío de WhatsApp.
- **Problemas detectados:**
  - **Tabla inutilizable sin descubrir scroll en móvil (`375–414px`):** Solo caben 4 de 7 columnas; `WhatsApp`, `Estado` y `Acciones` (`Ver Detalle`) quedan ocultas a la derecha. Los códigos (`VL-TEST2`) y montos (`$120 USD`) se parten en 3–4 líneas.
  - **Redundancia visual en columna Total:** Cuando la orden es en USD, muestra `$120 USD` arriba y `$120 USD · USD` debajo.
  - **Input de búsqueda huérfano:** `#tickets-search` no tiene `<label>` ni `aria-label`.
  - **Modal `#modal-ticket`:**
    - Sin *focus trap* ni foco inicial al abrir.
    - Botón cerrar `✕` mide `24×36px` y usa glifo Unicode en vez de icono SVG.
    - Labels del bloque resumen (`Cliente`, `Teléfono`, `Total`, `Origen / Moneda`) fallan contraste (**4.30:1** sobre `#EFF4FA`).
    - Muestra `compra_rapida · USD` (snake_case crudo del backend).
    - Botones del footer (`Reenviar WhatsApp`, `Eliminar Orden`, `Guardar Notas`) miden `32px` de alto.

### 5. Encargos a Medida (`[data-section="encargos"]` + `#modal-encargo`) — **7.1 / 10**
- **Aciertos:** Consistencia total con la vista de Tickets; estado vacío claro cuando no hay registros.
- **Problemas detectados:**
  - Mismos problemas de tabla en móvil (`375–414px`), input `#encargos-search` huérfano sin `aria-label`, y modal `#modal-encargo` sin *focus trap* con botón cerrar `24×36px`.
  - **Manejo de error en red:** Cuando falla el `fetch`, muestra el error nativo en inglés `"Failed to fetch"` en un toast rojo sin botón de reintento y deja la tabla con el mensaje engañoso *"No se encontraron encargos con los filtros actuales"*.

### 6. Catálogo de Productos (`[data-section="productos"]` + `#modal-producto` con Upload WebP) — **7.6 / 10**
- **Aciertos:** Excelente grid responsive de tarjetas (1/2/3 cols), doble precio USD + CUP en tiempo real, badges claros de categoría/disponibilidad/destacado. El nuevo módulo **Upload WebP** desplegado en producción (`#prod-dropzone-1/2`, selector `Auto Masonry / 4:5 / 1:1 / 4:3`, preview en vivo y campo URL manual preservado) está visualmente muy bien integrado y sin overflow en `375px` ni `1440px`.
- **Problemas detectados:**
  - **Footer del modal no pegajoso (`#producto-form`):** En `1440×900` (`formScrollH: 854` vs `formClientH: 758`) y especialmente en `375×812` (`formScrollH: 1403` vs `formClientH: 677`), los botones `Cancelar` y `Guardar Producto` quedan ocultos al final del scroll interno del formulario.
  - **Targets táctiles muy pequeños en el nuevo Upload WebP:** `#prod-upload-btn-1/2` miden `119×28px` y `#prod-aspect-1/2` miden `112×25px`. Además, las zonas `#prod-dropzone-1/2` no son activables por clic completo ni accesibles por teclado.
  - **Recorte de luminarias verticales en tarjetas:** `h-44 object-cover` corta la parte superior/inferior de lámparas altas (ej. *Lámpara de Mesa Zafiro*, *Aplique Mural Bronce & Cristal*).
  - **Targets en tarjetas de producto:** `Marcar Vendido`, `Editar`, `Eliminar` miden `28–30px` de alto (`49` targets `<44px` detectados en la vista de catálogo).
  - **Input `#productos-search` huérfano** sin `<label>` ni `aria-label`.
  - **Glifo Unicode `★`** en el badge `★ Destacado` en lugar de icono SVG consistente.
  - **Toast en móvil** solapa la parte inferior del modal abierto (`375×812`).

### 7. Tendencias, Telemetría y Log de Auditoría (`[data-section="tendencias"]`) — **7.3 / 10**
- **Aciertos:** Excelente combinación de ranking de tendencia con barra de score, tabla de telemetría en vivo filtrable y log de auditoría con cabeceras sticky (`max-h-[420px]`).
- **Problemas detectados:**
  - **Barras engañosas con Score `0.0`:** En `renderTrendingList`, `Math.max(4, Math.round(...))` dibuja una barra dorada del `4%` incluso cuando `trend_score === 0` (ítems #3 a #12). Debe ser `0%` cuando el score es `0`.
  - **Alineación irregular en métricas del ranking:** Los contadores a la derecha (`0 vend.`, `$0 USD`, `0 vistas`, `0 carrito`) carecen de anchos fijos, rompiendo la alineación vertical en columna cuando un producto tiene `$240 USD` frente a `$0 USD`.
  - **Tablas de Telemetría y Auditoría en móvil:** Ocultan columnas (`Sesión`, `Fecha`) con scroll horizontal no señalizado y texto de `11–12px`.
  - **Filtros `< 44px`:** `#trending-days` y `#telemetry-filter-type` miden ~`30px` de alto.

### 8. Usuarios y Clientes (`[data-section="usuarios"]` + `#modal-user`) — **7.1 / 10**
- **Aciertos:** Separación clara entre *Equipo Administrativo* y *Directorio de Clientes*, botón `+ Nuevo Usuario` oculto contextualmente al pasar a Clientes, modal de usuario conciso y validado.
- **Problemas detectados:**
  - **Violación ARIA en Subtabs:** El contenedor tiene `role="tablist"`, pero sus botones `.users-subtab-btn` carecen de `role="tab"`, `aria-selected` y `aria-controls`.
  - **Botones de acción muy pequeños:** `Desactivar`, `Editar`, `Eliminar` tienen `py-1` (~`24px` de alto), críticos para uso táctil y propensos a errores al lado de `Eliminar`.
  - **Tablas sin adaptación móvil** en `375×812` y `414×896` (ocultan `Estado`, `Último acceso`, `Acciones`).
  - **Input `#clients-search` huérfano** sin `aria-label`.
  - **Modal `#modal-user`:** Sin *focus trap*, botón cerrar `24×36px`, inputs de `38px` y botones de `36px`.

### 9. Configuración y Salud del Sistema (`[data-section="config"]`) — **8.3 / 10**
- **Aciertos:** Es la vista más limpia y consistente del dashboard; layout 2+1 equilibrado en desktop y apilado limpio en móvil/tablet; todos los inputs tienen `<label for="...">` asociados correctamente.
- **Problemas detectados:**
  - **Texto crudo en Salud de WhatsApp:** La tarjeta `WHATSAPP BAILEYS` muestra `"open"` sin traducir/formatear.
  - **Contraste bajo en metadato URL:** La URL técnica `https://vitralina-api...` usa `text-ink-subtle` (`#64748B`) a `11px` sobre `bg-teal-50/70` (bajo contraste y truncada).
  - **Ausencia de estado de carga / confirmación de impacto:** Al guardar una nueva tasa CUP, no indica cuántos productos verán actualizado su precio en vivo ni muestra spinner en el botón.

---

## 4. Listado Priorizado de Errores y Mejoras

| ID | Severidad | Resolución afectada | Archivo / Selector exacto | Problema detectado (evidencia) | Solución recomendada |
| :-: | :-: | :--- | :--- | :--- | :--- |
| **C1** | **Crítico** | Todas (`375–1920px`) | `src/scripts/adminApp.js` (`openModal`, `closeModal`) · `.admin-modal` | Al abrir cualquier modal, el foco permanece detrás del overlay (`modalFocusOnOpen: "btn-new-producto"`) y `Tab` navega fuera del modal (`inModal: false`). Incumple WCAG 2.1.2 / 2.4.3. | Implementar gestión de foco en `openModal`/`closeModal`: guardar `lastFocusedElement`, mover foco al primer control interactivo del modal, atrapar `Tab`/`Shift+Tab` dentro del modal y restaurar foco al cerrar. |
| **A1** | **Alto** | `375×812`, `414×896` | `src/scripts/adminApp.js` (`renderSalesChartSvg`) · `#chart-sales-container svg` | `min-w-[460px]` con scroll inicial en `0` oculta el extremo derecho (fechas recientes con ventas reales) sin aviso visual, y escala `<text>` a **7px**. | En móvil (`<640px`), renderizar los últimos 7–10 días sin `min-w` fijo (o auto-scrollear `container.scrollLeft = container.scrollWidth` tras renderizar + añadir degradado indicador de scroll y `font-size >= 11px`). |
| **A2** | **Alto** | `375×812`, `414×896` | `src/pages/admin.astro` (`#tickets-tbody`, `#encargos-tbody`, `#users-tbody`, `#clients-tbody`) | Tablas de 6–7 columnas ocultan `WhatsApp`, `Estado` y `Acciones` fuera del viewport móvil y parten códigos/montos en 3–4 líneas. | Implementar vista de **tarjetas apiladas** en `<768px` (o `md:table` + cards móviles) mostrando Código, Cliente, Total, Estado y botón `Ver Detalle` a ancho completo, o añadir barra/sombra indicadora de scroll horizontal. |
| **A3** | **Alto** | Todas (`375–1920px`) | `src/pages/admin.astro` (`#page-title`, `#dashboard-view`) | No existe ningún `<h1>` visible cuando el usuario está autenticado (`#page-title` es `<h2>`). | Cambiar `#page-title` a `<h1>` (y ajustar el título del login o marcar `#login-view` con `hidden` / `inert` correctamente). |
| **A4** | **Alto** | Todas (`375–1920px`) | `src/pages/admin.astro` (`#tickets-search`, `#encargos-search`, `#productos-search`, `#clients-search`) | 4 inputs `type="search"` huérfanos sin `<label>` ni `aria-label` (solo `placeholder`). | Añadir `aria-label` descriptivo (o `<label class="sr-only">`) a cada campo de búsqueda. |
| **A5** | **Alto** | Todas (`375–1920px`) | `src/pages/admin.astro` (`.users-subtab-btn` dentro de `[role="tablist"]`) | Contenedor `role="tablist"` sin hijos `role="tab"` ni `aria-selected`. | Añadir `role="tab"`, `aria-selected="true/false"` y `aria-controls="subview-team/clients"` a `.users-subtab-btn` y `role="tabpanel"` a `#subview-team` / `#subview-clients`. |
| **A6** | **Alto** | `375×812`, `414×896`, `768×1024` | `src/pages/admin.astro` (`[data-close-modal]`, `#prod-upload-btn-1/2`, `#prod-aspect-1/2`, botones de acción en tablas/cards) | Targets táctiles muy por debajo de `44×44px`: cerrar modal (`24×36px`), upload WebP (`28px` alto), select aspecto (`25px` alto), acciones de usuarios (`24px` alto), acciones de producto (`28px` alto). | Elevar altura mínima táctil a `min-h-[44px] min-w-[44px]` en botones de cierre, acciones principales y controles en `<1024px` (en desktop `min-h-[36px]` es aceptable en tablas densas, pero nunca `24px`). Reemplazar `✕` por SVG `20×20` centrado en botón `44×44px`. |
| **A7** | **Alto** | `375×812`, `414×896`, `1440×900` | `src/pages/admin.astro` (`#modal-producto`, `#producto-form`) | El footer de acciones (`Cancelar` / `Guardar Producto`) está dentro del área con scroll del formulario (`formScrollH: 1403px` en móvil), obligando a scrollear todo el formulario para guardar. | Extraer el footer fuera del contenedor scrollable (usar `form` como `flex-1 flex flex-col min-h-0`, campos en `flex-1 overflow-y-auto` y footer `shrink-0 border-t bg-white px-6 py-4`). |
| **M1** | **Medio** | Todas (`375–1920px`) | `src/pages/admin.astro` & `src/scripts/adminApp.js` (`text-ink-subtle` sobre `bg-porcelain-soft`) | Contraste de **4.30:1** (`#64748B` sobre `#EFF4FA`), incumpliendo WCAG AA (`4.5:1`) en labels de `#modal-ticket`, `#modal-encargo`, `#currency-breakdown-box` y `#wa-health-box`. | Usar `text-ink-muted` (`#475569`, contraste **6.86:1** sobre `#EFF4FA`) en etiquetas de texto pequeño sobre fondos `bg-porcelain-soft`. |
| **M2** | **Medio** | Todas (`375–1920px`) | `src/pages/admin.astro` (`#kpi-wa-rate`) | Muestra `0.0%` de Entrega WhatsApp en verde éxito (`text-status-success`), generando una señal semántica falsa. | Aplicar color dinámico desde `adminApp.js`: `text-status-success` (`>=80%`), `text-amber-700` (`50–79%`), `text-status-error` (`<50%`) o `text-ink-muted` cuando no hay envíos. |
| **M3** | **Medio** | Todas (`375–1920px`) | `src/scripts/adminApp.js` (`renderTrendingList`) | Barra de progreso usa `Math.max(4, ...)` y pinta barra dorada visible incluso cuando `trend_score === 0`. Además, las columnas de métricas a la derecha no alinean verticalmente. | Si `score <= 0`, renderizar `width: 0%`. Aplicar `grid grid-cols-4 gap-2 sm:w-72 text-right` a las métricas para alineación columnar exacta. |
| **M4** | **Medio** | Todas (`375–1920px`) | `src/pages/admin.astro` (`#toast-container`) · `src/scripts/adminApp.js` (`showToast`, `loadSectionData`) | El toast carece de `role="status"` / `aria-live="polite"`, solapa el footer del drawer y modales en móvil, y expone errores crudos (`"Failed to fetch"`). Tampoco existen skeletons/spinners al cambiar de sección. | Añadir `role="status" aria-live="polite"` a `#toast-container`, posicionarlo arriba en móvil (`top-4 sm:top-auto sm:bottom-4`), traducir errores de red a español con botón *"Reintentar"*, y mostrar skeletons de carga en `loadSectionData`. |
| **M5** | **Medio** | Todas (`375–1920px`) | `src/scripts/adminApp.js` (`renderFunnelSvg`, `openTicketDetailModal`, `loadConfig`, `renderTicketsTable`) | Strings técnicos sin formatear: `Visitas (page_view)`, `compra_rapida`, `open`, y redundancia `$120 USD · USD` en columna Total de Tickets. | Mapear a etiquetas legibles en español (`Visitas a la tienda`, `Compra rápida`, `Sesión conectada`) y omitir la línea secundaria de USD cuando `t.moneda === 'USD'`. |
| **M6** | **Medio** | Todas (`375–1920px`) | `src/pages/admin.astro` (`#admin-sidebar` iconos y `.nav-item.is-active`) | `Encargos a Medida` y `Catálogo de Productos` repiten el mismo icono de cubo 3D. El `inset 3px 0 0 #d4af37` en `.is-active` se recorta feo contra `rounded-xl`. | Usar un icono de regla/escuadra o compás artesanal para *Encargos a Medida*, y reemplazar `inset 3px` por un pseudo-elemento `::before` redondeado (`h-5 w-1 rounded-full bg-gold`) o borde sutil completo `border-gold/35`. |
| **M7** | **Medio** | Todas (`375–1920px`) | `src/scripts/adminApp.js` (`renderProductosGrid`) | Las fotos de luminarias altas en `h-44 object-cover` sufren recorte superior/inferior. | Usar `aspect-[4/3]` o `h-48` con `object-contain bg-porcelain-soft p-2` (o `object-cover object-center` adaptado al modo `aspect_ratio`) para no mutilar lámparas verticales. |
| **M8** | **Medio** | `375–1920px` | `src/pages/admin.astro` (`#prod-dropzone-1/2`) | La zona drag & drop no responde al clic en toda su área ni es navegable por teclado (solo el pequeño botón interno abre el selector). | Hacer que todo `#prod-dropzone-1/2` sea un `<label for="prod-file-1">` o `role="button" tabindex="0"` con foco visible para abrir el selector al hacer clic o pulsar `Enter`/`Space`. |
| **B1** | **Bajo** | Todas | `src/pages/admin.astro` (`shadow-2xl`, `blur-3xl`, `transition-all`) | `shadow-2xl` en Login y 5 modales infringe `BRAND_VITROARTE.md`; `.nav-item` usa `transition-all`; `blur-3xl` en Login es relleno decorativo (*Unslop*). | Sustituir `shadow-2xl` por sombra suave neutra (`shadow-lg` / `shadow-xl` con borde `border-porcelain-border`), cambiar `transition-all` a `transition-colors`, y simplificar los blobs del login. |
| **B2** | **Bajo** | Todas | `src/pages/admin.astro` (labels `uppercase tracking-wider`, `★ Destacado`) | Uso masivo de `uppercase tracking-wider` en formularios/KPIs (fatiga de escaneo en dashboards *Operate* según *Unslop*) y estrella Unicode `★`. | Pasar etiquetas de formularios y KPIs a *Sentence case* (`text-xs font-medium text-ink-muted`), reservando mayúsculas solo a encabezados de tabla si se desea, y sustituir `★` por un SVG de estrella `12×12`. |
| **B3** | **Bajo** | `375×812`, `414×896` | `src/pages/admin.astro` (`#header-wa-pill`) | Oculta el estado de WhatsApp en móvil (`hidden sm:inline-flex`). | Mostrar al menos un indicador compacto (`dot` + icono o `WA`) en móvil con `aria-label` del estado. |

---

## 5. Checklist de Cumplimiento de Estándares

- [x] **Coherencia cromática de marca (*Porcelana, Zafiro, Bronce Metálico*):** Cumple en un 90% (solo corregir `shadow-2xl`).
- [x] **Cero overflow horizontal del documento (`scrollWidth <= innerWidth`):** Cumple en las 6 resoluciones (`375px` a `1920px`).
- [x] **WebP Upload UI desplegado y funcional visualmente:** Verificado en vivo en `#modal-producto` (`375×812` y `1440×900`).
- [x] **Cierre de modales con tecla `Escape` y clic en backdrop:** Verificado en vivo (`modalClosedByEsc: true`).
- [x] **Cifras tabulares (`tabular-nums`) en KPIs, precios y tablas:** Correctamente aplicado.
- [ ] **Focus trap y gestión de foco en modales (WCAG 2.1 AA):** Pendiente (**C1**).
- [ ] **Jerarquía de encabezados con `<h1>` único visible:** Pendiente (**A3**).
- [ ] **Inputs de búsqueda con nombre accesible (`<label>` / `aria-label`):** Pendiente (**A4**).
- [ ] **Targets táctiles `>= 44×44px` en controles móviles y modales:** Pendiente (**A6**).
- [ ] **Contraste WCAG AA `>= 4.5:1` en todos los textos sobre `porcelain-soft`:** Pendiente (**M1**).
- [ ] **Gráfico de ventas y tablas legibles sin datos críticos ocultos en móvil:** Pendiente (**A1**, **A2**).

---

*Auditoría completada con Playwright (Chromium headless en contenedor `n8n-app`) e inspección visual directa de capturas en todas las resoluciones objetivo.*
