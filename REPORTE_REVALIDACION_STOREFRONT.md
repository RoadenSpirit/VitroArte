# Reporte de Re-Validación Estricta — Storefront Público de Vitralia

**URL auditada en vivo:** `https://vitro-arte.vercel.app`  
**Fecha de re-validación:** 28 de diciembre de 2026  
**Entorno de verificación:** Playwright Chromium (`/usr/bin/chromium` vía `docker exec n8n-app`)  
**Resoluciones medidas (6):** `375×812`, `414×896`, `768×1024`, `1280×800`, `1440×900`, `1920×1080`  
**Rutas verificadas (4):** `/`, `/catalogo`, `/producto/2` (y `/producto/1` para S-09), `/encargos`  
**Errores de consola / red / overflow horizontal:** **0 / 0 / 0 px** en las 6 resoluciones.

---

## Veredicto Ejecutivo

- **Resultado Checklist S-01..S-14:** **11 PASS · 3 PARCIAL · 0 FAIL**
- **Calificación Global:** **9.1 / 10** *(sube desde **7.9 / 10**; Desktop/Wide alcanza **9.7 / 10**, Móvil **9.2 / 10**, Laptop **9.3 / 10**, pero Tablet `768×1024` queda en **7.8 / 10**)*.
- **¿Cumple aún el umbral 9.5–10 / 10?** **Todavía no.** Aunque el salto de calidad en Hero, precios móviles USD/CUP, Masonry `/catalogo`, `/encargos`, `/producto/2` y accesibilidad es sobresaliente, la inspección visual en vivo descubrió **1 regresión visual importante en Tablet `768×1024`** (en `Manufacturas`, el botón del carrito se superpone físicamente sobre el precio dentro de las 4 columnas estrechas) más **2 detalles menores** (`ValueProps` +27 px en `1280×800` y targets secundarios `< 44 px` en móvil). Corregir esos 3 puntos llevará el storefront a **9.8–10 / 10**.

---

## 1. Checklist S-01 a S-14 (Medición Numérica Exacta)

