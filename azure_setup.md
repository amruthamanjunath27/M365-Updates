# Azure Function Setup Guide

## Environment Variables Required

Set these in Azure Portal → Function App → Configuration → Application Settings:

```
TEAMS_WEBHOOK_URL=https://your-org.webhook.office.com/webhookb2/...
OPENAI_API_KEY=sk-...
AZURE_CLIENT_ID=your-app-registration-id
AZURE_CLIENT_SECRET=your-app-secret
AZURE_TENANT_ID=your-tenant-id
```

## Function Endpoints

- **Timer Trigger**: Runs daily at 9:00 AM UTC automatically
- **Manual Trigger**: `https://<app-name>.azurewebsites.net/api/manual-trigger?hours=24`

## Verification Steps

1. Check Function App logs in Azure Portal
2. Test manual trigger endpoint
3. Verify Teams webhook receives notifications
4. Monitor daily execution at 9:00 AM UTC

## Troubleshooting

- Check Application Insights for detailed logs
- Verify all environment variables are set
- Test Teams webhook URL separately
- Ensure Function App has internet access