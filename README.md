# Gestão Hospitalar

> HIS com pacientes, agendamentos e prontuários em MongoDB.

![python](https://img.shields.io/badge/python-3.12+-3776AB?logo=python&logoColor=white)
![license](https://img.shields.io/badge/license-MIT-green)
![style](https://img.shields.io/badge/lint-ruff-000000)
![types](https://img.shields.io/badge/typing-mypy%20strict-blue)

Projeto **07** de um portfólio de 20 sistemas Python independentes de nível
avançado. Domínio: **Healthcare / HIS**. Cada repositório é autossuficiente,
tipado, testado e pronto para container.

## Funcionalidades

- Pacientes com idade e IMC calculados
- Profissionais de saúde e agendas
- Agendamento com prevenção de conflito de horário (HTTP 409)
- Prontuário eletrônico versionado (cada atualização gera nova versão)
- Prescrições com alerta de interação medicamentosa
- Autenticação JWT, autorização por papel e auditoria com anonimização (LGPD)

## Stack

FastAPI · MongoDB (Motor) · Pydantic v2 · JWT · structlog

## Arquitetura

Arquitetura em camadas com separação estrita de responsabilidades (SOLID),
configuração 12-factor e logging estruturado. Cada agregado tem uma **interface
de repositório** com duas implementações intercambiáveis por injeção de
dependência: `MotorRepository` (produção) e `InMemoryRepository` (testes, sem
exigir MongoDB). Detalhes em [`docs/architecture.md`](docs/architecture.md).

```
Projeto07_GestaoHospitalar/
├── src/hospital/
│   ├── domain/          # entidades, enums e erros (núcleo puro)
│   ├── repositories/    # interfaces + implementações motor / in-memory
│   ├── services/        # casos de uso
│   ├── core/            # JWT, dependências, auditoria, handlers de erro
│   ├── db/              # cliente MongoDB (motor)
│   ├── schemas/         # modelos Pydantic v2 (entrada/saída)
│   └── api/             # roteadores FastAPI
├── tests/               # testes automatizados (pytest)
├── docs/                # arquitetura, instalação e API
└── pyproject.toml       # dependências e ferramentas
```

## Instalação

Requisitos: Python 3.12+. Passo a passo em
[`docs/installation.md`](docs/installation.md).

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env
```

## Execução

```bash
uvicorn hospital.main:app --reload
```

### Docker

```bash
docker compose up --build
```

## API

Com o servidor no ar, a documentação interativa fica em:

- Swagger UI: `http://localhost:8000/docs`
- OpenAPI JSON: `http://localhost:8000/openapi.json`
- Health check: `GET /health` · Versão: `GET /version`

Os endpoints de domínio (`/auth`, `/patients`, `/practitioners`,
`/appointments`, `/records`, `/prescriptions`) exigem token JWT. Contrato
completo em [`docs/api.md`](docs/api.md).

## Testes & Qualidade

```bash
pytest                    # suíte de testes (não exige MongoDB)
ruff check src tests
mypy src
```

A suíte usa repositórios in-memory injetados e um `AsyncClient` (httpx
ASGITransport); a camada *motor* é exercitada com `mongomock-motor`. Toda
mudança passa por CI (GitHub Actions): lint (ruff), tipagem estática (mypy
strict) e testes.

## Licença

Distribuído sob a licença MIT. Veja [`LICENSE`](LICENSE).

---

Autor: **Kleber Ferreira** · 2026
