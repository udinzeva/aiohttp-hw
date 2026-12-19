from aiohttp import web
from models import Base, engine, Session
from views import create_user, create_ad, get_ad, update_ad, delete_ad


async def health(request):
    return web.json_response({"status": "ok"})


async def database_context(app):
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    yield

    await engine.dispose()


@web.middleware
async def db_session_middleware(request, handler):
    async with Session() as session:
        request['db'] = session
        return await handler(request)


app = web.Application(
    middlewares=[db_session_middleware]
)

app.cleanup_ctx.append(database_context)

app.router.add_get("/health", health)

app.router.add_post("/users", create_user)

app.router.add_post("/ads", create_ad)

app.router.add_get(r'/ads/{ad_id:\d+}', get_ad)

app.router.add_patch(r'/ads/{ad_id:\d+}', update_ad)

app.router.add_delete(r'/ads/{ad_id:\d+}', delete_ad)


if __name__ == "__main__":
    web.run_app(app, host="0.0.0.0", port=8085)