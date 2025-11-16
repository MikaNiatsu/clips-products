from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base


DATABASE_URL = "sqlite:///data.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def init_db():
    # Import models to register metadata before create_all
    from model.product import Product  # noqa: F401
    Base.metadata.create_all(bind=engine)

    # Asegurar columna image_url en SQLite si la tabla ya existía
    try:
        with engine.connect() as conn:
            cols = conn.execute(text("PRAGMA table_info(products)")).mappings().all()
            names = {c['name'] for c in cols}
            if 'image_url' not in names:
                conn.execute(text("ALTER TABLE products ADD COLUMN image_url VARCHAR(512)"))
    except Exception:
        # Silenciar errores de migración ligera para no romper la app
        pass