| ID | Ítem del Plan | Estado | Medición Exacta en Vivo (`https://vitro-arte.vercel.app`) |
| :-: | :--- | :-: | :--- |
| **S-01** | Precios completos sin truncamiento en móvil (`USD` y `CUP`) | **PARCIAL** | **Móvil `375×812` y `414×896`: PASS 100%** — `0/4` truncados en `/` y `0/12` en `/catalogo` tanto en `USD` (`$120 USD`..`$195 USD`) como en `CUP` (`$42,000 CUP`, `$68,250 CUP`, `$57,750 CUP`, `$33,250 CUP`; `scrollWidth === clientWidth`: `149===149` en `375px`, `168===168` en `414px`). **Regresión en Tablet `768×1024`:** al pasar `Card.astro` a fila horizontal en `sm:` (`640px`) mientras `Manufacturas` usa `md:grid-cols-4` (`768px`), el botón de carrito **se solapa visualmente sobre el precio** (`$ [icono] JS [RESERVAR]`). |
| **S-02** | Hero con fondo Zafiro radial real, sin `shadow-2xl` y CTAs `>= 44px` | **PASS** | `backgroundImage` computado: `radial-gradient(circle at 50% 35%, rgba(29, 62, 120, 0.92) 0%, rgba(15, 35, 66, 0.96) 100%)` en las 6 resoluciones. `.shadow-2xl`: **`0`** (usa `shadow-xl`). CTAs: **`44 px`** y **`44 px`** en móvil (`375`/`414`), **`44 px`** y **`46 px`** en `768`–`1920`. |
| **S-03** | `1 Sección = 1 Viewport` en las 5 secciones de `/` (6 resoluciones) | **PARCIAL** | **29/30 sección-viewports exactos** (`delta: +2 px` debido al filete de `2 px` del header): `375×812` (`748 vs 746`), `414×896` (`832 vs 830`), `768×1024` (`944 vs 942`, antes `Manufacturas` era `1315 px`!), `1440×900` (`820 vs 818`), `1920×1080` (`1000 vs 998`). **Único desvío residual:** en `1280×800` (disponible `718 px`), `ValueProps` (`#propuesta-valor`) mide **`745 px`** (**`+27 px`**, bajó desde `766 px` / `+48 px`). |
| **S-04** | Targets táctiles `>= 44×44px` en móvil (`375×812`, `414×896`) | **PARCIAL** | **`Card` (`btn-add-cart`, `btn-quick-buy`):** `8/8` PASS (`>= 44×44`). **`CartDrawer`:** `5/5` PASS (`>= 44×44`). **`Nav` carrito/menú:** `44×44` PASS. **`Carrusel` prev/next:** `>= 44×44` PASS. **Quedan `< 44px`:** botones `USD`/`CUP` (`41×40 px`), píldoras superiores de `Manufacturas` (`Lámparas` `90×31`, `Cristalería` `102×31`, `Ver Catálogo →` `136×29`), dots del carrusel (`36×44 px` — alto OK, ancho `36 px`), enlaces del `Footer` (`32 px` alto, subieron desde `18–20 px`). |
| **S-05** | `.reveal-on-scroll` sin elementos ocultos en scroll rápido (`375×812`) | **PASS** | Scroll instantáneo al fondo en `/` (`375×812`): **`0 / 11`** elementos con `opacity < 1` y **`0 / 11`** sin clase `.is-visible`. Salto por ancla `/encargos#solicitud-proyecto` (`375×812`): **`0 / 3`** con `opacity < 1`. |
| **S-06** | Balance de columnas Masonry en `/catalogo` (Desktop/Laptop/Wide) | **PASS** | Distribución exacta **4 + 4 + 4 = 12 tarjetas** en `1280×800`, `1440×900` y `1920×1080`. Alturas de columna: Col 1 **`1742 px`**, Col 2 **`1701 px`**, Col 3 **`1561 px`**. Diferencia máxima reducida de `~450 px` a **`181 px`**. |
| **S-07** | Subtítulo `Nav` (`Iluminación & Vitrales`) en 1 sola línea | **PASS** | `whiteSpace: nowrap` y **`lineRects: 1`** en las **6 resoluciones** (`height: 9 px` en `375`/`414`; `height: 10 px` en `768`/`1280`/`1440`/`1920`). |
| **S-08** | Contraste WCAG AA (`>= 4.5:1`) en eyebrows | **PASS** | `/catalogo` (*Apartado de servicios del taller*) y `/encargos` (*Tienda de productos terminados*): `rgb(71, 85, 105)` (`text-ink-muted`) sobre `rgba(239, 244, 250, 0.8)` = **`6.85 : 1`** (antes `4.30 : 1`). |
| **S-09** | `#main-image-secondary` oculto/válido en carga inicial | **PASS** | En `/producto/2`: no existe en el DOM (`exists: false`, `0` imágenes rotas). En `/producto/1` (con vista secundaria): tiene clase `hidden` y `display: none` inicial (`0` imágenes rotas visibles). |
| **S-10** | *Skip Link* + `focus-visible:ring` en Nav desktop | **PASS** | `<a href="#main-content">` presente y `#main-content` presente; primer `Tab` enfoca visiblemente `"Saltar al contenido principal"` (`241×44 px`). Los 3 enlaces del Nav desktop tienen `focus-visible:ring-2 focus-visible:ring-cobalt`. *(Menor: los 3 enlaces del menú móvil aún no llevan `focus-visible:ring-2` explícito).* |
| **S-11** | Sellos del Hero `/encargos` en 1 línea y altura uniforme | **PASS** | Titulares uniformes (`+14 años`, `Hecho a mano`, `Luz a medida`), todos **`1 línea`** (`titleLines: 1`). Alturas idénticas: **`80 / 80 / 80 px`** en `375×812` y **`67 / 67 / 67 px`** en `1440×900`. |
| **S-12** | 4 relacionados en móvil (2×2) y 3 en desktop en `/producto/2` | **PASS** | `375×812`: **`4` visibles** de `4` en DOM (grid 2×2 cerrado sin huérfana). `1440×900`: **`3` visibles** de `4` en DOM (`sm:hidden` en la 4ª). |
| **S-13** | Foto secundaria coherente (o vaciada) en `/producto/2` | **PASS** | `imagen_secundaria: ""` en producto `#2` (*Lámpara Colgante Flor de Loto*); en vivo `secImgExists: false`, `hasToggleBtn: false` (sin botón engañoso ni foto de otra lámpara). |
| **S-14** | `0` `transition-all` y CTA unificado `"Reservar"` | **PASS** | **`0`** clases `.transition-all` en DOM (`/`, `/catalogo`, `/producto/2`, `/encargos`) y **`0`** ocurrencias en `src/`. `100%` de `.btn-quick-buy` muestran **`"Reservar"`**. |

