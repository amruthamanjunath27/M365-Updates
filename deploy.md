# Azure Function Deployment Guide

## Prerequisites
1. Azure CLI installed
2. Azure Functions Core Tools installed
3. Python 3.9+ installed

## Local Development

### 1. Install Azure Functions Core Tools
```bash
npm install -g azure-functions-core-tools@4 --unsafe-perm true
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Locally
```bash
func start
```

## Azure Deployment

### 1. Login to Azure
```bash
az login
```

### 2. Create Resource Group
```bash
az group create --name rg-m365-monitor --location eastus
```

### 3. Create Storage Account
```bash
az storage account create --name stm365monitor --resource-group rg-m365-monitor --location eastus --sku Standard_LRS
```

### 4. Create Function App
```bash
az functionapp create --resource-group rg-m365-monitor --consumption-plan-location eastus --runtime python --runtime-version 3.9 --functions-version 4 --name func-m365-monitor --storage-account stm365monitor
```

### 5. Configure Environment Variables
```bash
az functionapp config appsettings set --name func-m365-monitor --resource-group rg-m365-monitor --settings @appsettings.json
```

### 6. Deploy Function
```bash
func azure functionapp publish func-m365-monitor
```

## Environment Variables to Set in Azure

Create `appsettings.json` with your configuration:
```json
[
  {
    "name": "OPENAI_API_KEY",
    "value": "your-openai-api-key"
  },
  {
    "name": "TEAMS_WEBHOOK_URL", 
    "value": "your-teams-webhook-url"
  },
  {
    "name": "ALLOWED_PRODUCTS",
    "value": "intune,defender,purview"
  }
]
```

## Timer Schedule
- Current schedule: Daily at 9:00 AM UTC
- To change: Modify the `schedule` parameter in `function_app.py`
- CRON format: `"second minute hour day month dayofweek"`

## Manual Testing
- HTTP endpoint: `https://func-m365-monitor.azurewebsites.net/api/manual-trigger`
- Add `?hours=24` parameter to specify lookback period