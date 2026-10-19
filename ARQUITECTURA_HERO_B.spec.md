# 📐 Especificación Técnica: Hero Concepto B — «El Diorama Escénico Multicapa 3D»
**Archivo:** `ARQUITECTURA_HERO_B.spec.md`  
**Estado:** En implementación (Aprobado por el usuario)  
**Pila:** Astro SSG + Tailwind CSS + Vanilla JS 3D Parallax + CSS 3D Transforms (`perspective`, `translateZ`, `rotateX/Y`).

---

## 1. El Concepto y la Ilusión Espacial
Sustituir el enfoque de cáusticas líquidas por una **experiencia de profundidad espacial física (Stage Diorama)**:
1. **Lienzo Tridimensional (`perspective: 1200px`):**
   - El Hero no es una superficie plana; es un escenario teatral tridimensional en modo claro cálido con textura de pared de galería.
2. **Descomposición en 4 Capas Espaciales (`translateZ` y Paralaje de Desplazamiento Diferencial):**
   - **Capa 0 (Profundidad -60px):** Muro arquitectónico de yeso/lino con halo cenital cálido y retícula geométrica muy sutil de boceto de vitral.
   - **Capa 1 (Media Profundidad -20px):** Tipografía monumental editorial (`VITROARTE` / `DOMESTICAR LA LUZ`) flotando por detrás de la pieza física, creando efecto de oclusión e intercalado.
   - **Capa 2 (Plano Principal +40px):** La pieza protagonista (Vitral / Escultura de luz) recortada con sombras de oclusión de contacto que se proyectan físicamente sobre las capas traseras.
   - **Capa 3 (Primer Plano +80px):** Destello anamórfico (*lens flare de bisel*) que barre las aristas de cristal pulido, y las tarjetas flotantes de ficha técnica y pilares con micro-paralaje rápido.
3. **Física del Giroscopio / Cursor:**
   - Movimiento cinemático suavizado (`LERP` a 60 FPS): al desplazar el ratón o inclinar el móvil, cada capa se mueve a una velocidad diferente según su profundidad z (`z-depth`).
4. **Destello Anamórfico de Bisel:**
   - Un destello horizontal dorado barre periódicamente los cortes del vidrio biselado, emulando la refracción del sol en una arista pulida.

---

## 2. Archivos Afectados
- `src/component/Hero.astro`
- Cero dependencias externas. 100% CSS 3D y JS nativo optimizado con `requestAnimationFrame`.
