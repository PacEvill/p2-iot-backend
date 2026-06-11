# P2 Márcio — Wearable IoT: Monitoramento Postural

> Projeto acadêmico de IoT — Avaliação P2, Prof. Márcio Garrido

## Visão Geral

Sistema de monitoramento postural em tempo real utilizando sensor ultrassônico HC-SR04 acoplado a um Arduino UNO. Os dados de distância são enviados via Wi-Fi (ESP-01S) para um backend Django que armazena em PostgreSQL e expõe via GraphQL. Um dashboard web consome essa API e exibe gráficos analíticos.

## Arquitetura

```
┌──────────────┐     POST /api/v1/     ┌──────────────┐     SQL      ┌────────────┐
│  Arduino UNO │ ──────────────────────►│    Django     │ ──────────► │ PostgreSQL │
│  HC-SR04     │     {"value": 42.5}    │  + Graphene   │             │   (Neon)   │
│  ESP-01S     │                        └──────┬───────┘             └────────────┘
└──────────────┘                               │
                                               │ GraphQL
                                               ▼
                                        ┌──────────────┐
                                        │   Frontend   │
                                        │  Chart.js    │
                                        │  Dashboard   │
                                        └──────────────┘
```

## Estrutura de Pastas

```
arduino/
├── backend/                  ← Django + Graphene (deploy: Render)
│   ├── config/               ← settings, urls, wsgi
│   ├── posture/              ← app principal (models, schema, views)
│   ├── manage.py
│   ├── requirements.txt
│   └── render.yaml
├── frontend/                 ← HTML/CSS/JS estático (deploy: Vercel)
│   ├── index.html
│   └── vercel.json
├── arduino_integration/      ← Gateway serial + firmware referência
│   ├── serial_gateway.py
│   ├── ultrasonic_sensor_serial/
│   └── ultrasonic_sensor_wifi/
└── README.md
```

## Fluxo de Dados

1. **Sensor** → Arduino lê distância com HC-SR04 (média móvel de 10 leituras)
2. **Arduino** → Envia `POST /api/v1/sensors/1/reading/` com `{"value": media_atual}` a cada 5s
3. **Backend** → Django recebe, calcula `is_alert` (distância < threshold), grava no PostgreSQL
4. **Frontend** → Dashboard consulta `/graphql/` a cada 2s e atualiza 4 gráficos + 4 KPIs

## Variáveis de Ambiente (Backend)

| Variável | Descrição | Padrão |
|---|---|---|
| `DATABASE_URL` | URL de conexão PostgreSQL (Neon/Render) | SQLite local |
| `SECRET_KEY` | Chave secreta do Django | — |
| `DEBUG` | Modo debug | `True` |
| `ALLOWED_HOSTS` | Hosts permitidos (separado por vírgula) | `*` |
| `POSTURE_THRESHOLD_CM` | Limiar de alerta de postura em cm | `25` |
| `CORS_ALLOWED_ORIGINS` | Origens permitidas para o frontend | `http://localhost:3000` |

## Como Rodar Localmente

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Frontend
```bash
cd frontend
# Abrir index.html no navegador, ou usar um servidor local:
python -m http.server 3000
```

## Deploy

### Backend → Render
1. Criar PostgreSQL no **Neon** (neon.tech) → copiar `DATABASE_URL`
2. Criar Web Service no **Render** → apontar para `backend/`
3. Configurar variáveis de ambiente
4. Build: `pip install -r requirements.txt`
5. Start: `gunicorn config.wsgi:application`

### Frontend → Vercel
1. Criar projeto no **Vercel** → apontar para `frontend/`
2. Configurar a URL do GraphQL no `index.html`
3. Deploy automático

## Tecnologias

- **Hardware**: Arduino UNO, HC-SR04, ESP-01S, Buzzer
- **Backend**: Python 3.10+, Django 5.x, Graphene-Django, Gunicorn, WhiteNoise
- **Banco**: PostgreSQL (Neon — gratuito)
- **Frontend**: HTML5, CSS3, JavaScript, Chart.js
- **Deploy**: Render (backend), Vercel (frontend)

## Equipe

Projeto desenvolvido para a disciplina de IoT — P2 Prof. Márcio Garrido.
