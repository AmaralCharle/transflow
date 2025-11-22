import os
import redis
from redis.exceptions import ConnectionError, TimeoutError
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class RedisClient:
    """Cliente para operações com Redis."""

    def __init__(self):
        """Inicializa a conexão com Redis."""
        self.redis_uri = os.getenv("REDIS_URI", "redis://localhost:6379")
        self.client: Optional[redis.Redis] = None

    def connect(self):
        """Estabelece conexão com Redis."""
        try:
            self.client = redis.from_url(
                self.redis_uri,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_keepalive=True
            )
            # Testar conexão
            self.client.ping()
            logger.info("✓ Conectado ao Redis")
        except (ConnectionError, TimeoutError) as e:
            logger.error(f"✗ Erro ao conectar ao Redis: {e}")
            raise

    def disconnect(self):
        """Fecha conexão com Redis."""
        if self.client:
            self.client.close()
            logger.info("✓ Desconectado do Redis")

    def obter_saldo(self, motorista: str) -> float:
        """Obtém o saldo atual do motorista."""
        try:
            saldo = self.client.get(f"saldo:{motorista}")
            if saldo is None:
                logger.warning(f"⚠ Saldo não encontrado para motorista: {motorista}")
                return 0.0
            return float(saldo)
        except Exception as e:
            logger.error(f"✗ Erro ao obter saldo: {e}")
            return 0.0

    def definir_saldo(self, motorista: str, saldo: float) -> bool:
        """Define o saldo do motorista."""
        try:
            self.client.set(f"saldo:{motorista}", str(saldo))
            logger.info(f"✓ Saldo definido para {motorista}: R$ {saldo:.2f}")
            return True
        except Exception as e:
            logger.error(f"✗ Erro ao definir saldo: {e}")
            return False

    def incrementar_saldo(self, motorista: str, valor: float) -> float:
        """Incrementa o saldo do motorista de forma atômica."""
        try:
            novo_saldo = self.client.incrbyfloat(f"saldo:{motorista}", valor)
            logger.info(f"✓ Saldo incrementado para {motorista}: R$ {novo_saldo:.2f}")
            return novo_saldo
        except Exception as e:
            logger.error(f"✗ Erro ao incrementar saldo: {e}")
            return 0.0

    def decrementar_saldo(self, motorista: str, valor: float) -> float:
        """Decrementa o saldo do motorista de forma atômica."""
        try:
            novo_saldo = self.client.incrbyfloat(f"saldo:{motorista}", -valor)
            logger.info(f"✓ Saldo decrementado para {motorista}: R$ {novo_saldo:.2f}")
            return novo_saldo
        except Exception as e:
            logger.error(f"✗ Erro ao decrementar saldo: {e}")
            return 0.0

    def listar_saldos(self) -> dict:
        """Lista todos os saldos de motoristas."""
        try:
            chaves = self.client.keys("saldo:*")
            saldos = {}
            for chave in chaves:
                motorista = chave.replace("saldo:", "")
                saldos[motorista] = float(self.client.get(chave))
            return saldos
        except Exception as e:
            logger.error(f"✗ Erro ao listar saldos: {e}")
            return {}

    def deletar_saldo(self, motorista: str) -> bool:
        """Deleta o saldo do motorista."""
        try:
            self.client.delete(f"saldo:{motorista}")
            logger.info(f"✓ Saldo deletado para motorista: {motorista}")
            return True
        except Exception as e:
            logger.error(f"✗ Erro ao deletar saldo: {e}")
            return False

    def transacao_atomica(self, motorista: str, valor: float) -> bool:
        """
        Realiza uma transação atômica usando WATCH/MULTI/EXEC.
        Incrementa o saldo do motorista de forma segura.
        """
        try:
            chave_saldo = f"saldo:{motorista}"
            pipe = self.client.pipeline()
            
            while True:
                try:
                    pipe.watch(chave_saldo)
                    saldo_atual = float(pipe.get(chave_saldo) or 0)
                    novo_saldo = saldo_atual + valor
                    
                    pipe.multi()
                    pipe.set(chave_saldo, str(novo_saldo))
                    pipe.execute()
                    
                    logger.info(f"✓ Transação atômica concluída para {motorista}: R$ {novo_saldo:.2f}")
                    return True
                except redis.WatchError:
                    logger.warning(f"⚠ Conflito de transação para {motorista}, tentando novamente...")
                    continue
        except Exception as e:
            logger.error(f"✗ Erro na transação atômica: {e}")
            return False


# Instância global do cliente Redis
redis_client = RedisClient()
