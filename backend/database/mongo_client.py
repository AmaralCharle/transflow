import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from typing import Optional, List, Dict, Any
from bson.objectid import ObjectId
import logging

logger = logging.getLogger(__name__)


class MongoDBClient:
    """Cliente para operações com MongoDB."""

    def __init__(self):
        """Inicializa a conexão com MongoDB."""
        self.mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
        self.db_name = os.getenv("MONGO_DB_NAME", "transflow")
        self.client: Optional[MongoClient] = None
        self.db = None

    def connect(self):
        """Estabelece conexão com MongoDB."""
        try:
            self.client = MongoClient(
                self.mongo_uri,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=10000
            )
            # Testar conexão
            self.client.admin.command('ping')
            self.db = self.client[self.db_name]
            logger.info(f"✓ Conectado ao MongoDB: {self.db_name}")
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"✗ Erro ao conectar ao MongoDB: {e}")
            raise

    def disconnect(self):
        """Fecha conexão com MongoDB."""
        if self.client:
            self.client.close()
            logger.info("✓ Desconectado do MongoDB")

    def criar_corrida(self, corrida_data: Dict[str, Any]) -> str:
        """Cria uma nova corrida no MongoDB."""
        try:
            collection = self.db["corridas"]
            result = collection.insert_one(corrida_data)
            logger.info(f"✓ Corrida criada: {result.inserted_id}")
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"✗ Erro ao criar corrida: {e}")
            raise

    def obter_corrida(self, id_corrida: str) -> Optional[Dict[str, Any]]:
        """Obtém uma corrida pelo ID."""
        try:
            collection = self.db["corridas"]
            corrida = collection.find_one({"_id": ObjectId(id_corrida)})
            return corrida
        except Exception as e:
            logger.error(f"✗ Erro ao obter corrida: {e}")
            return None

    def listar_corridas(self, filtro: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Lista todas as corridas ou filtra por critério."""
        try:
            collection = self.db["corridas"]
            filtro = filtro or {}
            corridas = list(collection.find(filtro))
            # Converter ObjectId para string
            for corrida in corridas:
                corrida["_id"] = str(corrida["_id"])
            return corridas
        except Exception as e:
            logger.error(f"✗ Erro ao listar corridas: {e}")
            return []

    def listar_por_forma_pagamento(self, forma_pagamento: str) -> List[Dict[str, Any]]:
        """Lista corridas filtradas por forma de pagamento."""
        try:
            collection = self.db["corridas"]
            corridas = list(collection.find({"forma_pagamento": forma_pagamento}))
            # Converter ObjectId para string
            for corrida in corridas:
                corrida["_id"] = str(corrida["_id"])
            return corridas
        except Exception as e:
            logger.error(f"✗ Erro ao filtrar por forma de pagamento: {e}")
            return []

    def atualizar_corrida(self, id_corrida: str, dados_atualizacao: Dict[str, Any]) -> bool:
        """Atualiza uma corrida existente."""
        try:
            collection = self.db["corridas"]
            result = collection.update_one(
                {"_id": ObjectId(id_corrida)},
                {"$set": dados_atualizacao}
            )
            if result.modified_count > 0:
                logger.info(f"✓ Corrida atualizada: {id_corrida}")
                return True
            return False
        except Exception as e:
            logger.error(f"✗ Erro ao atualizar corrida: {e}")
            return False

    def deletar_corrida(self, id_corrida: str) -> bool:
        """Deleta uma corrida."""
        try:
            collection = self.db["corridas"]
            result = collection.delete_one({"_id": ObjectId(id_corrida)})
            if result.deleted_count > 0:
                logger.info(f"✓ Corrida deletada: {id_corrida}")
                return True
            return False
        except Exception as e:
            logger.error(f"✗ Erro ao deletar corrida: {e}")
            return False

    def contar_corridas(self) -> int:
        """Conta o total de corridas."""
        try:
            collection = self.db["corridas"]
            return collection.count_documents({})
        except Exception as e:
            logger.error(f"✗ Erro ao contar corridas: {e}")
            return 0


# Instância global do cliente MongoDB
mongo_client = MongoDBClient()
