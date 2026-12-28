# Plan Maestro de Correcciones UI/UX y Accesibilidad — Vitralia

**Objetivo:** Erradicar el 100% de los **33 hallazgos** detectados en [REPORTE_UIUX_STOREFRONT.md](./REPORTE_UIUX_STOREFRONT.md) y [REPORTE_UIUX_ADMIN.md](./REPORTE_UIUX_ADMIN.md) para alcanzar el estándar máximo (**9.5–10 / 10**) en las 6 resoluciones (`375×812`, `414×896`, `768×1024`, `1280×800`, `1440×900`, `1920×1080`).

---

## Bloque A — Storefront Público (`fix-storefront`, 14 ítems)

| ID | Sev. | Problema | Archivo(s) | Solución Exacta | Estado |
| :-: | :-: | :--- | :--- | :--- | :-: |
| **S-01** | Crítico | Precios truncados e ilegibles en tarjetas móviles (`$120 U...`, `$42,0...` en CUP). | `src/component/Card.astro` | En `< sm`, apilar precio completo (sin `truncate`) sobre la barra de acciones (`flex-col items-stretch gap-2 sm:flex-row sm:items-center sm:justify-between`). | `[x]` |
| **S-02** | Alto | Clase inválida `bg-sapphire-radial/90` deja el Hero sin fondo Zafiro + `shadow-2xl` prohibido por marca. | `src/component/Hero.astro` | Sustituir por gradiente radial zafiro explícito con opacidad `0.92–0.96`, cambiar `shadow-2xl` → `shadow-xl`, y CTAs `min-h-[44px]`. | `[x]` |
| **S-03** | Alto | `1 Sección = 1 Viewport` roto en Tablet (`Manufacturas` 1315px), Laptop (`ValueProps` 766px) y Mobile S (`Carrusel` +21px). | `Manufacturas.astro`, `ValueProps.astro`, `CarruselPatrimonio.astro` | `Manufacturas`: `grid-cols-2 md:grid-cols-4` con altura contenida. `ValueProps`: compactar padding/márgenes en `lg/xl`. `Carrusel`: ajustar padding móvil/laptop. | `[x]` |
| **S-04** | Alto | Targets táctiles `< 44×44px` en móvil (`Card`, `Nav`, `Carrusel`, `CartDrawer`, `Footer`). | `Card.astro`, `Nav.astro`, `CarruselPatrimonio.astro`, `CartDrawer.astro`, `Footer.astro` | Elevar todos los controles táctiles a `min-h-[44px]` (`min-w-[44px]` en iconos) con separación `gap-2` y `py-1.5` en enlaces de footer móvil. | `[x]` |
| **S-05** | Alto | `.reveal-on-scroll` deja secciones invisibles (`opacity: 0`) en scroll rápido o anclas en móvil. | `src/layout/Layout.astro` | `rootMargin: '0px 0px 80px 0px'`, `threshold: 0.01`, más barrido pasivo en `scroll`/`hashchange` revelando todo elemento visible o ya pasado por encima del viewport. | `[x]` |
| **S-06** | Medio | Desbalance del Masonry en `/catalogo` (~450px vacíos en columna 1 desktop). | `src/pages/catalogo.astro`, `src/component/Card.astro` | Balancear las 3 columnas en desktop (3 columnas flex equilibradas o `max-h-[380px]` controlado) manteniendo proporción natural sin recortes agresivos. | `[x]` |
| **S-07** | Medio | Subtítulo `ILUMINACIÓN & VITRALES` parte en 2 líneas en `375px` y `768px`. | `src/component/Nav.astro` | Aplicar `whitespace-nowrap` y layout `flex items-center justify-between` limpio en `md`. | `[x]` |
| **S-08** | Medio | Contraste `4.30:1` (< 4.5:1 AA) en eyebrows `text-ink-subtle` sobre `bg-porcelain-soft`. | `src/pages/catalogo.astro`, `src/pages/encargos.astro` | Cambiar a `text-ink-muted` (`6.87:1`). | `[x]` |
| **S-09** | Medio | `<img id="main-image-secondary">` sin `src` inicial (`naturalWidth === 0`). | `src/pages/producto/[product].astro` | Marcar `hidden` hasta que se active la vista secundaria (o cargar `src` con `loading="lazy"`). | `[x]` |
| **S-10** | Medio | Sin *Skip Link* y sin `focus-visible:ring` explícito en links del Nav desktop. | `src/layout/Layout.astro`, `src/component/Nav.astro` | Añadir skip link `<a href="#main-content" class="sr-only focus:not-sr-only ...">`, `id="main-content"` y `focus-visible:ring-2 focus-visible:ring-cobalt`. | `[x]` |
| **S-11** | Bajo | Sellos del Hero en `/encargos` con alturas desiguales (1 línea vs 2 líneas). | `src/pages/encargos.astro` | Homogeneizar titulares (`+14 años`, `Hecho a mano`, `Luz a medida`) en 1 línea uniforme. | `[x]` |
| **S-12** | Bajo | Tarjeta huérfana en "Productos relacionados" en móvil (3 ítems en `grid-cols-2`). | `src/pages/producto/[product].astro` | Cargar 4 relacionados y ocultar el 4º en `sm:hidden` para cerrar 2×2 perfecto en móvil y 3 columnas en desktop. | `[x]` |
| **S-13** | Bajo | Foto secundaria de `/producto/2` no corresponde a *Lámpara Colgante Flor de Loto*. | `src/data/productos.json` | Alinear `imagen_secundaria` del producto `#2` con una vista coherente o dejarla vacía hasta tener el asset real encendido. | `[x]` |
| **S-14** | Bajo | `transition-all` residuales y copy dispar (`Pedir` / `Hazla Tuya`). | `src/component/Card.astro`, `src/component/Nav.astro` | Reemplazar `transition-all` por propiedades explícitas y unificar CTA de `Card` a *"Reservar"*. | `[x]` |

