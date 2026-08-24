from datetime import date, datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class TreinoBase(SQLModel):
    
    exercicio: str = Field(index=True, description="Nome do exercício, ex: 'Supino reto'")
    grupo_muscular: str = Field(description="Ex: 'Peito', 'Costas', 'Pernas'")
    series: int = Field(gt=0, description="Número de séries")
    repeticoes: int = Field(gt=0, description="Repetições por série")
    carga_kg: float = Field(ge=0, description="Carga usada, em kg")
    data: date = Field(default_factory=date.today, description="Data do treino")


class Treino(TreinoBase, table=True):
   
    id: Optional[int] = Field(default=None, primary_key=True)
    concluido: bool = Field(default=False)
    criado_em: datetime = Field(default_factory=datetime.utcnow)


class TreinoCriar(TreinoBase):
   
    pass


class TreinoAtualizar(SQLModel):
   
    exercicio: Optional[str] = None
    grupo_muscular: Optional[str] = None
    series: Optional[int] = None
    repeticoes: Optional[int] = None
    carga_kg: Optional[float] = None
    data: Optional[date] = None
    concluido: Optional[bool] = None
