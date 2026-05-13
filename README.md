# M365 Update Monitor

Azure Function app that monitors Microsoft 365 updates and sends notifications to Teams.

## Features

- Fetches updates from Microsoft 365 Roadmap
- AI-powered summarization with Azure OpenAI
- Teams webhook notifications
- Clean, structured update format

## Setup

1. Configure environment variables in Azure Function App settings
2. Deploy using GitHub Actions or Azure CLI
3. Set up timer trigger for automated monitoring

## Environment Variables

- `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_API_KEY`
- `AZURE_OPENAI_DEPLOYMENT`
- `GRAPH_TENANT_ID`
- `GRAPH_CLIENT_ID`
- `GRAPH_CLIENT_SECRET`
- `TEAMS_WEBHOOK_URL`
- `ALLOWED_PRODUCTS`