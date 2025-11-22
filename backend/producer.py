import os
import json
import logging
from datetime import datetime
from typing import Optional
import aio_pika
from aio_pika import ExchangeType

logger = logging.getLogger(__name__)


class EventProducer:
    """Produtor de eventos para RabbitMQ."""

    def __init__(self):
        """Inicializa o produtor de eventos."""
        self.rabbitmq_uri = os.getenv("RABBITMQ_URI", "amqp://guest:guest@localhost:5672/")
        self.connection: Optional[aio_pika.Connection] = None
        self.channel: Optional[aio_pika.Channel] = None
        self.exchange: Optional[aio_pika.Exchange] = None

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
            logger.info("✓ Conectado ao RabbitMQ")
        except Exception as e:
            logger.error(f"✗ Erro ao conectar ao RabbitMQ: {e}")
            raise

    async def disconnect(self):
        """Fecha conexão com RabbitMQ."""
        if self.connection:
            await self.connection.close()
            logger.info("✓ Desconectado do RabbitMQ")

    async def publicar_corrida_finalizada(self, evento_corrida: dict) -> bool:
        """Publica evento de corrida finalizada."""
        try:
            if not self.channel or not self.exchange:
                logger.error("✗ Produtor não está conectado")
                return False

            # Serializar evento
            evento_json = json.dumps(evento_corrida, default=str)
            
            # Criar mensagem
            message = aio_pika.Message(
                body=evento_json.encode(),
                content_type="application/json",
                timestamp=datetime.utcnow()
            )

            # Publicar no exchange
            await self.exchange.publish(
                message,
                routing_key="corrida.finalizada"
            )
            
            logger.info(f"✓ Evento publicado: corrida {evento_corrida.get('id_corrida')}")
            return True
        except Exception as e:
            logger.error(f"✗ Erro ao publicar evento: {e}")
            return False

    async def publicar_saldo_atualizado(self, evento_saldo: dict) -> bool:
        """Publica evento de saldo atualizado."""
        try:
            if not self.channel or not self.exchange:
                logger.error("✗ Produtor não está conectado")
                return False

            # Serializar evento
            evento_json = json.dumps(evento_saldo, default=str)
            
            # Criar mensagem
            message = aio_pika.Message(
                body=evento_json.encode(),
                content_type="application/json",
                timestamp=datetime.utcnow()
            )

            # Publicar no exchange
            await self.exchange.publish(
                message,
                routing_key="saldo.atualizado"
            )
            
            logger.info(f"✓ Evento de saldo publicado para: {evento_saldo.get('motorista')}")
            return True
        except Exception as e:
            logger.error(f"✗ Erro ao publicar evento de saldo: {e}")
            return False


# Instância global do produtor
event_producer = EventProducer()
