from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from output_module import format_algebraic

DATABASE_URL = "sqlite:///complex_calc.db"

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class ComplexNumberModel(Base):
    __tablename__ = "complex_numbers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    real_part = Column(Float, nullable=False)
    imag_part = Column(Float, nullable=False)
    algebraic_form = Column(String(64), nullable=False)

    __table_args__ = (
        UniqueConstraint("real_part", "imag_part", name="uq_real_imag"),
    )


class OperationTypeModel(Base):
    __tablename__ = "operation_types"

    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(5), unique=True, nullable=False)
    name = Column(String(50), nullable=False)


class CalculationModel(Base):
    __tablename__ = "calculations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    z1_id = Column(Integer, ForeignKey("complex_numbers.id"), nullable=False)
    z2_id = Column(Integer, ForeignKey("complex_numbers.id"), nullable=False)
    operation_id = Column(Integer, ForeignKey("operation_types.id"), nullable=False)
    result_id = Column(Integer, ForeignKey("complex_numbers.id"), nullable=True)
    status = Column(String(100), nullable=False, default="success")
    created_at = Column(DateTime, default=datetime.utcnow)

    z1 = relationship("ComplexNumberModel", foreign_keys=[z1_id])
    z2 = relationship("ComplexNumberModel", foreign_keys=[z2_id])
    result = relationship("ComplexNumberModel", foreign_keys=[result_id])
    operation = relationship("OperationTypeModel")


def init_db() -> None:
    """Создаёт таблицы и заполняет справочник операций начальными данными."""
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        if session.query(OperationTypeModel).count() == 0:
            ops = [
                OperationTypeModel(symbol="+", name="Сложение"),
                OperationTypeModel(symbol="*", name="Умножение"),
                OperationTypeModel(symbol="/", name="Деление"),
            ]
            session.add_all(ops)
            session.commit()
    finally:
        session.close()


def get_or_create_complex(session, z: complex) -> ComplexNumberModel:
    """Находит комплексное число в БД или создаёт новую запись."""
    obj = (
        session.query(ComplexNumberModel)
        .filter_by(real_part=z.real, imag_part=z.imag)
        .first()
    )
    if not obj:
        obj = ComplexNumberModel(
            real_part=z.real,
            imag_part=z.imag,
            algebraic_form=format_algebraic(z),
        )
        session.add(obj)
        session.flush()
    return obj


def save_calculation(z1: complex, z2: complex, op_symbol: str, result: complex | None, status: str = "success") -> None:
    """Сохраняет выполненную операцию в базу данных."""
    session = SessionLocal()
    try:
        op_obj = session.query(OperationTypeModel).filter_by(symbol=op_symbol).first()
        if not op_obj:
            return

        z1_obj = get_or_create_complex(session, z1)
        z2_obj = get_or_create_complex(session, z2)
        res_obj = get_or_create_complex(session, result) if result is not None else None

        calc = CalculationModel(
            z1_id=z1_obj.id,
            z2_id=z2_obj.id,
            operation_id=op_obj.id,
            result_id=res_obj.id if res_obj else None,
            status=status,
        )
        session.add(calc)
        session.commit()
    finally:
        session.close()


def get_history(limit: int = 10) -> list[str]:
    """Читает последние вычисления из базы данных."""
    session = SessionLocal()
    try:
        records = (
            session.query(CalculationModel)
            .order_by(CalculationModel.id.desc())
            .limit(limit)
            .all()
        )
        lines = []
        for r in records:
            res_str = r.result.algebraic_form if r.result else f"Ошибка ({r.status})"
            lines.append(
                f"[{r.id}] ({r.z1.algebraic_form}) {r.operation.symbol} ({r.z2.algebraic_form}) = {res_str}"
            )
        return lines
    finally:
        session.close()
