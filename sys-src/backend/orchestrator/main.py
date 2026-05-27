import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()


class IncomingMessage(BaseModel):
    sender: str
    text: str
    target: str


TARGET_URLS = {
    "llm-service": "http://llm-service:8000/process",
    "python-mcp": "http://python-mcp:8000/code",
    "sql-mcp": "http://sql-mcp:8000/query",
}


@app.post("/route")
async def route_message(message: IncomingMessage):
    target_url = TARGET_URLS.get(message.target)

    if not target_url:
        raise HTTPException(
            status_code=404, detail=f"Destination '{message.target}' not found!"
        )

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(target_url, json=message.model_dump())
            return response.json()
        except httpx.ConnectError:
            raise HTTPException(
                status_code=502, detail=f"Destination '{message.target}' not reachable!"
            )
