import sqlalchemy as sa
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from sqlalchemy.ext.asyncio import (
    create_async_engine, AsyncSession, async_sessionmaker
)

SqlAlchemyBase = declarative_base()

_sync_engine = None
_async_engine = None
_SessionFactory = None
_AsyncSessionFactory = None


def global_init(db_file: str):
    """
    Инициализация синхронного и асинхронного движков и фабрик сессий.
    """
    global _sync_engine, _async_engine, _SessionFactory, _AsyncSessionFactory

    if _sync_engine and _async_engine:
        return

    if not db_file or not db_file.strip():
        raise Exception("Необходимо указать файл базы данных.")

    sync_conn_str = f"sqlite:///{db_file.strip()}?check_same_thread=False"
    async_conn_str = f"sqlite+aiosqlite:///{db_file.strip()}"

    print(f"Подключение к базе данных (sync) по адресу {sync_conn_str}")
    print(f"Подключение к базе данных (async) по адресу {async_conn_str}")

    _sync_engine = sa.create_engine(sync_conn_str, echo=False, future=True)
    _SessionFactory = sessionmaker(bind=_sync_engine, class_=Session, expire_on_commit=False, autoflush=False,
                                   autocommit=False)

    _async_engine = create_async_engine(async_conn_str, echo=False, future=True)
    _AsyncSessionFactory = async_sessionmaker(bind=_async_engine, class_=AsyncSession, expire_on_commit=False,
                                              autoflush=False, autocommit=False)

    from . import __all_models

    # Создание таблиц только синхронно (асинхронно не требуется)
    SqlAlchemyBase.metadata.create_all(_sync_engine)


def create_session() -> Session:
    """
    Получить синхронную сессию.
    """
    global _SessionFactory
    if not _SessionFactory:
        raise Exception("База данных не инициализирована. Вызовите global_init()")
    return _SessionFactory()


from contextlib import asynccontextmanager


@asynccontextmanager
async def create_async_session() -> AsyncSession:
    """
    Получить асинхронную сессию (асинхронный контекстный менеджер).
    Используйте:
        async with create_async_session() as session:
            ...
    """
    global _AsyncSessionFactory
    if not _AsyncSessionFactory:
        raise Exception("База данных не инициализирована. Вызовите global_init()")
    async with _AsyncSessionFactory() as session:
        yield session
