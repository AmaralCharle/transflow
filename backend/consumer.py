import os
import json
import logging
import asyncio
from datetime import datetime
from typing import Optional
import aio_pika
from aio_pika import ExchangeType, IncomingMessage

from src.database import mongo_client, redis_client

logger = logging.getLogger(__name__)


class EventConsumer:
    """Consumidor de eventos do RabbitMQ."""

    def __init__(self):
        """Inicializa o consumidor de eventos."""
        self.rabbitmq_uri = os.getenv("RABBITMQ_URI", "amqp://guest:guest@localhost:5672/")
        self.connection: Optional[aio_pika.Connection] = None
        self.channel: Optional[aio_pika.Channel] = None
        self.exchange: Optional[aio_pika.Exchange] = None
        self.queue: Optional[aio_pika.Queue] = None

    async def connect(self):
        """Estabelece conexão com RabbitMQ."""
        try:
            self.connection = await aio_pika.connect_robust(self.rabbitmq_uri)
            self.channel = await self.connection.channel()
            
            # Declarar exchange
            self.exchange = await self.channel.declare_exchange(
                name="transflow_events",
                type=ExchangeType.TOPIC,
                durable=True
            )
            
            # Declarar fila
            self.queue = await self.channel.declare_queue(
                name="corrida_finalizada_queue",
                durable=True
            )
            
            # Vincular fila ao exchange
            await self.queue.bind(
                self.exchange,
                routing_key="corrida.finalizada"
            )
            
            logger.info("✓ Consumidor conectado ao RabbitMQ")
        except Exception as e:
            logger.error(f"✗ Erro ao conectar consumidor: {e}")
            raise

    async def disconnect(self):
        """Fecha conexão com RabbitMQ."""
        if self.connection:
            await self.connection.close()
            logger.info("✓ Consumidor desconectado do RabbitMQ")

    async def processar_corrida_finalizada(self, message: IncomingMessage):
        """
        Processa evento de corrida finalizada.
        Atualiza saldo do motorista no Redis e registra no MongoDB.
        """
        async with message.process():
            try:
                # Decodificar mensagem
                evento = json.loads(message.body.decode())
                logger.info(f"📨 Evento recebido: {evento}")
                
                # Extrair dados
                id_corrida = evento.get("id_corrida")
                motorista = evento.get("motorista")
                valor_corrida = evento.get("valor_corrida")
                
                if not all([id_corrida, motorista, valor_corrida]):
                    logger.error("✗ Evento inválido: dados incompletos")
                    return
                
                # Atualizar saldo no Redis de forma atômica
                logger.info(f"💰 Atualizando saldo do motorista: {motorista}")
                novo_saldo = redis_client.incrementar_saldo(motorista, valor_corrida)
                
                # Atualizar documento no MongoDB
                logger.info(f"📝 Atualizando corrida no MongoDB: {id_corrida}")
                dados_atualizacao = {
                    "atualizada_em": datetime.utcnow(),
                    "saldo_motorista_apos": novo_saldo,
                    "processada": True
                }
                
                # Buscar corrida por id_corrida (não _id do MongoDB)
                corridas = mongo_client.listar_corridas({"id_corrida": id_corrida})
                if corridas:
                    corrida = corridas[0]
                    mongo_client.atualizar_corrida(corrida["_id"], dados_atualizacao)
                    logger.info(f"✓ Corrida {id_corrida} processada com sucesso")
                else:
                    logger.warning(f"⚠ Corrida {id_corrida} não encontrada no MongoDB")
                
                logger.info(f"✓ Evento processado com sucesso")
                
            except json.JSONDecodeError as e:
                logger.error(f"✗ Erro ao decodificar JSON: {e}")
            except Exception as e:
                logger.error(f"✗ Erro ao processar evento: {e}")

    async def iniciar_consumidor(self):
        """Inicia o consumidor e fica aguardando mensagens."""
        try:
            if not self.queue:
                logger.error("✗ Fila não foi inicializada")
                return
            
            logger.info("🎧 Consumidor aguardando mensagens...")
            
            async with self.queue.iterator() as queue_iter:
                async for message in queue_iter:
                    await self.processar_corrida_finalizada(message)
                    
        except Exception as e:
            logger.error(f"✗ Erro no consumidor: {e}")
            raise


# Instância global do consumidor
event_consumer = EventConsumer()


async def main():
    """Função principal para executar o consumidor."""
    logger.info("🚀 Iniciando consumidor de eventos...")
    
    try:
        # Conectar ao MongoDB e Redis
        mongo_client.connect()
        redis_client.connect()
        
        # Conectar ao RabbitMQ
        await event_consumer.connect()
        
        # Iniciar consumidor
        await event_consumer.iniciar_consumidor()
        
    except KeyboardInterrupt:
        logger.info("⚠ Consumidor interrompido pelo usuário")
    except Exception as e:
        logger.error(f"✗ Erro fatal: {e}")
    finally:
        mongo_client.disconnect()
        redis_client.disconnect()
        await event_consumer.disconnect()
        logger.info("✓ Consumidor finalizado")


if __name__ == "__main__":
    # Configurar logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Executar consumidor
    asyncio.run(main())
