# TransFlow - Backend

## Instalação e execução

1. Clone o repositório e acesse a pasta do projeto.
2. Execute:

```bash
docker-compose up --build
```

Todos os serviços (app, mongo, redis, rabbitmq) serão iniciados automaticamente.

## Variáveis de ambiente

- FASTAPI_HOST=0.0.0.0
- FASTAPI_PORT=8000
- MONGO_URI=mongodb://root:rootpassword@mongo:27017/transflow?authSource=admin
- REDIS_URI=redis://redis:6379
- RABBITMQ_URI=amqp://guest:guest@rabbitmq:5672/

## Endpoints principais

- `GET /saldo/{motorista}`: retorna saldo do motorista
- `POST /corridas`: cadastra corrida e publica evento no RabbitMQ

## Testes rápidos

- Para testar, acesse os endpoints via Postman ou navegador.
- O saldo do motorista é atualizado automaticamente ao finalizar uma corrida.

## Captura de tela
![alt text](image.png)


