from sqlalchemy import Column, Integer, String, Float, Boolean
from model.db import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(64), unique=True, nullable=False)
    name = Column(String(255), nullable=False)

    base_price = Column(Float, nullable=False, default=0.0)
    stock = Column(Integer, nullable=False, default=0)

    margin_percent = Column(Float, nullable=False, default=0.0)  # e.g., 42.5
    lead_time_days = Column(Integer, nullable=False, default=0)  # restock lead time

    visits_day = Column(Integer, nullable=False, default=0)  # demand proxy
    sales_day = Column(Integer, nullable=False, default=0)   # sales volume proxy

    financing_requested = Column(Boolean, nullable=False, default=False)  # PF
    free_shipping = Column(Boolean, nullable=False, default=False)        # EG
    return_restricted = Column(Boolean, nullable=False, default=False)    # DR
    extended_warranty = Column(Boolean, nullable=False, default=False)    # GE
    image_url = Column(String(512), nullable=True)

    def __repr__(self):
        return f"<Product sku={self.sku} name={self.name} base={self.base_price}>"