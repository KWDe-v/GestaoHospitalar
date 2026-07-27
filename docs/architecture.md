# Arquitetura — Gestão Hospitalar

## Visão geral

Gestão Hospitalar implementa o domínio **Healthcare / HIS**. O código segue
princípios de Clean Architecture e SOLID, mantendo o núcleo de domínio
independente de frameworks e de infraestrutura.

## Camadas

| Camada             | Pacote                     | Responsabilidade                                   |
|--------------------|----------------------------|----------------------------------------------------|
| Domínio            | `hospital.domain`          | Entidades, enums e erros puros (sem I/O)           |
| Persistência       | `hospital.repositories`    | Interfaces de repositório e implementações         |
| Aplicação/Serviços | `hospital.services`        | Casos de uso, orquestração e regras de negócio     |
| Segurança/Infra    | `hospital.core`, `hospital.db` | JWT, injeção de dependência, auditoria, Mongo  |
| Interface          | `hospital.api`, `hospital.schemas` | Roteadores FastAPI e modelos Pydantic      |

O fluxo de dependências aponta sempre para dentro: a interface conhece os
serviços; os serviços conhecem os repositórios (via interface) e o domínio; o
domínio não conhece ninguém.

## Interface de repositório e injeção de dependência

Cada agregado tem uma **interface** declarada como `Protocol` em
`hospital/repositories/base.py` (`PatientRepository`, `AppointmentRepository`,
etc.), todas derivadas de um `Repository[T]` genérico com o CRUD comum
(`add`, `get`, `list_all`, `update`, `delete`). Há **duas implementações
intercambiáveis** de cada interface:

- **`MotorRepository`** (`repositories/motor.py`) — produção, sobre o driver
  assíncrono *motor*. As entidades são serializadas com
  `model_dump(mode="json")` e o campo `id` é mapeado para `_id`, de modo que
  datas/instantes virem strings ISO determinísticas.
- **`InMemoryRepository`** (`repositories/memory.py`) — dicionário em memória
  que armazena cópias profundas (`model_copy(deep=True)`) para imitar o
  isolamento de uma base real. É a implementação usada nos testes.

A seleção acontece por **injeção de dependência**: o contêiner
`Repositories` (um `dataclass` com um repositório por agregado) é montado por
`build_motor_repositories(db)` ou `build_memory_repositories()` e guardado em
`app.state.repositories`. As dependências em `core/deps.py` leem esse contêiner
e constroem os serviços por requisição. Assim, **os testes não exigem MongoDB
em execução**: basta injetar o contêiner in-memory. Para exercitar a camada
*motor* sem um servidor real, os testes usam `mongomock-motor`.

## Prontuário versionado

O prontuário (`MedicalRecord`) é **imutável e versionado**: cada atualização
cria uma nova entidade com `version` incrementado (`max(versões) + 1`),
preservando integralmente todas as versões anteriores — nunca há sobrescrita
ou remoção. `MedicalRecordService.add_version` calcula a próxima versão e
`list_versions` devolve o histórico completo em ordem crescente. Isso garante
rastreabilidade clínica e auditabilidade.

## Regras clínicas reutilizadas

Os cálculos ficam centralizados em `hospital/clinical.py` e são reutilizados
pelo domínio e pelos serviços:

- `age_years` — idade do paciente a partir da data de nascimento.
- `bmi` — índice de massa corporal (altura/peso).
- `overlaps` — sobreposição de intervalos, base da detecção de conflito de
  agenda (`AppointmentService.schedule` converte os instantes em minutos epoch
  e rejeita sobreposições com consultas ativas do mesmo profissional).

## Decisões transversais

- **Configuração**: 12-factor, via variáveis de ambiente (`.env`), tipada com
  pydantic-settings (`MONGO_URL`, `MONGO_DB`, `JWT_SECRET`, ...).
- **Segurança**: senhas com PBKDF2-HMAC-SHA256 (biblioteca padrão, sem
  dependência nativa) e tokens JWT HS256; escrita protegida por papéis
  (`admin`, `practitioner`, `staff`).
- **Conformidade (LGPD)**: `core/audit.py` registra acessos sensíveis com
  structlog aplicando **anonimização** de identificadores pessoais nos logs.
- **Erros**: exceções de domínio explícitas traduzidas para HTTP em
  `core/exceptions.py` (404, 409 para conflito de agenda e interação, 401/403).
- **Tipagem**: `mypy --strict` em todo o `src`. **Qualidade**: `ruff`.
