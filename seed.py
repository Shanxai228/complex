from arithmetic_module import add, multiply, divide
from database import init_db, save_calculation

if __name__ == "__main__":
    init_db()
    samples = [
        (complex(3, 4), complex(1, 2), "+"),
        (complex(1, 2), complex(3, 4), "*"),
        (complex(4, 2), complex(1, 1), "/"),
    ]
    for z1, z2, op in samples:
        res = add(z1, z2) if op == "+" else multiply(z1, z2) if op == "*" else divide(z1, z2)
        save_calculation(z1, z2, op, res)
    print("Тестовые данные успешно добавлены в complex_calc.db")
