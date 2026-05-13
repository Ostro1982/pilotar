# PilotAR — Publicación AI para inmobiliarias Argentina

SaaS multi-tenant para inmobiliarias AR. Cargás propiedad una vez y obtenés:
- Descripción IA en español rioplatense (anti-Fair Housing innecesario, voseo)
- Placa Instagram 1080×1080 con tu logo + QR a WhatsApp
- PDF flyer A4
- Landing pública con schema.org + OG tags
- **Feed Tokko-compatible** para portales (Zonaprop / Argenprop / MELI Inmuebles)
- Auto-publicación IG / Facebook / TikTok / LinkedIn via Upload Post

## Stack
Flask + SQLAlchemy + SQLite multi-tenant · Gemini 2.5 Flash (free) · ReportLab · Pillow · qrcode · Upload Post · openpyxl.

## Setup local

```bash
cd D:\temp\pilotar
pip install -r requirements.txt
cp .env.example .env
# Editar .env: GEMINI_API_KEY mínimo
python app.py
```

Abrir http://localhost:5006

## Feed para portales

Cada agente tiene un endpoint propio Tokko-compatible:

```
GET /feed/<agent_id>/freeportals/?api_key=<api_key>&format=json&limit=20&offset=0
```

Formato `xml` también disponible. Estructura mirror exacta de Tokko Broker (operation_type, operation_category, operation_amount, roofed_surface, room_amount, photos[], seller{}, etc).

El cliente configura esta URL en su panel Zonaprop / Argenprop. El portal pulla periódicamente.

## Modelo de datos AR

`Listing.ar_data` JSON guarda los campos AR-específicos:
- `roofed_surface_m2`, `semiroofed_surface_m2`, `unroofed_surface_m2`, `total_surface_m2`, `land_surface_m2`
- `room_amount` (ambientes), `toilet_amount`, `suite_amount`, `floors_amount`
- `expenses_amount`, `age_years`
- `orientation`, `disposition`, `property_condition`, `situation`
- `geo_lat`, `geo_long`, `province`, `partido`, `barrio`
- `tags`: `{Adicionales: [...], Servicios: [...]}`

`Listing.reference_code` para tracking inmobiliaria.

## Pricing target (a definir post-validación)

- **Esencial** $19.000 ARS/mes: 2 users, 50 publicaciones, MELI + IG
- **Pro** $39.000 ARS/mes: 4 users, 200 publicaciones, + Argenprop feed + WhatsApp
- **Agency** $69.000 ARS/mes: ilimitado, + Zonaprop feed + IA, multi-sucursal

## Roadmap
- [x] Schema AR + Feed Tokko-compatible
- [x] AI prompt voseo rioplatense
- [x] Form ES + AR fields
- [ ] Argenprop API push directa
- [ ] MercadoLibre Inmuebles OAuth + POST /items
- [ ] WhatsApp Business Cloud API
- [ ] Mercado Pago suscripciones
- [ ] Postgres en Render Starter
- [ ] Dominio pilotar.app
