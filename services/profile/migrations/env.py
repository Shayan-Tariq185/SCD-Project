from alembic import context

from services.profile.src.repository import Base, database_engine

target_metadata = Base.metadata

if context.is_offline_mode():
    raise RuntimeError("Use an actual configured application connection for this migration")
else:
    with database_engine().connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata,
                          version_table="scd_app_alembic_version", version_table_schema="scd_app",
                          include_schemas=True)
        with context.begin_transaction():
            context.run_migrations()
