from model.db import SessionLocal, Base, engine
from model.product import Product


def main() -> None:
    # Drop & Seed: reconstruir el esquema desde cero
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()

    # Limpia productos existentes para una siembra determinística
    session.query(Product).delete()
    session.commit()

    # Conversión de precios a COP (tasa fija para datos de ejemplo)
    EXCHANGE_RATE_COP = 4000  # 1 USD ≈ 4000 COP (ajustable)

    products = [
        # 1: iPhone 15 Pro — DA & OB -> ↑P (R1)
        Product(sku="IPH15PRO", name="iPhone 15 Pro", base_price=1199.0, stock=6, margin_percent=25.0,
                lead_time_days=7, visits_day=5000, sales_day=40, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: R1 ↑P

        # 2: MacBook Air M2 — VB & MA -> AD (R2)
        Product(sku="MBAIRM2", name="MacBook Air M2", base_price=1299.0, stock=40, margin_percent=45.0,
                lead_time_days=10, visits_day=800, sales_day=3, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: R2 AD

        # 3: Levi's 501 Jeans — DB & ¬MB -> AD (R3 vía DB)
        Product(sku="LEVIS501", name="Levi's 501 Jeans", base_price=89.0, stock=100, margin_percent=22.0,
                lead_time_days=6, visits_day=40, sales_day=12, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: R3 AD

        # 4: Adidas Ultraboost — VB & ¬MB -> AD (R3 vía VB)
        Product(sku="ADULTRA", name="Adidas Ultraboost", base_price=180.0, stock=80, margin_percent=28.0,
                lead_time_days=7, visits_day=600, sales_day=4, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: R3 AD

        # 5: USB-C Cable — MB -> ¬AD (R4 dominante)
        Product(sku="USBCABLE", name="USB-C Cable 1m", base_price=12.0, stock=400, margin_percent=8.0,
                lead_time_days=5, visits_day=300, sales_day=20, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: R4 ¬AD

        # 6: PlayStation 5 — TL & DA -> ↑P (R5)
        Product(sku="PS5CONS", name="PlayStation 5", base_price=499.0, stock=15, margin_percent=20.0,
                lead_time_days=18, visits_day=3000, sales_day=30, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: R5 ↑P

        # 7: Sony WH-1000XM5 — GE & VB -> AD (R6a)
        Product(sku="SONYXM5", name="Sony WH-1000XM5", base_price=349.0, stock=50, margin_percent=22.0,
                lead_time_days=8, visits_day=900, sales_day=2, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=True),  # Esperado: R6a AD

        # 8: Vestido de diseñador — DR -> AD (R6b)
        Product(sku="DESDRESS", name="Vestido Diseñador", base_price=299.0, stock=25, margin_percent=30.0,
                lead_time_days=12, visits_day=450, sales_day=10, financing_requested=False,
                free_shipping=False, return_restricted=True, extended_warranty=False),  # Esperado: R6b AD

        # 9: Sofá Premium — EG & PF & ¬MA -> ↑P (R7)
        Product(sku="SOFAPREM", name="Sofá Premium", base_price=1499.0, stock=20, margin_percent=30.0,
                lead_time_days=14, visits_day=700, sales_day=12, financing_requested=True,
                free_shipping=True, return_restricted=False, extended_warranty=False),  # Esperado: R7 ↑P

        # 10: Kindle Paperwhite — VB & ¬OB & ¬TL -> ↓P (R8)
        Product(sku="KINDLEPW", name="Kindle Paperwhite", base_price=159.0, stock=120, margin_percent=18.0,
                lead_time_days=7, visits_day=500, sales_day=2, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: R8 ↓P

        # 11: Samsung Galaxy S23 — DA & ¬VA & ¬GE -> AD (R9)
        Product(sku="S23ULTRA", name="Samsung Galaxy S23", base_price=999.0, stock=30, margin_percent=25.0,
                lead_time_days=9, visits_day=2200, sales_day=20, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: R9 AD

        # 12: Logitech MX Master — OB & DA -> ¬AD (R10a)
        Product(sku="LOGIMX3", name="Logitech MX Master 3S", base_price=119.0, stock=8, margin_percent=22.0,
                lead_time_days=7, visits_day=1200, sales_day=35, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: R10a ¬AD

        # 13: Nike Air Force 1 — OB & VA -> ¬AD (R10b)
        Product(sku="NIKEAF1", name="Nike Air Force 1", base_price=110.0, stock=9, margin_percent=20.0,
                lead_time_days=6, visits_day=900, sales_day=60, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: R10b ¬AD

        # 14: GoPro HERO12 — DR & ¬GE & VB -> ↓P (R11)
        Product(sku="GOPRO12", name="GoPro HERO12", base_price=399.0, stock=50, margin_percent=22.0,
                lead_time_days=10, visits_day=800, sales_day=4, financing_requested=False,
                free_shipping=False, return_restricted=True, extended_warranty=False),  # Esperado: R11 ↓P

        # 15: Nintendo Switch OLED — R1 ↑P y R11 ↓P -> net 0
        Product(sku="SWITCHOLED", name="Nintendo Switch OLED", base_price=349.0, stock=7, margin_percent=20.0,
                lead_time_days=10, visits_day=1800, sales_day=3, financing_requested=False,
                free_shipping=False, return_restricted=True, extended_warranty=False),  # Esperado: R1 ↑P y R11 ↓P (efecto neto 0)

        # 16: Earbuds Económicos — VB & MA, pero MB -> ¬AD por R4
        Product(sku="BUDGETEARS", name="Auriculares Económicos", base_price=19.0, stock=300, margin_percent=6.0,
                lead_time_days=5, visits_day=250, sales_day=3, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: R4 ¬AD

        # 17: RTX 4080 GPU — R1 y R5 (dos ↑P)
        Product(sku="RTX4080", name="NVIDIA RTX 4080", base_price=1299.0, stock=5, margin_percent=25.0,
                lead_time_days=20, visits_day=3000, sales_day=25, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: R1 ↑P y R5 ↑P (+20%)

        # 18: Instant Pot Duo — R8 y R11 juntos (dos ↓P)
        Product(sku="INSTPOT", name="Instant Pot Duo", base_price=129.0, stock=90, margin_percent=18.0,
                lead_time_days=7, visits_day=500, sales_day=4, financing_requested=False,
                free_shipping=False, return_restricted=True, extended_warranty=False),  # Esperado: R8 ↓P y R11 ↓P (-20%)

        # 19: Dell Monitor 27" — Solo R6b (DR)
        Product(sku="DELL27", name="Dell Monitor 27''", base_price=249.0, stock=60, margin_percent=22.0,
                lead_time_days=9, visits_day=600, sales_day=15, financing_requested=False,
                free_shipping=False, return_restricted=True, extended_warranty=False),  # Esperado: R6b AD

        # 20: Apple Watch Series 9 — R9 claro
        Product(sku="AWS9", name="Apple Watch Series 9", base_price=399.0, stock=35, margin_percent=28.0,
                lead_time_days=8, visits_day=2400, sales_day=10, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: R9 AD

        # 21: Mochila Travel — Neutral (sin reglas)
        Product(sku="TRAVELBAG", name="Mochila de Viaje", base_price=79.0, stock=70, margin_percent=20.0,
                lead_time_days=10, visits_day=300, sales_day=20, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: Sin cambios

        # 22: Echo Dot — OB & VA -> ¬AD (R10b)
        Product(sku="ECHODOT", name="Amazon Echo Dot", base_price=49.0, stock=9, margin_percent=18.0,
                lead_time_days=6, visits_day=1200, sales_day=70, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: R10b ¬AD

        # 23: Sofá Financiado — R7 con VB también
        Product(sku="SOFAFIN", name="Sofá Modular", base_price=1899.0, stock=18, margin_percent=35.0,
                lead_time_days=12, visits_day=800, sales_day=4, financing_requested=True,
                free_shipping=True, return_restricted=False, extended_warranty=False),  # Esperado: R7 ↑P

        # 24: Bicicleta Infantil — DB y MB -> ¬AD (R4)
        Product(sku="KIDBIKE", name="Bicicleta Infantil", base_price=149.0, stock=80, margin_percent=9.0,
                lead_time_days=10, visits_day=30, sales_day=6, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: R4 ¬AD

        # 25: Lente Canon 50mm — VB & MA (y DA) -> AD por R2
        Product(sku="CANON50", name="Canon EF 50mm f/1.8", base_price=125.0, stock=40, margin_percent=42.0,
                lead_time_days=10, visits_day=1500, sales_day=3, financing_requested=False,
                free_shipping=False, return_restricted=False, extended_warranty=False),  # Esperado: R2 AD
    ]

    # Convertir todos los precios base a COP antes de insertar
    for p in products:
        try:
            p.base_price = float(p.base_price) * EXCHANGE_RATE_COP
        except Exception:
            # Si algo falla, mantener el valor original para no romper el seed
            pass

    session.add_all(products)
    session.commit()
    session.close()
    print("Drop & Seed completado: 25 productos insertados con precios en COP.")


if __name__ == "__main__":
    main()