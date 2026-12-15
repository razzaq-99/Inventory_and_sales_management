from importlib import import_module
from logging.config import fileConfig

from alembic import context

from backend.config.database import Base, engine

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Load models so all tables are registered in the shared metadata.
for module_name in (
    "backend.auth.models",
    "backend.categories.models",
    "backend.suppliers.models",
    "backend.products.models",
    "backend.stock_movement.models",
    "backend.sales.models",
):
    import_module(module_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(
        url=engine.url.render_as_string(hide_password=False),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
