# API — Gestão Hospitalar

Documentação interativa gerada automaticamente (OpenAPI):

- Swagger UI: `GET /docs`
- ReDoc: `GET /redoc`
- Esquema: `GET /openapi.json`

Todos os endpoints de domínio exigem autenticação via **Bearer JWT**. As
operações de escrita são restritas por papel. Obtenha um token em `/auth/token`
e envie o cabeçalho `Authorization: Bearer <token>`.

## Sistema

| Método | Rota       | Descrição                | Resposta                          |
|--------|------------|--------------------------|-----------------------------------|
| GET    | `/health`  | Liveness probe           | `{"status": "ok"}`                |
| GET    | `/version` | Nome e versão do serviço | `{"name": ..., "version": ...}`   |

## Autenticação (`/auth`)

| Método | Rota             | Papel exigido | Descrição                                  |
|--------|------------------|---------------|--------------------------------------------|
| POST   | `/auth/token`    | público       | Autentica credenciais e emite JWT          |
| POST   | `/auth/register` | `admin`       | Registra um novo usuário                   |

Na primeira execução, um administrador padrão é semeado a partir de
`ADMIN_USERNAME` / `ADMIN_PASSWORD` quando a base está vazia.

## Pacientes (`/patients`)

| Método | Rota                  | Papel exigido            | Descrição                              |
|--------|-----------------------|--------------------------|----------------------------------------|
| POST   | `/patients`           | admin/staff/practitioner | Cadastra paciente                      |
| GET    | `/patients`           | autenticado              | Lista pacientes                        |
| GET    | `/patients/{id}`      | autenticado              | Recupera paciente                      |
| PATCH  | `/patients/{id}`      | admin/staff/practitioner | Atualiza campos mutáveis               |
| DELETE | `/patients/{id}`      | admin                    | Remove paciente                        |

A resposta inclui **`age`** (idade) e **`bmi`** (IMC) calculados a partir da
data de nascimento e das medidas.

## Profissionais (`/practitioners`)

| Método | Rota                    | Papel exigido | Descrição                 |
|--------|-------------------------|---------------|---------------------------|
| POST   | `/practitioners`        | admin/staff   | Cadastra profissional     |
| GET    | `/practitioners`        | autenticado   | Lista profissionais       |
| GET    | `/practitioners/{id}`   | autenticado   | Recupera profissional     |

## Consultas (`/appointments`)

| Método | Rota                             | Papel exigido            | Descrição                          |
|--------|----------------------------------|--------------------------|------------------------------------|
| POST   | `/appointments`                  | admin/staff/practitioner | Agenda consulta                    |
| GET    | `/appointments`                  | autenticado              | Lista consultas                    |
| GET    | `/appointments/{id}`             | autenticado              | Recupera consulta                  |
| POST   | `/appointments/{id}/cancel`      | admin/staff/practitioner | Cancela consulta                   |

Se o profissional já tiver uma consulta ativa que se sobreponha ao novo
intervalo, o agendamento retorna **HTTP 409** (`ScheduleConflictError`).

## Prontuário (`/records`)

| Método | Rota                                | Papel exigido       | Descrição                              |
|--------|-------------------------------------|---------------------|----------------------------------------|
| POST   | `/records/{patient_id}/versions`    | admin/practitioner  | Cria nova versão do prontuário         |
| GET    | `/records/{patient_id}/versions`    | autenticado         | Lista todas as versões (ordem crescente) |
| GET    | `/records/{patient_id}/latest`      | autenticado         | Recupera a versão mais recente         |

Cada criação gera uma versão nova preservando as anteriores.

## Prescrições (`/prescriptions`)

| Método | Rota                                  | Papel exigido       | Descrição                        |
|--------|---------------------------------------|---------------------|----------------------------------|
| POST   | `/prescriptions`                      | admin/practitioner  | Cria prescrição                  |
| GET    | `/prescriptions/patient/{patient_id}` | autenticado         | Lista prescrições do paciente    |

Se a lista de medicamentos contiver um par com interação conhecida, a criação
retorna **HTTP 409** com o campo `interactions`. Envie
`"override_interactions": true` para prescrever ciente do alerta.

## Formato de erro

Erros de domínio retornam um corpo JSON consistente:

```json
{ "error": "ScheduleConflictError", "detail": "Conflito de agenda ...", "interactions": [["Warfarin", "Aspirin"]] }
```

O campo `interactions` só aparece em conflitos de interação medicamentosa.
