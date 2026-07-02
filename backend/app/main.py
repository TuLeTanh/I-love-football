"""
Entrypoint app FastAPI.
Run dev: uvicorn app.main:app --reload
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import api_router
from app.config import settings
from app.core.database import Base, SessionLocal, engine
from app.jobs.scheduler import start_scheduler, stop_scheduler
from app.providers.football_data_org import FootballDataOrgProvider
from app.services.sync_service import SyncService

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)


def create_tables():
    """Milestone 1: tạo bảng trực tiếp từ model cho nhanh.
    Khi cần migration thật (đổi schema không mất data) thì dùng Alembic (xem alembic/)."""
    Base.metadata.create_all(bind=engine)


def initial_seed():
    """Fetch dữ liệu lần đầu cho các competition trong config, để vừa start app là có data ngay,
    không cần đợi tới lần cron đầu tiên."""
    db = SessionLocal()
    provider = FootballDataOrgProvider()
    service = SyncService(db, provider)
    for code in settings.competitions:
        try:
            service.sync_all(code)
        except Exception:  # noqa: BLE001
            logger.exception("Initial seed failed for competition %s", code)
    db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    if settings.FOOTBALL_DATA_API_KEY:
        initial_seed()
    else:
        logger.warning("FOOTBALL_DATA_API_KEY chưa được set - bỏ qua initial seed. "
                        "Gọi POST /sync/{code} sau khi set key, hoặc set trong .env.")
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(
    title="Football Hub API",
    description="Backend cho Football Hub - theo dõi giải đấu bóng đá realtime.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Milestone 1: mở hết để dev nhanh, sẽ siết lại domain cụ thể khi deploy.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok", "env": settings.APP_ENV}
