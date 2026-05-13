"""Generacion copy AR via Gemini (free) o OpenAI (fallback). JSON output, espanol rioplatense."""
import json
import os
import re
from datetime import datetime

_gem_model = None


def _get_gemini():
    global _gem_model
    if _gem_model is None:
        import google.generativeai as genai
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        _gem_model = genai.GenerativeModel(
            "gemini-2.5-flash",
            generation_config={"response_mime_type": "application/json", "temperature": 0.7},
        )
    return _gem_model


def _build_prompt(prop: dict) -> str:
    features = prop.get("features", []) or []
    ar = prop.get("ar_data", {}) or {}

    features_str = ", ".join(features) if features else "no especificadas"

    # Tags AR (Adicionales, Servicios)
    tags = ar.get("tags") or {}
    adicionales = ", ".join(tags.get("Adicionales", []) or []) or "ninguno"
    servicios = ", ".join(tags.get("Servicios", []) or []) or "ninguno"

    # Surfaces M2
    roofed = ar.get("roofed_surface_m2") or prop.get("living_area_sqft", 0)
    semi = ar.get("semiroofed_surface_m2", 0)
    unroof = ar.get("unroofed_surface_m2", 0)
    total = ar.get("total_surface_m2") or prop.get("living_area_sqft", 0)
    land = ar.get("land_surface_m2") or prop.get("lot_size_sqft", 0)

    expensas = ar.get("expenses_amount") or prop.get("hoa_fee", 0)
    expensas_str = f"ARS {int(expensas):,}/mes".replace(",", ".") if expensas else "sin informar"

    rooms = ar.get("room_amount") or prop.get("bedrooms", 0)
    suites = ar.get("suite_amount", 0)
    toilets = ar.get("toilet_amount", 0)
    cocheras = prop.get("garage_spaces", 0)
    pisos = ar.get("floors_amount", 0)
    antig = ar.get("age_years")
    if antig is None and prop.get("year_built") and prop["year_built"] not in {"-", ""}:
        try:
            antig = max(0, datetime.utcnow().year - int(prop["year_built"]))
        except ValueError:
            antig = None

    orientation = ar.get("orientation", "no informada")
    disposition = ar.get("disposition", "no informada")
    condition = ar.get("property_condition", "no informada")
    situation = ar.get("situation", "no informada")

    price = prop.get("price", 0)
    currency = prop.get("currency", "USD")
    price_str = f"{currency} {int(price):,}".replace(",", ".") if price else "consultar"

    op = prop.get("operation", "Venta")
    cat = prop.get("property_type", "Propiedad")
    province = ar.get("province") or prop.get("state", "")
    partido = ar.get("partido", "")
    barrio = ar.get("barrio") or prop.get("city", "")
    address = prop.get("address", "")

    return f"""Sos un copywriter inmobiliario argentino escribiendo descripciones para portales (Zonaprop, Argenprop, MercadoLibre Inmuebles).

Datos de la propiedad:
- Categoría: {cat}
- Operación: {op}
- Dirección: {address}, {barrio}, {partido}, {province}
- Precio: {price_str}
- Expensas: {expensas_str}
- Ambientes: {rooms} | Dormitorios: {prop.get('bedrooms', 0)} | Suites: {suites}
- Baños: {prop.get('bathrooms', 0)} | Toilettes: {toilets}
- Cocheras: {cocheras}
- Pisos del edificio: {pisos}
- Antigüedad: {antig if antig is not None else 'no informada'} años
- Superficie cubierta: {roofed} m²
- Superficie semicubierta: {semi} m²
- Superficie descubierta: {unroof} m²
- Superficie total: {total} m²
- Terreno: {land} m²
- Orientación: {orientation}
- Disposición: {disposition}
- Estado: {condition}
- Situación: {situation}
- Características: {features_str}
- Adicionales: {adicionales}
- Servicios: {servicios}

REGLAS ESTRICTAS:
- Español rioplatense argentino. Usar voseo cuando hables al lector ("vas a encontrar", "podés", "tenés"). NO usar tú/vosotros/peninsular.
- Cero clichés AI: prohibido "encantador", "imperdible", "soñado", "único", "exclusivo" sin sustento, "déjate seducir", "no podés perderte", "joya escondida", "oportunidad única".
- Cero clichés inmobiliarios: "para disfrutar en familia", "ideal pareja joven", "no esperes más", "consultá ya".
- NO usar frases tipo "diseñado meticulosamente", "cuidados detalles", "espacios pensados para".
- NO bold statements ni dramatismo. Tono profesional sobrio, factual.
- Mencionar SOLO datos reales que aparecen arriba. NO inventar features, vistas, cercanías, ubicaciones.
- NO mencionar "perfecto para familias", "ideal para chicos", "barrio tranquilo para jubilados", iglesias/templos/preferencias personales.
- Si un dato dice "no informada" o vale 0, NO lo menciones en la descripción.
- Unidades: m² (no sqft), ambientes (no bedrooms), cochera (no garage).

Devolvé SOLO JSON válido con tres campos:
- "description": 110-160 palabras. Empezar con tipo de propiedad y ubicación. Después layout y superficies. Después estado y características. Cerrar con expensas y precio. Profesional, factual, sin venderlo como si fuera el mejor depto del mundo.
- "instagram_caption": 50-80 palabras + 6-10 hashtags relevantes (mix barrio, ciudad, tipo, operación). Ejemplo hashtags: #DeptoEnVenta #Palermo #CABA #3Ambientes. Tono claro y atractivo, sin exageraciones.
- "headline": 6-10 palabras para placa visual. Ejemplo: "3 ambientes en Palermo - cochera y balcón".

Devolvé el JSON sin markdown ni explicaciones."""


def _parse_json(raw: str) -> dict:
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    return json.loads(raw)


def generate_listing_text(prop: dict) -> dict:
    if os.getenv("GEMINI_API_KEY"):
        resp = _get_gemini().generate_content(_build_prompt(prop))
        return _parse_json(resp.text)

    if os.getenv("OPENAI_API_KEY"):
        from openai import OpenAI
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": _build_prompt(prop)}],
            response_format={"type": "json_object"},
            temperature=0.7,
        )
        return json.loads(resp.choices[0].message.content)

    raise RuntimeError("Configurá GEMINI_API_KEY o OPENAI_API_KEY en .env")
