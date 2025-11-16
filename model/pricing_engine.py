from dataclasses import dataclass
from typing import List, Dict

from clips import Environment

from model.product import Product


@dataclass
class PricingResult:
    final_price: float
    discount_applied: bool
    actions: List[str]
    reasons: List[str]  # human-friendly explanations
    tech_reasons: List[str]  # raw technical symbols


def _derive_propositions(p: Product) -> Dict[str, bool]:
    # Thresholds from the statement
    DA = p.visits_day > 1000
    DB = p.visits_day < 50
    OB = p.stock < 10
    VA = p.sales_day > 50
    VB = p.sales_day < 5
    MA = p.margin_percent > 40
    MB = p.margin_percent < 10
    TL = p.lead_time_days > 15
    PF = bool(p.financing_requested)
    EG = bool(p.free_shipping)
    DR = bool(p.return_restricted)
    GE = bool(p.extended_warranty)

    return {
        "DA": DA,
        "DB": DB,
        "OB": OB,
        "VA": VA,
        "VB": VB,
        "MA": MA,
        "MB": MB,
        "TL": TL,
        "PF": PF,
        "EG": EG,
        "DR": DR,
        "GE": GE,
    }


def _load_rules(env: Environment):
    # Templates: cada build debe contener un único constructo
    env.build("(deftemplate product-state (slot DA) (slot DB) (slot OB) (slot VA) (slot VB) (slot MA) (slot MB) (slot TL) (slot PF) (slot EG) (slot DR) (slot GE))")
    env.build("(deftemplate action (slot kind) (slot rule))")
    env.build("(deftemplate decision (slot discount))")
    env.build("(deftemplate note (slot text))")

    # 1. If demand is high AND supply is low, then increase the price.
    env.build("(defrule r1 (product-state (DA TRUE) (OB TRUE)) => (assert (action (kind increase) (rule r1))) (assert (note (text \"DA & OB -> ↑P\"))))")

    # 2. If sales volume is low AND the profit margin is high, then apply a discount.
    env.build("(defrule r2 (product-state (VB TRUE) (MA TRUE)) => (assert (action (kind apply_discount) (rule r2))) (assert (note (text \"VB & MA -> AD\"))))")

    # 3. If demand is low OR sales volume is low, AND the margin is NOT low, then apply a discount.
    env.build("(defrule r3 (product-state (MB FALSE) (DB TRUE)) => (assert (action (kind apply_discount) (rule r3))) (assert (note (text \"DB & ¬MB -> AD\"))))")
    env.build("(defrule r3b (product-state (MB FALSE) (VB TRUE)) => (assert (action (kind apply_discount) (rule r3b))) (assert (note (text \"VB & ¬MB -> AD\"))))")

    # 4. If the profit margin is low, then do NOT apply a discount (dominant).
    env.build("(defrule r4 (declare (salience 100)) (product-state (MB TRUE)) => (assert (action (kind no_discount) (rule r4))) (assert (decision (discount FALSE))) (assert (note (text \"MB -> ¬AD\"))))")

    # 5. If lead time is long AND demand is high, then increase the price.
    env.build("(defrule r5 (product-state (TL TRUE) (DA TRUE)) => (assert (action (kind increase) (rule r5))) (assert (note (text \"TL & DA -> ↑P\"))))")

    # 6. Apply a discount if (extended warranty AND sales volume is low) OR if return policy is restricted.
    env.build("(defrule r6a (product-state (GE TRUE) (VB TRUE)) => (assert (action (kind apply_discount) (rule r6a))) (assert (note (text \"GE & VB -> AD\"))))")
    env.build("(defrule r6b (product-state (DR TRUE)) => (assert (action (kind apply_discount) (rule r6b))) (assert (note (text \"DR -> AD\"))))")

    # 7. If free shipping AND financing AND margin is NOT high, then increase price.
    env.build("(defrule r7 (product-state (EG TRUE) (PF TRUE) (MA FALSE)) => (assert (action (kind increase) (rule r7))) (assert (note (text \"EG & PF & ¬MA -> ↑P\"))))")

    # 8. Decrease price if (sales low AND supply NOT low) AND lead time NOT long.
    env.build("(defrule r8 (product-state (VB TRUE) (OB FALSE) (TL FALSE)) => (assert (action (kind decrease) (rule r8))) (assert (note (text \"VB & ¬OB & ¬TL -> ↓P\"))))")

    # 9. If demand high BUT sales NOT high AND no extended warranty, then apply discount.
    env.build("(defrule r9 (product-state (DA TRUE) (VA FALSE) (GE FALSE)) => (assert (action (kind apply_discount) (rule r9))) (assert (note (text \"DA & ¬VA & ¬GE -> AD\"))))")

    # 10. If supply low AND (demand high OR sales high), then do NOT apply discount.
    env.build("(defrule r10a (product-state (OB TRUE) (DA TRUE)) => (assert (action (kind no_discount) (rule r10a))) (assert (note (text \"OB & DA -> ¬AD\"))))")
    env.build("(defrule r10b (product-state (OB TRUE) (VA TRUE)) => (assert (action (kind no_discount) (rule r10b))) (assert (note (text \"OB & VA -> ¬AD\"))))")

    # 11. Decrease price if return restricted AND no extended warranty AND sales low.
    env.build("(defrule r11 (product-state (DR TRUE) (GE FALSE) (VB TRUE)) => (assert (action (kind decrease) (rule r11))) (assert (note (text \"DR & ¬GE & VB -> ↓P\"))))")

    # 12. Financing requested invalidates discounts (dominant over AD suggestions)
    env.build("(defrule r12 (declare (salience 90)) (product-state (PF TRUE)) => (assert (action (kind no_discount) (rule r12))) (assert (decision (discount FALSE))) (assert (note (text \"PF -> ¬AD\"))))")


