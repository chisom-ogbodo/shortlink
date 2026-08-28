from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from src.router import url_router
app = FastAPI()

@app.get('/')
async def health(requests: Request):
    headers = requests.headers
    return {'status': 'ok', 'headers': headers}


@url_router.get('/favicon.ico', include_in_schema=False)
async def get_favicon():
    return Response(status_code=204)


app.include_router(url_router)

app.add_middleware(
        CORSMiddleware,
        allow_headers=['*'],  
        allow_methods=['*'],
        allow_origins=['*'],  # Don't allow all origins in production
        allow_credentials=True
)