---

## Bloque B — Panel de Administración `/admin` (`fix-admin`, 19 ítems)

| ID | Sev. | Problema | Archivo(s) | Solución Exacta | Estado |
| :-: | :-: | :--- | :--- | :--- | :-: |
| **A-C1** | Crítico | Modales sin gestión de foco ni *focus trap* (`Tab` escapa al fondo). | `src/scripts/adminApp.js` | Implementar `trapFocus` (`Tab`/`Shift+Tab`), foco inicial al abrir y restauración de `lastFocusedElement` al cerrar en los 5 modales. | `[x]` |
| **A-01** | Alto | Gráfico SVG de ventas en móvil (`375–414px`) recorta ventas recientes a la derecha y escala texto a `7px`. | `src/scripts/adminApp.js` | Adaptar `viewBox` en móvil (últimos 7–10 días sin `min-w` excesivo o auto-scroll a la derecha con indicador visual) y `font-size >= 11px` legible. | `[x]` |
| **A-02** | Alto | Tablas de 6–7 cols en móvil ocultan `WhatsApp`, `Estado` y `Acciones`. | `src/pages/admin.astro`, `src/scripts/adminApp.js` | Renderizar tarjetas apiladas dedicadas en `< md` (`md:hidden`) para `Tickets`, `Encargos`, `Usuarios` y `Clientes` mostrando toda la información y botones a ancho completo. | `[x]` |
| **A-03** | Alto | Sin `<h1>` visible dentro del dashboard autenticado. | `src/pages/admin.astro` | Cambiar `#page-title` a `<h1>` y gestionar correctamente visibilidad del login. | `[x]` |
| **A-04** | Alto | 4 inputs `type="search"` huérfanos sin `<label>` ni `aria-label`. | `src/pages/admin.astro` | Añadir `aria-label` descriptivo a `#tickets-search`, `#encargos-search`, `#productos-search`, `#clients-search`. | `[x]` |
| **A-05** | Alto | `role="tablist"` en Usuarios sin `role="tab"`, `aria-selected` ni `role="tabpanel"`. | `src/pages/admin.astro`, `src/scripts/adminApp.js` | Añadir roles ARIA completos y sincronizar `aria-selected` al alternar subtabs. | `[x]` |
| **A-06** | Alto | Targets táctiles `< 44×44px` en cerrar modal (`24×36`), upload WebP (`25–28px`), acciones de producto/usuario y drawer. | `src/pages/admin.astro`, `src/scripts/adminApp.js` | Elevar targets táctiles a `min-h-[44px]` (`44×44px` en botones icono/cerrar con SVG `20×20` en lugar de `✕`), controles Upload WebP `min-h-[44px]` y botones de tarjetas/tablas `min-h-[40px] sm:min-h-[36px]`. | `[x]` |
| **A-07** | Alto | Footer de `#modal-producto` no pegajoso (`Cancelar`/`Guardar` ocultos bajo scroll de 1403px). | `src/pages/admin.astro` | Reestructurar el modal con `form` `flex-1 flex flex-col min-h-0`, cuerpo `flex-1 overflow-y-auto` y footer `shrink-0 sticky bottom-0 bg-white border-t`. | `[x]` |
| **A-M1** | Medio | Contraste `4.30:1` (`text-ink-subtle` sobre `bg-porcelain-soft`). | `src/pages/admin.astro`, `src/scripts/adminApp.js` | Sustituir por `text-ink-muted` (`6.86:1`) en todos los labels sobre `bg-porcelain-soft`. | `[x]` |
| **A-M2** | Medio | `#kpi-wa-rate` en verde éxito aunque marque `0.0%`. | `src/scripts/adminApp.js` | Color semántico dinámico según porcentaje (`>=80%` verde, `50–79%` ámbar, `<50%` rojo, sin envíos neutro). | `[x]` |
| **A-M3** | Medio | Barras de tendencias muestran relleno dorado con `Score: 0.0` y columnas mal alineadas. | `src/scripts/adminApp.js` | `width: 0%` cuando `score <= 0` y `grid grid-cols-4` fijo para métricas alineadas en columna. | `[x]` |
| **A-M4** | Medio | Toast sin `aria-live`, solapa drawer/modal en móvil, errores `"Failed to fetch"` en inglés y sin skeletons de carga. | `src/pages/admin.astro`, `src/scripts/adminApp.js` | `role="status" aria-live="polite"`, posición `top-4 sm:top-auto sm:bottom-4`, traducción de errores de red con botón Reintentar, y estado visual de carga al cambiar sección. | `[x]` |
| **A-M5** | Medio | Strings técnicos crudos (`page_view`, `compra_rapida`, `open`) y redundancia `$120 USD · USD`. | `src/scripts/adminApp.js` | Etiquetas humanas en español (`Visitas a la tienda`, `Compra rápida`, `Sesión conectada`) y ocultar línea duplicada de USD. | `[x]` |
| **A-M6** | Medio | Icono cubo duplicado en Sidebar + `inset 3px` recortado en `.nav-item.is-active`. | `src/pages/admin.astro` | Icono de escuadra/compás distinto para *Encargos a Medida* y borde/indicador activo limpio sin recorte. | `[x]` |
| **A-M7** | Medio | Recorte de lámparas altas en tarjetas de `Catálogo de Productos` (`h-44 object-cover`). | `src/scripts/adminApp.js` | Usar `h-48 object-contain bg-porcelain-soft p-2` para mostrar cada luminaria completa sin mutilar. | `[x]` |
| **A-M8** | Medio | Zonas `#prod-dropzone-1/2` no clicables completas ni accesibles por teclado. | `src/pages/admin.astro`, `src/scripts/adminApp.js` | Convertirlas en áreas interactivas con `role="button" tabindex="0"`, foco visible y activación por clic / `Enter` / `Space`. | `[x]` |
| **A-B1** | Bajo | `shadow-2xl`, `blur-3xl` decorativos y `transition-all` residuales. | `src/pages/admin.astro` | Cambiar `shadow-2xl` → `shadow-xl`, `transition-all` → `transition-colors`, eliminar blobs `blur-3xl` del login. | `[x]` |
| **A-B2** | Bajo | Fatiga visual `uppercase tracking-wider` en formularios/KPIs y `★` Unicode. | `src/pages/admin.astro`, `src/scripts/adminApp.js` | Pasar labels de formulario a *Sentence case* limpio y reemplazar `★` por SVG de estrella `12×12`. | `[x]` |
| **A-B3** | Bajo | `#header-wa-pill` oculto en móvil (`hidden sm:inline-flex`). | `src/pages/admin.astro` | Mostrar indicador compacto de estado WhatsApp (punto + `WA`) también en móvil. | `[x]` |
