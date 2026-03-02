from app.api.api import router as api_router

# 导入核心配置（项目名、接口前缀、环境开关等）
from app.core.config import API_PREFIX, DEBUG, MEMOIZATION_FLAG, PROJECT_NAME, VERSION

# 导入应用启动时的钩子函数（如初始化数据库、加载配置）
from app.core.events import create_start_app_handler
from fastapi import FastAPI


def get_application() -> FastAPI:
    """创建并配置 FastAPI 应用实例（封装核心初始化逻辑）"""
    # 初始化 FastAPI 应用，注入项目名、调试模式、版本号
    application = FastAPI(title=PROJECT_NAME, debug=DEBUG, version=VERSION)
    # 注册路由，统一添加接口前缀
    application.include_router(api_router, prefix=API_PREFIX)
    # 可选：启用缓存功能时，添加启动钩子（初始化缓存）
    # if MEMOIZATION_FLAG:
    #     application.add_event_handler("startup", create_start_app_handler(application))
    return application


# 生成最终的应用实例（供 Uvicorn 启动）
app = get_application()
