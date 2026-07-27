# Instalação — Gestão Hospitalar

## Pré-requisitos

- Python 3.12 ou superior
- (Opcional) Docker + Docker Compose para subir dependências
- Serviços: mongo

## Ambiente local

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env
```

## Variáveis de ambiente

Todas as variáveis estão documentadas em `.env.example`. Copie o arquivo
para `.env` e ajuste conforme o ambiente.

## Executando

```bash
uvicorn hospital.main:app --reload
```

## Com Docker

```bash
docker compose up --build
```

## Testes

```bash
pytest
```
