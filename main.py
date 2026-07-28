

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware


from src.exceptions import ShortCodeDecodeError
from src.routes.url_route import url_router
from src.routes.user_route import user_router
from src.auth import auth_router

app = FastAPI()

@app.get('/')
async def health(requests: Request):
    headers = requests.headers
    return {'status': 'ok', 'headers': headers}


@url_router.get('/favicon.ico', include_in_schema=False)
async def get_favicon():
    return Response(status_code=204)


app.include_router(url_router)
app.include_router(user_router)
app.include_router(auth_router)

app.add_middleware(
        CORSMiddleware,
        allow_headers=['*'],  
        allow_methods=['*'],
        allow_origins=['*'],  # Don't allow all origins in production
        allow_credentials=True
)

@app.exception_handler(ShortCodeDecodeError)
async def add_url_decode_exception(request: Request, exc: ShortCodeDecodeError):
    return JSONResponse(
        status_code=400,
        content={
            'msg': f'Sorry, but the url {exc.short_code} cannot be decoded'
        }
    )



