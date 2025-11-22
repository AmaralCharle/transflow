from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class Passageiro(BaseModel):
    """Modelo de dados do passageiro."""
    nome: str
    telefone: str


class Motorista(BaseModel):
    """Modelo de dados do motorista."""
    nome: str
    nota: float = Field(ge=0, le=5)


class CridaCreate(BaseModel):
    """Modelo para criação de corrida."""
    passageiro: Passageiro
    motorista: Motorista
    origem: str
    destino: str
    valor_corrida: float = Field(gt=0)
    forma_pagamento: str


class Corrida(CridaCreate):
    """Modelo completo de corrida com ID e timestamp."""
    id_corrida: str = Field(default_factory=lambda: None)
    criada_em: datetime = Field(default_factory=datetime.utcnow)
    atualizada_em: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "id_corrida": "abc123",
                "passageiro": {
                    "nome": "João",
                    "telefone": "99999-1111"
                },
                "motorista": {
                    "nome": "Carla",
                    "nota": 4.8
                },
                "origem": "Centro",
                "destino": "Inoã",
                "valor_corrida": 35.50,
                "forma_pagamento": "DigitalCoin",
                "criada_em": "2024-11-12T10:00:00",
                "atualizada_em": None
            }
        }


class SaldoMotorista(BaseModel):
    """Modelo de saldo do motorista."""
    motorista: str
    saldo: float


class EventoCorrida(BaseModel):
    """Modelo de evento de corrida para mensageria."""
    id_corrida: str
    motorista: str
    valor_corrida: float
    forma_pagamento: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
