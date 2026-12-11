# Brand Guidelines: VitroArte (Porcelana, Zafiro y Oro)

**Última actualización:** Diciembre 2026  
**Referencia física:** Catálogo impreso *VITROESTILO, SRL — Vitrales Artísticos • Iluminación Decorativa (Edición Especial 2024)*  
**Marca digital:** VitroArte — Iluminación de Autor, Cristalería y Vitrales Emplomados  

---

## 1. Posicionamiento y Público Objetivo

- **Mercado Geográfico:** Caribe y Diáspora (Cuba, República Dominicana y clientes en el exterior que adquieren o encargan piezas para espacios en el Caribe).
- **Perfiles de Cliente:**
  - Clientes particulares y coleccionistas que buscan luminarias y cristalería de autor.
  - Arquitectos, diseñadores de interiores y decoradores.
  - Propietarios de hoteles boutique, restaurantes y espacios patrimoniales.
- **Tono de Comunicación:** Editorial, sobrio y de lujo artesanal. Se destaca el oficio tradicional sin artificios ni lenguaje comercial agresivo.
- **3 Pilares Oficiales de Valor (definidos por el cliente):**
  1. **Experiencia (+14 Años de Oficio):** Más de una década de maestría artesanal que respalda cada obra.
  2. **Fabricación Manual & Acabado Pulido:** Piezas hechas a mano y a medida con terminación impecable y estética moderna.
  3. **Iluminación Eficiente:** Diseñada para brindar la mejor iluminación o la que exactamente necesita cada espacio.

---

## 2. Modelo Comercial y Experiencia de Compra

1. **Catálogo de Piezas Fijas (Lámparas y Cristalería):**
   - Piezas únicas o de tirada limitada con diseño cerrado y disponibilidad controlada.
   - Precios visibles en **USD** y **CUP** mediante **selector de moneda flotante** en tiempo real.
   - Adquisición mediante **Carrito de Compras** o **Compra Rápida**.
2. **Obras y Vitrales por Encargo:**
   - Piezas arquitectónicas a medida (sin precio fijo público; muestran *"A Cotizar"*).
   - Canalizadas mediante formulario estructurado (`/encargos`) con medidas, entorno y concepto.
3. **Notificación Automática Doble (WhatsApp vía Servidor):**
   - Toda compra o solicitud de encargo genera un ticket oficial (`#VA-XXXX`) persistido en backend (**FastAPI + SQLite**).
   - El servidor dispara notificaciones automáticas mediante **`baileys-sales-api` (puerto 3000)** tanto al **vendedor** como al **teléfono WhatsApp del cliente** (sin redirección obligatoria a `wa.me`).

---

## 3. Paleta de Color Oficial: *Porcelana, Zafiro y Oro*

La identidad digital traduce el azul marino/cobalto y el dorado champán del catálogo físico a una **interfaz web de base clara**, luminosa y orientada a galería e-commerce.

### A. Superficies y Fondos (60% — Base Clara Dominante)
| Token | Nombre | Hex | Uso |
| :--- | :--- | :--- | :--- |
| `--bg-canvas` | Blanco Porcelana Cálido | `#F8FAFC` | Fondo general (`body`) de toda la web. |
| `--bg-surface-soft` | Azul Hielo / Niebla | `#EFF4FA` | Secciones alternas, fichas técnicas y bloques de resumen. |
| `--bg-card` | Blanco Puro | `#FFFFFF` | Cards de producto, `CartDrawer`, modales y formularios. |
| `--border-soft` | Borde Porcelana | `#DCE4F0` | Bordes sutiles de tarjetas, inputs y divisores. |
| `--bg-contrast` | Azul Zafiro Nocturno | `#0F2342` | `Footer`, bloques patrimoniales destacados y secciones de contraste. |

### B. Azules de Marca (30% — Identidad del Catálogo)
| Token | Nombre | Hex | Uso |
| :--- | :--- | :--- | :--- |
| `--brand-blue` | Azul Cobalto Real | `#1D3E78` | Botones primarios, enlaces activos, encabezados de marca. |
| `--brand-blue-hover` | Azul Zafiro | `#142B54` | Estado `:hover` en botones primarios y controles activos. |
| `--brand-blue-soft` | Azul Bruma | `#E4ECF7` | Fondos de badges de categoría, etiquetas y *focus rings*. |

### C. Bronce y Dorado Metálico Brillante (10% — Regla General de Orfebrería)
El bronce/dorado de VitroArte **no debe verse plano ni apagado**: debe evocarse como **bronce pulido y pan de oro** (inspirado en el fileteado y tipografía de la portada del catálogo físico).

| Token | Nombre | Valor / Hex | Uso |
| :--- | :--- | :--- | :--- |
| `--brand-gold` | Bronce Dorado Brillante | `#D4AF37` | Color base de acento luminoso, bordes activos e iconos. |
| `--brand-gold-text` | Bronce Profundo | `#856014` | Texto bronce sobre fondo Porcelana (contraste WCAG AA). |
| `--brand-gold-light` | Champán Metálico | `#FFF1B8` | Brillos especulares, texto e iconos sobre Azul Zafiro (`#0F2342`). |
| `.bg-bronze-metallic` | Degradado Metálico | `linear-gradient(135deg, #9B6F1E 0%, #D4AF37 28%, #FFF1B8 52%, #C9972C 78%, #8F6417 100%)` | Filetes, arcos arquitectónicos, badges y botones principales. |
| `.text-bronze-metallic` | Foil Bronce (sobre oscuro) | `linear-gradient(135deg, #E8C96D 0%, #FFF3C4 45%, #D4AF37 75%, #B88625 100%)` | Titulares monumentales sobre Azul Zafiro (`background-clip: text`). |

### D. Textos y Estados Semánticos
| Token | Nombre | Hex | Uso |
| :--- | :--- | :--- | :--- |
| `--text-main` | Azul Tinta / Pizarra | `#0F172A` | Titulares (`h1`–`h4`) y precios principales. |
| `--text-muted` | Gris Pizarra | `#475569` | Descripciones técnicas y párrafos. |
| `--text-subtle` | Gris Niebla | `#94A3B8` | Metadatos, etiquetas secundarias y placeholders. |
| `--status-success` | Esmeralda Taller | `#0F766E` | Indicador *"Pieza única disponible"* y confirmaciones. |
| `--status-error` | Carmesí Sobrio | `#B91C1C` | Errores de validación en formularios. |

---

## 4. Tipografía y Reglas Visuales

- **Titulares de Autor (`h1`–`h4`):** `Goodnight London Sans` (`/Fonts/goodnight_london_sans/Goodnight-London-Sans.ttf`).
- **Cuerpo y Lectura:** Tipografía sans-serif limpia de alta legibilidad para fichas técnicas, precios y formularios (reservando las fuentes caligráficas/script para detalles puntuales de autor).
- **Regla de Fotografía:** Imágenes reales de luminarias, cristalería y vitrales del taller sin duplicar la misma fotografía dentro de una misma vista.
- **Regla de Viewport (`1 Sección = 1 Viewport`):** Cada sección de la Landing Page debe diseñarse para caber completa dentro del viewport visible (`100dvh - altura del navbar`) tanto en móvil como en PC, evitando que el usuario tenga que hacer scroll para ver una sección entera.
- **Anti-patrones prohibidos:** No usar gradientes estridentes, no usar sombras hipertrofiadas (`shadow-2xl`), no deformar proporciones de las lámparas y evitar placeholders genéricos.
