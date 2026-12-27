from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from backend import chat
from backend.inference import get_classifier
from backend.schemas import PredictionRequest, PredictionResponse, ChatRequest, ChatResponse

app = FastAPI(title='Smart Heal API', version='2.0.0', docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware('http')
async def private_responses(request: Request, call_next):
    length = request.headers.get('content-length')
    if length and length.isdigit() and int(length) > 65536:
        return JSONResponse(status_code=413, content={'detail': 'Request is too large.'}, headers={'Cache-Control': 'no-store'})
    response = await call_next(request)
    response.headers['Cache-Control'] = 'no-store'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    return response


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    # Never echo sensitive symptom text in errors.
    return JSONResponse(status_code=422, content={'detail': 'Invalid request. Check the message length and required fields.'})


@app.get('/api/health')
def health():
    return {'status': 'ok', 'chat_configured': chat.configured()}


@app.post('/api/predict', response_model=PredictionResponse)
@app.post('/predict/', response_model=PredictionResponse)
def predict(payload: PredictionRequest):
    # Sync CPU work runs in the ASGI worker's threadpool, not the async event loop.
    try:
        return get_classifier().predict(payload.symptoms)
    except (OSError, LookupError, ValueError):
        raise HTTPException(status_code=503, detail='The prediction model is temporarily unavailable.') from None


@app.post('/api/chat', response_model=ChatResponse)
async def chat_message(payload: ChatRequest):
    try:
        response = await chat.generate_response(payload.message, payload.history)
        return {'response': response}
    except chat.ChatUnavailable as error:
        raise HTTPException(status_code=503, detail=str(error)) from None
