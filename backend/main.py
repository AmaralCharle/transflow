import os
import logging
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from datetime import datetime
import uuid

from src.database import mongo_client, redis_client
from src.models import Corrida, CridaCreate, SaldoMotorista, EventoCorrida
from src.producer import event_producer

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Lifespan events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerencia o ciclo de vida da aplicação."""
    # Startup
    logger.info("🚀 Iniciando TransFlow...")
    
    try:
        mongo_client.connect()
        redis_client.connect()
        await event_producer.connect()
        
        # Inicializar saldos padrão (exemplo)
        redis_client.definir_saldo("carla", 100.0)
        redis_client.definir_saldo("joao", 200.0)
        redis_client.definir_saldo("maria", 150.0)
        
        logger.info("✓ Todos os serviços iniciados com sucesso")
    except Exception as e:
        logger.error(f"✗ Erro ao iniciar serviços: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("🛑 Encerrando TransFlow...")
    try:
        mongo_client.disconnect()
        redis_client.disconnect()
        await event_producer.disconnect()
        logger.info("✓ Todos os serviços encerrados")
    except Exception as e:
        logger.error(f"✗ Erro ao encerrar serviços: {e}")


# Criar aplicação FastAPI
app = FastAPI(
    title="TransFlow API",
    description="API para gerenciamento de corridas urbanas com processamento assíncrono",
    version="1.0.0",
    lifespan=lifespan
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== ENDPOINTS ====================

@app.get("/", tags=["Health"])
async def root():
    """Endpoint raiz para verificar se a API está funcionando."""
    return {
        "status": "online",
        "service": "TransFlow API",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Verificar saúde da API e conexões."""
    try:
        # Testar MongoDB
        mongo_status = "online" if mongo_client.db else "offline"
        
        # Testar Redis
        redis_status = "online" if redis_client.client else "offline"
        
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "services": {
                "mongodb": mongo_status,
                "redis": redis_status,
                "rabbitmq": "online"
            }
        }
    except Exception as e:
        logger.error(f"✗ Erro no health check: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Serviço indisponível"
        )


# ==================== ENDPOINTS DE CORRIDAS ====================

@app.post("/corridas", response_model=dict, tags=["Corridas"], status_code=status.HTTP_201_CREATED)
async def criar_corrida(corrida: CridaCreate):
    """
    Cria uma nova corrida e publica evento no RabbitMQ.
    
    - **passageiro**: Dados do passageiro (nome, telefone)
    - **motorista**: Dados do motorista (nome, nota)
    - **origem**: Local de origem
    - **destino**: Local de destino
    - **valor_corrida**: Valor da corrida em R$
    - **forma_pagamento**: Forma de pagamento (ex: DigitalCoin, Dinheiro, Cartão)
    """
    try:
        # Gerar ID único para a corrida
        id_corrida = str(uuid.uuid4())
        
        # Preparar documento para MongoDB
        corrida_doc = {
            "id_corrida": id_corrida,
            "passageiro": corrida.passageiro.dict(),
            "motorista": corrida.motorista.dict(),
            "origem": corrida.origem,
            "destino": corrida.destino,
            "valor_corrida": corrida.valor_corrida,
            "forma_pagamento": corrida.forma_pagamento,
            "criada_em": datetime.utcnow(),
            "atualizada_em": None
        }
        
        # Salvar no MongoDB
        mongo_id = mongo_client.criar_corrida(corrida_doc)
        logger.info(f"✓ Corrida criada no MongoDB: {id_corrida}")
        
        # Preparar evento para RabbitMQ
        evento = {
            "id_corrida": id_corrida,
            "motorista": corrida.motorista.nome,
            "valor_corrida": corrida.valor_corrida,
            "forma_pagamento": corrida.forma_pagamento,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Publicar evento
        await event_producer.publicar_corrida_finalizada(evento)
        
        return {
            "status": "success",
            "id_corrida": id_corrida,
            "mongo_id": mongo_id,
            "mensagem": "Corrida criada e evento publicado",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"✗ Erro ao criar corrida: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao criar corrida: {str(e)}"
        )


@app.get("/corridas", response_model=dict, tags=["Corridas"])
async def listar_corridas():
    """Lista todas as corridas cadastradas."""
    try:
        corridas = mongo_client.listar_corridas()
        total = mongo_client.contar_corridas()
        
        return {
            "status": "success",
            "total": total,
            "corridas": corridas,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"✗ Erro ao listar corridas: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao listar corridas"
        )


@app.get("/corridas/{forma_pagamento}", response_model=dict, tags=["Corridas"])
async def listar_corridas_por_pagamento(forma_pagamento: str):
    """
    Lista corridas filtradas por forma de pagamento.
    
    - **forma_pagamento**: Tipo de pagamento (ex: DigitalCoin, Dinheiro, Cartão)
    """
    try:
        corridas = mongo_client.listar_por_forma_pagamento(forma_pagamento)
        
        return {
            "status": "success",
            "forma_pagamento": forma_pagamento,
            "total": len(corridas),
            "corridas": corridas,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"✗ Erro ao filtrar corridas: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao filtrar corridas"
        )


# ==================== ENDPOINTS DE SALDO ====================

@app.get("/saldo/{motorista}", response_model=SaldoMotorista, tags=["Saldo"])
async def obter_saldo_motorista(motorista: str):
    """
    Obtém o saldo atual do motorista.
    
    - **motorista**: Nome do motorista
    """
    try:
        saldo = redis_client.obter_saldo(motorista)
        
        return SaldoMotorista(
            motorista=motorista,
            saldo=saldo
        )
    except Exception as e:
        logger.error(f"✗ Erro ao obter saldo: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao obter saldo"
        )


@app.get("/saldos", response_model=dict, tags=["Saldo"])
async def listar_saldos():
    """Lista os saldos de todos os motoristas."""
    try:
        saldos = redis_client.listar_saldos()
        
        return {
            "status": "success",
            "total_motoristas": len(saldos),
            "saldos": saldos,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"✗ Erro ao listar saldos: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao listar saldos"
        )


@app.post("/saldo/{motorista}/{valor}", response_model=dict, tags=["Saldo"])
async def incrementar_saldo(motorista: str, valor: float):
    """
    Incrementa o saldo do motorista.
    
    - **motorista**: Nome do motorista
    - **valor**: Valor a incrementar
    """
    try:
        if valor < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Valor deve ser positivo"
            )
        
        novo_saldo = redis_client.incrementar_saldo(motorista, valor)
        
        return {
            "status": "success",
            "motorista": motorista,
            "valor_incrementado": valor,
            "novo_saldo": novo_saldo,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"✗ Erro ao incrementar saldo: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao incrementar saldo"
        )


# ==================== ENDPOINTS DE ESTATÍSTICAS ====================

@app.get("/stats", response_model=dict, tags=["Estatísticas"])
async def obter_estatisticas():
    """Obtém estatísticas gerais do sistema."""
    try:
        total_corridas = mongo_client.contar_corridas()
        saldos = redis_client.listar_saldos()
        total_saldo = sum(saldos.values())
        
        return {
            "status": "success",
            "estatisticas": {
                "total_corridas": total_corridas,
                "total_motoristas": len(saldos),
                "saldo_total_sistema": total_saldo,
                "saldo_medio_motorista": total_saldo / len(saldos) if saldos else 0
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"✗ Erro ao obter estatísticas: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao obter estatísticas"
        )


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("FASTAPI_HOST", "0.0.0.0")
    port = int(os.getenv("FASTAPI_PORT", 8000))
    
    uvicorn.run(
        "src.main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
