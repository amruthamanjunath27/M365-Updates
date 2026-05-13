# Azure Function Deployment Script with Triggers
# Run this script to deploy your function app with all triggers

param(
    [Parameter(Mandatory=$true)]
    [string]$ResourceGroupName,
    
    [Parameter(Mandatory=$true)]
    [string]$FunctionAppName,
    
    [Parameter(Mandatory=$false)]
    [string]$StorageAccountName = "$($FunctionAppName)storage"
)

Write-Host "Deploying Azure Function App: $FunctionAppName" -ForegroundColor Green

# Deploy the function app
Write-Host "Publishing function app..." -ForegroundColor Yellow
func azure functionapp publish $FunctionAppName --python

# Create storage queue for queue trigger
Write-Host "Creating storage queue..." -ForegroundColor Yellow
az storage queue create --name "m365-updates" --account-name $StorageAccountName

Write-Host "Deployment completed!" -ForegroundColor Green
Write-Host ""
Write-Host "Available endpoints:" -ForegroundColor Cyan
Write-Host "- Timer Trigger: Runs daily at 9:00 AM UTC"
Write-Host "- Hourly Check: Runs every 4 hours"
Write-Host "- Manual Trigger: https://$FunctionAppName.azurewebsites.net/api/manual-trigger"
Write-Host "- Webhook: https://$FunctionAppName.azurewebsites.net/api/webhook"
Write-Host "- Queue Trigger: Processes messages from 'm365-updates' queue"