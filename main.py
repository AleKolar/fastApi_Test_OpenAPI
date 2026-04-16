from fastapi import FastAPI, Request
from starlette.responses import HTMLResponse
from starlette.templating import Jinja2Templates

app = FastAPI()

# Настройка шаблонов
templates = Jinja2Templates(directory="templates")
@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}

# Ручка для отображения диаграммы
@app.get("/diagram/{name}", response_class=HTMLResponse)
async def diagram(request: Request, name: str):
    return templates.TemplateResponse("1.html", {"request": request, "name": name})

# Запуск приложения
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)