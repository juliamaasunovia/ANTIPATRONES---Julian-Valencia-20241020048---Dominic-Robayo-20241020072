# Antipatterns & Refactor (Ejemplo educativo)

**Integrantes:**  
- Dominic Robayo 20241020072  
- Julian Valencia 20241020048

**Fecha:** Noviembre 2025

## Estructura del repositorio propuesto

antipatterns-refactor/
├─ original.py
├─ refactorizado.py
└─ README.md

## Objetivo
Ejemplo educativo que contiene antipatrones intencionados en `original.py` y su refactorización en `refactorizado.py`. Este repositorio sirve para estudiar: identificación de antipatrones, refactorización y pruebas.

## Antipatrones identificados

1. **Números mágicos / lógica incrustada**  
   - Ubicación: `discount_for_order` y `run`.  
   - Problema: valores como `100`, `42`, `0.15`, `0.07` y `123.45` están hard-coded.  
   - Riesgo: difícil mantenimiento y pruebas.

2. **Falta de separación de responsabilidades (God Object)**  
   - Ubicación: `AppManager` (carga, cálculo y presentación).  
   - Problema: mezcla de I/O y lógica de negocio.  
   - Riesgo: difícil de testear y extender.

3. **Duplicación con divergencias sutiles (bug-prone)**  
   - Ubicación: `ship_cost_domestic` y `ship_cost_international`.  
   - Problema: lógica casi idéntica pero con `>` vs `>=` y recargos diferentes sin explicación.  
   - Riesgo: inconsistencias y errores.

## Refactorización realizada

- **Separación de responsabilidades**: se crearon `UserRepository`, `DiscountCalculator` y `ShippingCalculator`. `AppManager` solo orquesta.
- **Eliminación de números mágicos**: todas las constantes y reglas pasan a `DISCOUNT_RULES` y `SHIPPING_CONFIG`.
- **Unificación de la lógica de envío**: `ShippingCalculator.cost(...)` centraliza el cálculo y toma un `mode` para domestic/international, evitando duplicación y divergencias.
- **Mejor testabilidad**: las clases de cálculo se pueden instanciar y probar aisladamente.

## Cómo ejecutar
1. Coloca `data.json` con un array de objetos `{"id": 1, "name": "Ana", "tier": "gold"}` (ejemplo).  
2. Ejecuta `python refactor/app_refactor.py`.

## Notas finales
- El refactor mantiene la intención original (cálculo de descuentos y envío) pero mejora la mantenibilidad y robustez.
- Se sugiere añadir tests unitarios (pytest) para `DiscountCalculator` y `ShippingCalculator`.