def evaluate_pricing(p: Product) -> PricingResult:
    def _humanize_reason(code: str) -> str:
        mapping = {
            "DA & OB -> ↑P": "Alta demanda y poco stock: subir precio.",
            "VB & MA -> AD": "Ventas bajas y margen alto: aplicar descuento.",
            "DB & ¬MB -> AD": "Demanda baja con margen adecuado: aplicar descuento.",
            "VB & ¬MB -> AD": "Ventas bajas con margen adecuado: aplicar descuento.",
            "MB -> ¬AD": "Margen bajo: no aplicar descuento.",
            "TL & DA -> ↑P": "Entrega larga con alta demanda: subir precio.",
            "GE & VB -> AD": "Garantía extendida y ventas bajas: aplicar descuento.",
            "DR -> AD": "Devoluciones restringidas: aplicar descuento.",
            "EG & PF & ¬MA -> ↑P": "Envío gratis y financiación, margen no alto: subir precio.",
            "VB & ¬OB & ¬TL -> ↓P": "Ventas bajas, buen stock y entrega corta: bajar precio.",
            "DA & ¬VA & ¬GE -> AD": "Demanda alta pero ventas no altas y sin garantía: aplicar descuento.",
            "OB & DA -> ¬AD": "Poco stock y alta demanda: no aplicar descuento.",
            "OB & VA -> ¬AD": "Poco stock y ventas altas: no aplicar descuento.",
            "DR & ¬GE & VB -> ↓P": "Devoluciones restringidas, sin garantía y ventas bajas: bajar precio.",
            "PF -> ¬AD": "Financiación activa: no aplicar descuento.",
        }
        return mapping.get(code, code)
    env = Environment()
    _load_rules(env)

    props = _derive_propositions(p)
    # Convert booleans to CLIPS TRUE/FALSE symbols
    def to_symbol(b: bool):
        return "TRUE" if b else "FALSE"

    env.assert_string(
        f"(product-state (DA {to_symbol(props['DA'])}) (DB {to_symbol(props['DB'])}) (OB {to_symbol(props['OB'])}) "
        f"(VA {to_symbol(props['VA'])}) (VB {to_symbol(props['VB'])}) (MA {to_symbol(props['MA'])}) (MB {to_symbol(props['MB'])}) "
        f"(TL {to_symbol(props['TL'])}) (PF {to_symbol(props['PF'])}) (EG {to_symbol(props['EG'])}) (DR {to_symbol(props['DR'])}) (GE {to_symbol(props['GE'])}))"
    )

    env.run()

    actions: List[str] = []
    reasons_raw: List[str] = []
    discount_applied = False
    force_no_discount = False

    for fact in env.facts():
        try:
            fstr = str(fact)
        except Exception:
            continue
        if fstr.startswith("(action"):
            # (action (kind increase) (rule rX))
            if "(kind increase)" in fstr:
                actions.append("increase")
            elif "(kind decrease)" in fstr:
                actions.append("decrease")
            elif "(kind apply_discount)" in fstr:
                discount_applied = True
            elif "(kind no_discount)" in fstr:
                force_no_discount = True
        elif fstr.startswith("(note"):
            # (note (text "..."))
            start = fstr.find('"')
            end = fstr.rfind('"')
            if start != -1 and end != -1 and end > start:
                reasons_raw.append(fstr[start + 1:end])

    # Apply discount resolution
    if force_no_discount:
        discount_applied = False

    # Compute price multiplier based on actions
    price = p.base_price
    inc = actions.count("increase")
    dec = actions.count("decrease")

    # If both increase and decrease exist, we balance them (net effect 0 for pairs)
    net = inc - dec
    if net > 0:
        # Each increase = +10%
        for _ in range(net):
            price *= 1.10
    elif net < 0:
        for _ in range(-net):
            price *= 0.90

    # Discount = 5%
    if discount_applied:
        price *= 0.95

    # Round to 2 decimals for display
    price = round(price, 2)

    return PricingResult(
        final_price=price,
        discount_applied=discount_applied,
        actions=list(set(actions)),  # unique kinds
        reasons=[_humanize_reason(r) for r in reasons_raw],
        tech_reasons=reasons_raw,
    )