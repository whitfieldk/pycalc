from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import math
import os

app = FastAPI()

static_path = os.path.join(os.path.dirname(__file__), "static")
if not os.path.exists(static_path):
    os.makedirs(static_path)

app.mount("/static", StaticFiles(directory=static_path), name="static")


class CalcRequest(BaseModel):
    num1: float
    operator: str
    num2: Optional[float] = None
    use_degrees: bool = True


@app.get("/")
async def root():
    return FileResponse(os.path.join(static_path, "index.html"))


@app.post("/api/calc")
async def calculate(request: CalcRequest):
    try:
        a = request.num1
        op = request.operator
        b = request.num2

        # Constants
        if op == "pi":
            return {"result": math.pi}
        if op == "e":
            return {"result": math.e}

        # Binary operations
        if op == "+":
            result = a + b
        elif op == "-":
            result = a - b
        elif op == "*":
            result = a * b
        elif op == "/":
            if b == 0:
                return {"error": "Division by zero"}
            result = a / b
        elif op == "**":
            result = a ** b
        elif op == "%":
            if b == 0:
                return {"error": "Modulo by zero"}
            result = a % b

        # Trig functions (angle in degrees or radians)
        elif op == "sin":
            angle = math.radians(a) if request.use_degrees else a
            result = math.sin(angle)
        elif op == "cos":
            angle = math.radians(a) if request.use_degrees else a
            result = math.cos(angle)
        elif op == "tan":
            angle = math.radians(a) if request.use_degrees else a
            if abs(math.cos(angle)) < 1e-10:
                return {"error": "Undefined"}
            result = math.tan(angle)
        elif op == "asin":
            if a < -1 or a > 1:
                return {"error": "Domain error: requires \u22121 \u2264 x \u2264 1"}
            r = math.asin(a)
            result = math.degrees(r) if request.use_degrees else r
        elif op == "acos":
            if a < -1 or a > 1:
                return {"error": "Domain error: requires \u22121 \u2264 x \u2264 1"}
            r = math.acos(a)
            result = math.degrees(r) if request.use_degrees else r
        elif op == "atan":
            r = math.atan(a)
            result = math.degrees(r) if request.use_degrees else r

        # Logarithms
        elif op == "log":
            if a <= 0:
                return {"error": "Domain error: log requires x > 0"}
            result = math.log10(a)
        elif op == "ln":
            if a <= 0:
                return {"error": "Domain error: ln requires x > 0"}
            result = math.log(a)

        # Other scientific functions
        elif op == "sqrt":
            if a < 0:
                return {"error": "Domain error: \u221a requires x \u2265 0"}
            result = math.sqrt(a)
        elif op == "sq":
            result = a ** 2
        elif op == "inv":
            if a == 0:
                return {"error": "Division by zero"}
            result = 1 / a
        elif op == "exp":
            result = math.exp(a)
        elif op == "fact":
            if a < 0 or a != int(a):
                return {"error": "Factorial requires a non-negative integer"}
            if a > 170:
                return {"error": "Number too large for factorial"}
            result = math.factorial(int(a))
        elif op == "pow2":
            result = 2 ** a
        elif op == "abs":
            result = abs(a)
        else:
            return {"error": f"Unknown operator: {op}"}

        if isinstance(result, float) and (math.isinf(result) or math.isnan(result)):
            return {"error": "Result is undefined"}

        return {"result": result}
    except Exception as e:
        return {"error": str(e)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
