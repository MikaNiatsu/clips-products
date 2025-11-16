# Clips Products — Ecommerce dinámico con motor de precios

Plataforma de ejemplo en Flask que simula un ecommerce con un motor de reglas de precios (CLIPS), CRUD de productos, subida de imágenes con arrastrar/soltar y validaciones cliente/servidor, formatos en COP y utilidades de UI como modal de detalle, animaciones y notificaciones.

## Características clave
- Motor de precios basado en reglas con CLIPS (`model/pricing_engine.py`).
- CRUD completo de productos (crear, editar, eliminar) y subida de imagen.
- Financiación global: simula financiación aplicada a todos sin modificar la BD.
- Formato de moneda en COP mediante filtro de Jinja (`app.py`) y JS en el modal.
- Interfaz con Tailwind: tarjetas con animaciones, modal de detalle, alertas y confirmaciones.
- Seed reproducible con "drop & seed" y precios convertidos a COP (`services/seed_products.py`).

## Reglas del motor de precios
Las proposiciones se derivan del producto (`DA`, `DB`, `OB`, `VA`, `VB`, `MA`, `MB`, `TL`, `PF`, `EG`, `DR`, `GE`). A partir de ellas, se aplican reglas activas en CLIPS:
- R1: `DA & OB -> ↑P` — Alta demanda y poco stock: subir precio.
- R2: `VB & MA -> AD` — Ventas bajas y margen alto: aplicar descuento.
- R3: `DB & ¬MB -> AD` y `VB & ¬MB -> AD` — Demanda o ventas bajas con margen no bajo: descontar.
- R4 (dominante): `MB -> ¬AD` — Margen bajo: no aplicar descuento.
- R5: `TL & DA -> ↑P` — Entrega larga y demanda alta: subir precio.
- R6a/R6b: `GE & VB -> AD` y `DR -> AD` — Garantía extendida/Devolución restringida: descontar.
- R7: `EG & PF & ¬MA -> ↑P` — Envío gratis y financiación con margen no alto: subir precio.
- R8: `VB & ¬OB & ¬TL -> ↓P` — Ventas bajas, buen stock y entrega corta: bajar precio.
- R9: `DA & ¬VA & ¬GE -> AD` — Demanda alta, ventas no altas y sin garantía: descontar.
- R10a/R10b: `OB & DA -> ¬AD`, `OB & VA -> ¬AD` — Poco stock con demanda/ventas altas: no descontar.
- R11: `DR & ¬GE & VB -> ↓P` — Devolución restringida, sin garantía y ventas bajas: bajar precio.
- R12 (dominante): `PF -> ¬AD` — Financiación activa: no aplicar descuento.

Acciones: `increase` (+10% por cada acción neta), `decrease` (-10% por cada acción neta). Descuento global: -5% si aplica y no está cancelado por reglas dominantes.

## Arquitectura
- `app.py`: fábrica Flask y filtro `cop` para moneda.
- `controller/product_controller.py`: rutas, validaciones y lógica de CRUD.
- `model/product.py`: modelo SQLAlchemy.
- `model/db.py`: `engine`, `Base`, `init_db()`.
- `model/pricing_engine.py`: motor CLIPS y evaluación de precio.
- `templates/`: `base.html`, `index.html`, `product_form.html`.
- `static/uploads/`: carpeta de imágenes subidas.
- `services/seed_products.py`: drop+seed con precios en COP.

## Puesta en marcha
- Requisitos: Python 3.13+, virtualenv, Git.
- Instalar dependencias:
  - `python -m venv venv`
  - `venv\Scripts\pip.exe install -r requirements.txt`
- Inicializar BD y datos de ejemplo:
  - `venv\Scripts\python.exe -m services.seed_products`
- Ejecutar servidor de desarrollo:
  - `venv\Scripts\python.exe app.py`
- Navegar a `http://127.0.0.1:5000/`.

## CRUD y subida de imágenes
- Crear/editar: `templates/product_form.html` reutiliza la misma vista con valores precargados.
- Subida: zona drag-and-drop con previsualización, validación de tipo (JPG/PNG/WEBP) y tamaño (<= 5MB).
- Backend: validaciones espejo y almacenamiento bajo `static/uploads/`.
- Edición: si reemplazas la imagen, elimina el archivo antiguo.

## Financiación global
- En el listado (`templates/index.html`), el header tiene un toggle global que aplica la simulación de financiación a todos (sin escribir en BD).
- Quitar financiación vuelve a cálculo normal.

## Moneda: COP
- Filtro `cop` en Jinja formatea sin decimales y con separador de miles.
- En el modal se usa `toLocaleString('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 })` con fallback manual.

## Notificaciones y confirmaciones
- Alertas fijas en esquina superior izquierda, estéticas y con cierre automático en 10 segundos.
- Confirmación de acciones con modal propio: cualquier formulario con `data-confirm="..."` usa el modal en lugar del `confirm()` nativo.

## Reglas de validación de imágenes
- Cliente: tipo `image/jpeg`, `image/png`, `image/webp` y tamaño hasta 5MB.
- Servidor: mismas reglas; en caso de error se muestra mensaje y se retorna al formulario.

## Subir a GitHub
Sigue estos pasos para publicar en el repositorio indicado.

1) Inicializa Git (si aún no):
   - `git init`
   - `git add .`
   - `git commit -m "Inicial: clips-products"`
   - `git branch -M main`

2) Añade el remoto:
   - `git remote add origin https://github.com/MikaNiatsu/clips-products.git`

3) Autenticación recomendada:
   - Usa un Personal Access Token (PAT) con permisos `repo`. Si prefieres incrustarlo temporalmente:
     - `git remote set-url origin https://<TU_TOKEN>@github.com/MikaNiatsu/clips-products.git`

4) Empuja al remoto:
   - `git push -u origin main`

Alternativa: usar SSH si tienes claves configuradas.

## Notas
- `services/seed_products.py` convierte precios a COP con una tasa interna (`EXCHANGE_RATE_COP = 4000`). Puedes moverla a variable de entorno.
- `static/uploads/` y `data.db` están ignorados por Git para evitar subir datos locales.