
from backend.tools.calculator import calculator

result = calculator.invoke({
    "expression": "100 + 200 * 5"
})

print(result)