---

## 2. Tabla Comparativa: Antes vs Después

### A. Por Sección / Superficie

| Sección / Ruta | Antes | Después | Delta | Nota Clave |
| :--- | :---: | :---: | :---: | :--- |
| **Navbar (`Nav.astro`)** | 7.6 | **9.3** | +1.7 | Subtítulo 1 línea en 6/6, skip link, `focus-visible`, iconos `44×44`; resta `USD/CUP` `41×40px`. |
| **Hero (`/`)** | 7.9 | **9.9** | +2.0 | Fondo radial zafiro real, sin `shadow-2xl`, CTAs `>=44px`, contraste impecable. |
| **Manufacturas (`/` + `Card`)** | 6.5 | **8.0** | +1.5 | Móvil USD/CUP perfecto (`9.6`) y `768px` entra en 1 VP, pero en `768px` el botón carrito tapa el precio. |
| **ValueProps (`/`)** | 8.5 | **9.2** | +0.7 | Compactado en `1280×800` (`766→745px`), aún excede `+27px` el VP de `718px`. |
| **CarruselPatrimonio (`/`)** | 8.4 | **9.4** | +1.0 | 1 VP exacto en las 6 resoluciones; prev/next `44×44`; dots `36×44`. |
| **ConversionFinal (`/`)** | 8.3 | **9.7** | +1.4 | `0` elementos ocultos en scroll rápido móvil, díptico impecable. |
| **Footer (`Footer.astro`)** | 8.8 | **9.3** | +0.5 | Links elevados de `18–20px` a `32px` en móvil. |
| **CartDrawer & ModalCompraRapida** | 9.2 | **9.8** | +0.6 | `5/5` controles en `CartDrawer` `>= 44×44px`, precios CUP nítidos. |
| **Catálogo (`/catalogo`)** | 7.7 | **9.6** | +1.9 | Masonry 4+4+4 equilibrado (`181px` diff), eyebrow `6.85:1`, móvil CUP 0 truncamiento. |
| **Ficha Producto (`/producto/2`)** | 8.6 | **9.8** | +1.2 | Sin imagen secundaria rota/incoherente, 4 relacionados en móvil / 3 en desktop. |
| **Encargos (`/encargos`)** | 8.7 | **9.8** | +1.1 | Sellos alineados `1 línea` (`67px`/`80px`), eyebrow `6.85:1`, `0` reveal stuck. |
| **GLOBAL STOREFRONT** | **7.9** | **9.1** | **+1.2** | **A solo 3 micro-correcciones del 9.8–10 / 10.** |

### B. Por Resolución

