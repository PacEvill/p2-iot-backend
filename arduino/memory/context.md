# Memória de Contexto do Agente - P2 Márcio Wearable IoT

> **Atenção Novo Agente:** Leia este arquivo inteiramente antes de propor modificações. Ele contém o estado atual, regras de arquitetura e contexto do projeto.

## 1. Visão Geral do Projeto
Trata-se de um projeto acadêmico de IoT de monitoramento de postura (Disciplina ministrada pelo professor Márcio). O usuário final deve usar um *wearable* (HC-SR04 + ESP-01S + Arduino) que calcula a distância. Se a postura estiver errada (distância muito curta), ele alerta e envia os dados para um sistema web.

## 2. Arquitetura Final (Decidida e Implementada)
O projeto segue uma arquitetura separada (Microsserviços) orientada para custos zero em nuvem:

- **Hardware/Sensor (C++ / PlatformIO):**
  - **Localização:** `/home/diego_silva/Documentos/PlatformIO/Projects/p2-Marcio Wearable IoT/`
  - **Status:** Código finalizado. Ele envia requisições `POST` (REST) contendo `{"value": float}` para a API do backend. Não deve ser alterado (pois preserva a rede e lógica do grupo).

- **Backend (Python / Django 5.x):**
  - **Localização:** `/home/diego_silva/Documentos/arduino/backend/`
  - **Banco de Dados:** Utiliza PostgreSQL via provedor **Neon** (neon.tech) para persistência 100% gratuita na nuvem (evitando perda de dados se hospedado puramente no Render). Usa `dj-database-url` para gerenciar a URI local vs produção.
  - **Interface API:** 
    1. Endpoint REST (`/api/v1/sensors/1/reading/`) para o Arduino fazer POST dos dados da postura.
    2. Endpoint GraphQL (`/graphql/`) via `graphene-django` para o dashboard consultar dezenas de métricas numa única request (`stats`, `alertsByHour`, `latestReadings`).
  - **Hospedagem:** Planejado para ser hospedado no **Render** (como Web Service, ligando-se ao Neon DB).

- **Frontend (HTML / CSS / JS puros):**
  - **Localização:** `/home/diego_silva/Documentos/arduino/frontend/`
  - **Design:** Tema baseado em "Microsoft Power BI" e "Fluent Design", implementado com Glassmorphism e micro-interações de Hover.
  - **Funcionalidades:** Busca dados do GraphQL a cada 2s (`setInterval`). Gráficos gerados com *Chart.js*.
  - **Modo Escuro:** Possui botão de toggle (`[data-theme="dark"]`). A lógica resolve problemas de TDZ (Temporal Dead Zone) do Javascript recriando os gráficos (`chart.destroy()`) para não causar conflitos de tema nas paletas globais.
  - **Hospedagem:** Planejado para deploy estático na **Vercel** (`vercel.json` configurado).

## 3. Histórico de Bugs Críticos Resolvidos
- **CORS e Live Server:** O Django estava bloqueando acessos locais. Adicionamos `http://127.0.0.1:5500` nas origens liberadas no `settings.py` para permitir testes com VS Code Live Server.
- **Flickering de Tela (DOMException):** Havia um erro ao setar `classList.add('')` no painel de status que simulava falsas falhas no fetch. Corrigido para não usar strings vazias no JS do front.
- **Limpeza do PlatformIO:** Todo o antigo backend sujo que ficava na pasta do PlatformIO foi apagado para deixar o código em C++ isolado.

## 4. Próximos Passos (Checklist do Usuário)
- [ ] Criar banco gratuito na *Neon*.
- [ ] Subir o diretório `backend` no Render (Web Service), configurar as Variáveis de Ambiente (`DATABASE_URL`, `POSTURE_THRESHOLD_CM=25`, `CORS_ALLOWED_ORIGINS`).
- [ ] Fazer deploy do diretório `frontend` na Vercel (e apontar a constante `GRAPHQL_URL` do `index.html` para a URL de produção do Render).
- [ ] Mudar o IP/URL de destino diretamente no código do Arduino para disparar os posts reais para o Render.
