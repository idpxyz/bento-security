"""FastAPI 应用入口."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.deps import get_auth_provider
from app.api.v1 import products, products_test
from app.config.settings import settings
from bento_security.integrations.fastapi import add_security_middleware


def create_app() -> FastAPI:
    """创建并配置 FastAPI 应用."""
    app = FastAPI(
        title=settings.app_name,
        debug=settings.debug,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # ✅ bento-security 中间件（最重要！）
    auth_provider = get_auth_provider()
    add_security_middleware(
        app,
        auth_provider,
        add_user_header=True,
        add_tenant_header=True,
        error_on_auth_failure=False,  # 开发友好
    )

    # CORS 配置
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 生产环境应该配置具体域名
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 注册路由
    app.include_router(products.router, prefix="/api/v1")
    app.include_router(products_test.router, prefix="/api/v1")  # 测试端点（无认证）

    return app


# 创建应用实例
app = create_app()


@app.get("/")
async def root():
    """健康检查端点."""
    return {
        "status": "ok",
        "app": settings.app_name,
        "auth_platform": settings.auth_platform,
    }


@app.get("/health")
async def health():
    """健康检查."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
    )