| Resolución | Antes | Después | `1 Sec = 1 VP` (`/`) | Overflow / Errores | Comentario |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **375×812 (Mobile S)** | 6.9 | **9.2** | **5/5** (`748 vs 746`) | `0 px` / `0` | Precios CUP perfectos (`$42,000 CUP`), `0` reveal stuck; targets menores (`USD/CUP`, píldoras). |
| **414×896 (Mobile L)** | 7.2 | **9.3** | **5/5** (`832 vs 830`) | `0 px` / `0` | Idéntica limpieza; `Card` y `CartDrawer` 100% `>= 44px`. |
| **768×1024 (Tablet)** | 7.3 | **7.8** | **5/5** (`944 vs 942`) | `0 px` / `0` | **Bloqueador de excelencia:** solapamiento precio/botón en `Manufacturas` (4 cols + `sm:flex-row`). |
| **1280×800 (Laptop)** | 8.2 | **9.3** | **4/5** (`ValueProps` `745 vs 718`) | `0 px` / `0` | Solo `+27 px` en `ValueProps`; resto 10/10. |
| **1440×900 (Desktop)** | 8.7 | **9.7** | **5/5** (`820 vs 818`) | `0 px` / `0` | Hero, Masonry y fichas al nivel editorial máximo. |
| **1920×1080 (Wide)** | 8.8 | **9.8** | **5/5** (`1000 vs 998`) | `0 px` / `0` | Sin hallazgos visuales ni técnicos. |

---

## 3. Detalles Residuales para Alcanzar 9.8–10 / 10

1. **[Alto — Regresión visual en `768×1024`] Solapamiento de precio y botón carrito en `Manufacturas` (`Card.astro`):**
   - **Causa:** `Manufacturas.astro` usa `md:grid-cols-4` (desde `768px`, tarjetas de `~165 px` de ancho), mientras `Card.astro` cambia el bloque precio+botones de vertical a horizontal en `sm:flex-row` (`640px`).
   - **Solución exacta:** Cambiar en `Card.astro` la fila de precio/acciones de `sm:flex-row` a `lg:flex-row` (o apilar en `md:` cuando la tarjeta sea compacta en 4 columnas), garantizando 0 solapamiento también en `768×1024` tanto en `USD` como en `CUP`.
2. **[Medio — `1280×800`] `ValueProps` mide `745 px` frente a `718 px` disponibles (`+27 px`):**
   - **Solución exacta:** Reducir `28–32 px` de padding/gap vertical en `ValueProps.astro` en el breakpoint `lg:` (ej. `lg:py-3` y `lg:space-y-3` o ajustar ligeramente la altura máxima del arco fotográfico en `lg:max-h-[260px]`) para lograr `5/5` secciones exactas también en `1280×800`.
3. **[Bajo — Pulido táctil S-04 y foco menú móvil S-10]:**
   - Elevar `USD`/`CUP` en `Nav.astro` de `min-h-[40px]` a `min-h-[44px] min-w-[44px]` en móvil (o `min-h-[44px]`).
   - Elevar las 3 píldoras de `Manufacturas.astro` (`Lámparas`, `Cristalería`, `Ver Catálogo →`) a `min-h-[44px]` en móvil (actualmente `29–31 px`).
   - Elevar ancho de `.patrimonio-dot` de `36 px` a `44 px` en `CarruselPatrimonio.astro` y añadir `focus-visible:ring-2 focus-visible:ring-cobalt` a los 3 links del `#mobile-menu` en `Nav.astro`.

---

## 4. Evidencias Visuales Capturadas (En Vivo)

- `reverify-375-cup.png` — Móvil `375×812` en `CUP` (precios completos `$42,000 CUP`, subtítulo 1 línea, CTA `Reservar`)
- `reverify-1440-hero.png` — Desktop `1440×900` Hero (gradiente radial zafiro nítido, sin `shadow-2xl`)
- `reverify-768-manufacturas.png` — Tablet `768×1024` Manufacturas (evidencia de 1 viewport OK + regresión de solapamiento precio/botón)
- `reverify-catalogo-masonry-1440.png` — Desktop `1440×900` `/catalogo` Masonry (3 columnas 4+4+4 equilibradas y eyebrow `6.85:1`)
