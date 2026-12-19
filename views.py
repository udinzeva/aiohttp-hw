import asyncio

from aiohttp import web, BasicAuth
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash, check_password_hash

from models import User, Ad


async def create_user(request):
    session = request['db']

    try:
        data = await request.json()
    except ValueError:
        return web.json_response(
            {'error': 'Invalid JSON'},
            status=400
        )

    if not isinstance(data, dict):
        return web.json_response(
            {'error': 'Invalid JSON'},
            status=400
        )

    email = data.get('email')
    password = data.get('password')

    if not isinstance(email, str) or not isinstance(password, str):
        return web.json_response(
            {'error': 'Invalid email or password'},
            status=400
        )

    email = email.strip().lower()

    if '@' not in email or len(email) > 255 or len(password) < 12:
        return web.json_response(
            {'error': 'Invalid email or password'},
            status=400
        )

    password_hash = await asyncio.to_thread(
        generate_password_hash, password
    )

    user = User(
        email=email,
        password_hash=password_hash
    )

    session.add(user)

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        return web.json_response(
            {'error': 'Email already exists'},
            status=409
        )

    return web.json_response(
        {'id': user.id, 'email': user.email},
        status=201
    )


async def get_current_user(request):
    session = request['db']

    authorization = request.headers.get('Authorization')

    if not authorization:
        return None

    try:
        auth = BasicAuth.decode(authorization)
    except ValueError:
        return None

    user = await session.scalar(
        select(User).where(User.email == auth.login)
    )

    if user is None:
        return None

    if await asyncio.to_thread(
        check_password_hash, user.password_hash, auth.password
    ):
        return user

    return None


async def create_ad(request):
    session = request['db']
    user = await get_current_user(request)

    if user is None:
        return web.json_response(
            {'error': 'Authentication required'},
            status=401,
            headers={'WWW-Authenticate': 'Basic realm="Ads"'}
        )

    try:
        data = await request.json()
    except ValueError:
        return web.json_response(
            {'error': 'Invalid JSON'},
            status=400
        )

    title = data.get('title')
    description = data.get('description')

    if not isinstance(title, str) or not isinstance(description, str):
        return web.json_response(
            {'error': 'Invalid title or description'},
            status=400
        )

    if not title.strip() or len(title) > 255 or not description.strip():
        return web.json_response(
            {'error': 'Invalid title or description'},
            status=400
        )

    ad = Ad(
        title=title,
        description=description,
        owner_id=user.id
    )

    session.add(ad)
    await session.commit()

    return web.json_response(
        {'id': ad.id},
        status=201
    )


async def get_ad(request):
    session = request['db']

    ad_id = int(request.match_info['ad_id'])
    ad = await session.get(Ad, ad_id)

    if ad is None:
        return web.json_response(
            {'error': 'Ad not found'},
            status=404
        )

    return web.json_response({
        'id': ad.id,
        'title': ad.title,
        'description': ad.description,
        'created_at': ad.created_at.isoformat(),
        'owner_id': ad.owner_id
    })


async def update_ad(request):
    session = request['db']
    user = await get_current_user(request)

    if user is None:
        return web.json_response(
            {'error': 'Authentication required'},
            status=401,
            headers={'WWW-Authenticate': 'Basic realm="Ads"'}
        )

    ad_id = int(request.match_info['ad_id'])
    ad = await session.get(Ad, ad_id)

    if ad is None:
        return web.json_response(
            {'error': 'Ad not found'},
            status=404
        )

    if ad.owner_id != user.id:
        return web.json_response(
            {'error': 'Permission denied'},
            status=403
        )

    try:
        data = await request.json()
    except ValueError:
        return web.json_response(
            {'error': 'Invalid JSON'},
            status=400
        )

    if not isinstance(data, dict) or not data:
        return web.json_response(
            {'error': 'Invalid JSON'},
            status=400
        )

    if data.keys() - {'title', 'description'}:
        return web.json_response(
            {'error': 'Invalid fields'},
            status=400
        )

    title = data.get('title', ad.title)
    description = data.get('description', ad.description)

    if not isinstance(title, str) or not isinstance(description, str):
        return web.json_response(
            {'error': 'Invalid data type'},
            status=400
        )

    if not title.strip() or len(title) > 255 or not description.strip():
        return web.json_response(
            {'error': 'Invalid title or description'},
            status=400
        )

    ad.title = title
    ad.description = description

    await session.commit()

    return web.json_response({
        'id': ad.id,
        'title': ad.title,
        'description': ad.description,
    })


async def delete_ad(request):
    session = request['db']
    user = await get_current_user(request)

    if user is None:
        return web.json_response(
            {'error': 'Authentication required'},
            status=401,
            headers={'WWW-Authenticate': 'Basic realm="Ads"'}
        )

    ad_id = int(request.match_info['ad_id'])
    ad = await session.get(Ad, ad_id)

    if ad is None:
        return web.json_response(
            {'error': 'Ad not found'},
            status=404
        )

    if ad.owner_id != user.id:
        return web.json_response(
            {'error': 'Permission denied'},
            status=403
        )

    await session.delete(ad)
    await session.commit()

    return web.Response(
        status=204
    )




