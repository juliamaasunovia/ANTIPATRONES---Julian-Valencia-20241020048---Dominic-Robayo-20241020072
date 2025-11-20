"""
Refactorización para: separar responsabilidades, eliminar números mágicos, y unificar cálculo de envío.

AUTOR(ES): Dominic Robayo 20241020072, Julian Valencia 20241020048
FECHA: Noviembre 2025

@tags: refactor, antipatterns, descuentos, envio
"""

from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict, Any
import json

# ------------------------------------------------------------
# CONFIGURACIÓN / CONSTANTES (evitan números mágicos)
# ------------------------------------------------------------
DISCOUNT_RULES = {
    "gold": {"min_total": 100.0, "rate": 0.15},
    "silver": {"min_total": 42.0, "rate": 0.07},
}
DEFAULT_TOTAL_EXAMPLE = 123.45

SHIPPING_CONFIG = {
    "per_kg": 0.25,
    "km_divisor": 300.0,
    # bases y recargos diferenciados por tipo
    "domestic": {"base": 5.0, "weight_threshold": 20.0, "weight_surcharge": 3.0},
    "international": {"base": 7.0, "weight_threshold": 20.0, "weight_surcharge": 4.0},
}

# ------------------------------------------------------------
# MODELOS Y REPÓSITO
# ------------------------------------------------------------
@dataclass
class User:
    """
    Representa un usuario.
    @tags: model, user
    """
    id: Any
    name: str
    tier: str

class UserRepository:
    """
    Encapsula la carga de usuarios desde JSON.
    @tags: repository, io
    """
    def __init__(self, db_path: str = "data.json"):
        self.db_path = Path(db_path)

    def load_users(self) -> List[User]:
        """
        Lee el archivo JSON y devuelve una lista de User.
        @tags: load, json
        """
        if not self.db_path.exists():
            return []
        raw = json.loads(self.db_path.read_text(encoding="utf-8"))
        users = []
        for item in raw:
            users.append(User(id=item.get("id"), name=item.get("name"), tier=item.get("tier")))
        return users

# ------------------------------------------------------------
# LÓGICA: Descuentos y Envío
# ------------------------------------------------------------
class DiscountCalculator:
    """
    Calculadora de descuentos, usa reglas configurables.
    @tags: discount, business_logic
    """
    def __init__(self, rules: Dict[str, Dict[str, float]] = DISCOUNT_RULES):
        self.rules = rules

    def calculate(self, user: User, total: float) -> float:
        """
        Calcula descuento basado en el tier del usuario y el total.
        @tags: calculate, discount
        """
        rule = self.rules.get(user.tier)
        if not rule:
            return 0.0
        if total >= rule["min_total"]:
            return total * rule["rate"]
        return 0.0

class ShippingCalculator:
    """
    Calculadora unificada de costos de envío (domestic / international) basada en configuración.
    @tags: shipping, business_logic
    """
    def __init__(self, config: Dict[str, Any] = SHIPPING_CONFIG):
        self.config = config

    def cost(self, weight: float, distance_km: float, mode: str = "domestic") -> float:
        """
        Calcula costo de envío. mode: 'domestic' o 'international'
        @tags: cost, shipping
        """
        cfg = self.config.get(mode)
        if not cfg:
            raise ValueError(f"Unknown shipping mode: {mode}")
        base = cfg["base"]
        variable = weight * self.config["per_kg"] + (distance_km / self.config["km_divisor"])
        # Aplicamos el umbral de forma consistente (>=)
        if weight >= cfg["weight_threshold"]:
            variable += cfg["weight_surcharge"]
        return base + variable

# ------------------------------------------------------------
# APP MANAGER (solo orquestación)
# ------------------------------------------------------------
class AppManager:
    """
    Orquesta repositorio, calculadoras y salida (I/O mínima).
    @tags: app, orchestrator
    """
    def __init__(self, db_path: str = "data.json"):
        self.repo = UserRepository(db_path=db_path)
        self.discount_calc = DiscountCalculator()
        self.shipping_calc = ShippingCalculator()

    def print_user(self, user: User) -> None:
        """
        Imprime información amigable del usuario.
        @tags: print, output
        """
        print(f"[{user.id}] {user.name} - tier={user.tier}")

    def run(self) -> None:
        """
        Flujo principal: carga usuarios, calcula descuentos y costos de envío.
        @tags: run, main
        """
        users = self.repo.load_users()
        if not users:
            print("No hay usuarios en la base de datos.")
            return

        for u in users:
            self.print_user(u)
            total = DEFAULT_TOTAL_EXAMPLE
            d = self.discount_calc.calculate(u, total)
            print(f"Descuento calculado: {d:.2f}")
            # usamos la misma función de envío con modo explícito
            print("Envío nacional:", self.shipping_calc.cost(12, 900, mode="domestic"))
            print("Envío internacional:", self.shipping_calc.cost(12, 900, mode="international"))

# ------------------------------------------------------------
# SCRIPT
# ------------------------------------------------------------
if __name__ == "__main__":
    AppManager().run()
