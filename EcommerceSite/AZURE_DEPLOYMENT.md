# Azure Deployment Guide

This guide provides step-by-step instructions for deploying the Modern E-commerce application to Azure using either Azure App Service or Azure Container Apps.

## Prerequisites

- Azure account with active subscription
- Azure CLI installed (`az --version` to verify)
- Docker installed (for container deployment)
- Application code ready

## Option 1: Deploy to Azure App Service (Web App for Containers)

### Step 1: Login to Azure

```bash
az login
az account set --subscription <your-subscription-id>
```

### Step 2: Create Resource Group

```bash
az group create \
  --name ecommerce-rg \
  --location eastus
```

### Step 3: Create Azure Container Registry (ACR)

```bash
az acr create \
  --resource-group ecommerce-rg \
  --name ecommerceacr \
  --sku Basic \
  --admin-enabled true
```

Get ACR credentials:
```bash
az acr credential show --name ecommerceacr --resource-group ecommerce-rg
```

### Step 4: Build and Push Docker Image

Login to ACR:
```bash
az acr login --name ecommerceacr
```

Build and push image:
```bash
# From the EcommerceSite directory
docker build -t ecommerceacr.azurecr.io/ecommerce-app:v1 .
docker push ecommerceacr.azurecr.io/ecommerce-app:v1
```

### Step 5: Create Azure Database (PostgreSQL)

```bash
az postgres flexible-server create \
  --resource-group ecommerce-rg \
  --name ecommerce-db \
  --location eastus \
  --admin-user adminuser \
  --admin-password <strong-password> \
  --sku-name Standard_B1ms \
  --tier Burstable \
  --version 14 \
  --storage-size 32 \
  --public-access 0.0.0.0

# Create database
az postgres flexible-server db create \
  --resource-group ecommerce-rg \
  --server-name ecommerce-db \
  --database-name ecommerce
```

### Step 6: Create App Service Plan

```bash
az appservice plan create \
  --name ecommerce-plan \
  --resource-group ecommerce-rg \
  --is-linux \
  --sku B1
```

### Step 7: Create Web App

```bash
az webapp create \
  --resource-group ecommerce-rg \
  --plan ecommerce-plan \
  --name ecommerce-app-unique \
  --deployment-container-image-name ecommerceacr.azurecr.io/ecommerce-app:v1
```

### Step 8: Configure Container Registry Access

```bash
az webapp config container set \
  --name ecommerce-app-unique \
  --resource-group ecommerce-rg \
  --docker-custom-image-name ecommerceacr.azurecr.io/ecommerce-app:v1 \
  --docker-registry-server-url https://ecommerceacr.azurecr.io \
  --docker-registry-server-user ecommerceacr \
  --docker-registry-server-password <acr-password>
```

### Step 9: Configure Environment Variables

```bash
# Get PostgreSQL connection string
PG_CONNECTION_STRING=$(az postgres flexible-server show-connection-string \
  --server-name ecommerce-db \
  --database-name ecommerce \
  --admin-user adminuser \
  --admin-password <password> \
  --query connectionStrings.python \
  --output tsv)

# Set application settings
az webapp config appsettings set \
  --resource-group ecommerce-rg \
  --name ecommerce-app-unique \
  --settings \
    ENVIRONMENT=production \
    SECRET_KEY=$(openssl rand -hex 32) \
    DATABASE_URL="$PG_CONNECTION_STRING" \
    DATABASE_URL_ASYNC="$PG_CONNECTION_STRING" \
    WEBSITES_PORT=8000 \
    PYTHONUNBUFFERED=1
```

### Step 10: Run Database Migrations

Connect via SSH or use Azure CLI:
```bash
az webapp ssh --resource-group ecommerce-rg --name ecommerce-app-unique

# Inside the container
alembic upgrade head
python seed_data.py  # Optional: seed initial data
```

### Step 11: Enable Continuous Deployment (Optional)

```bash
az webapp deployment container config \
  --resource-group ecommerce-rg \
  --name ecommerce-app-unique \
  --enable-cd true
```

---

## Option 2: Deploy to Azure Container Apps

### Step 1-4: Same as Above (Login, Resource Group, ACR, Build Image)

### Step 5: Create Container Apps Environment

```bash
az containerapp env create \
  --name ecommerce-env \
  --resource-group ecommerce-rg \
  --location eastus
```

### Step 6: Create Azure Database (Same as Option 1)

### Step 7: Deploy Container App

```bash
az containerapp create \
  --name ecommerce-app \
  --resource-group ecommerce-rg \
  --environment ecommerce-env \
  --image ecommerceacr.azurecr.io/ecommerce-app:v1 \
  --target-port 8000 \
  --ingress external \
  --registry-server ecommerceacr.azurecr.io \
  --registry-username ecommerceacr \
  --registry-password <acr-password> \
  --env-vars \
    ENVIRONMENT=production \
    SECRET_KEY=<your-secret-key> \
    DATABASE_URL=<postgres-connection-string> \
    PORT=8000 \
  --cpu 0.5 \
  --memory 1.0Gi \
  --min-replicas 1 \
  --max-replicas 3
```

---

## Configure Azure Storage for Static Files (Optional)

### Create Storage Account

```bash
az storage account create \
  --name ecommercestorage \
  --resource-group ecommerce-rg \
  --location eastus \
  --sku Standard_LRS
```

### Create Blob Container

```bash
az storage container create \
  --name static \
  --account-name ecommercestorage \
  --public-access blob
```

### Upload Static Files

```bash
az storage blob upload-batch \
  --account-name ecommercestorage \
  --destination static \
  --source ./app/static
```

### Update App Settings

```bash
az webapp config appsettings set \
  --resource-group ecommerce-rg \
  --name ecommerce-app-unique \
  --settings \
    AZURE_STORAGE_ACCOUNT=ecommercestorage \
    AZURE_CDN_URL=https://ecommercestorage.blob.core.windows.net/static
```

---

## Configure Custom Domain (Optional)

### Add Custom Domain

```bash
az webapp config hostname add \
  --webapp-name ecommerce-app-unique \
  --resource-group ecommerce-rg \
  --hostname www.yourdomain.com
```

### Enable HTTPS

```bash
az webapp config ssl bind \
  --resource-group ecommerce-rg \
  --name ecommerce-app-unique \
  --certificate-thumbprint <cert-thumbprint> \
  --ssl-type SNI
```

---

## Monitoring and Logging

### Enable Application Insights

```bash
az monitor app-insights component create \
  --app ecommerce-insights \
  --location eastus \
  --resource-group ecommerce-rg \
  --application-type web

# Get instrumentation key
INSTRUMENTATION_KEY=$(az monitor app-insights component show \
  --app ecommerce-insights \
  --resource-group ecommerce-rg \
  --query instrumentationKey \
  --output tsv)

# Add to app settings
az webapp config appsettings set \
  --resource-group ecommerce-rg \
  --name ecommerce-app-unique \
  --settings APPINSIGHTS_INSTRUMENTATIONKEY=$INSTRUMENTATION_KEY
```

### View Logs

```bash
# Stream logs
az webapp log tail --resource-group ecommerce-rg --name ecommerce-app-unique

# Download logs
az webapp log download --resource-group ecommerce-rg --name ecommerce-app-unique
```

---

## Scaling

### Scale Up (Vertical)

```bash
az appservice plan update \
  --name ecommerce-plan \
  --resource-group ecommerce-rg \
  --sku P1V2
```

### Scale Out (Horizontal)

```bash
az appservice plan update \
  --name ecommerce-plan \
  --resource-group ecommerce-rg \
  --number-of-workers 3
```

### Auto-scaling

```bash
az monitor autoscale create \
  --resource-group ecommerce-rg \
  --resource ecommerce-plan \
  --resource-type Microsoft.Web/serverfarms \
  --name ecommerce-autoscale \
  --min-count 1 \
  --max-count 5 \
  --count 1

az monitor autoscale rule create \
  --resource-group ecommerce-rg \
  --autoscale-name ecommerce-autoscale \
  --condition "Percentage CPU > 70 avg 5m" \
  --scale out 1
```

---

## Environment Variables Reference

Required environment variables for production:

- `ENVIRONMENT`: Set to "production"
- `SECRET_KEY`: Strong secret key for JWT tokens (use `openssl rand -hex 32`)
- `DATABASE_URL`: PostgreSQL connection string
- `DATABASE_URL_ASYNC`: Async PostgreSQL connection string
- `ALLOWED_HOSTS`: Comma-separated list of allowed hosts
- `CORS_ORIGINS`: Comma-separated list of CORS origins

Optional:
- `AZURE_STORAGE_ACCOUNT`: Azure Storage account name
- `AZURE_STORAGE_CONNECTION_STRING`: Azure Storage connection string
- `AZURE_CDN_URL`: CDN URL for static files
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `PORT`: Port to run the application (default: 8000)
- `WEBSITES_PORT`: Azure-specific port variable

---

## Troubleshooting

### Application Won't Start

1. Check logs: `az webapp log tail`
2. Verify environment variables are set
3. Ensure database connection string is correct
4. Check if migrations have been run

### Database Connection Issues

1. Verify firewall rules allow App Service IP
2. Check connection string format
3. Ensure database exists and credentials are correct

### Static Files Not Loading

1. Verify static file path configuration
2. Check if files exist in the container
3. Consider using Azure Storage + CDN for production

### Performance Issues

1. Scale up the App Service Plan
2. Enable Application Insights for monitoring
3. Consider adding caching (Azure Cache for Redis)
4. Optimize database queries

---

## CI/CD with GitHub Actions (Optional)

Create `.github/workflows/azure-deploy.yml`:

```yaml
name: Deploy to Azure

on:
  push:
    branches: [ main ]

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Login to Azure
      uses: azure/login@v1
      with:
        creds: ${{ secrets.AZURE_CREDENTIALS }}
    
    - name: Build and push Docker image
      run: |
        az acr build --registry ecommerceacr \
          --image ecommerce-app:${{ github.sha }} \
          --file Dockerfile .
    
    - name: Deploy to Web App
      run: |
        az webapp config container set \
          --name ecommerce-app-unique \
          --resource-group ecommerce-rg \
          --docker-custom-image-name ecommerceacr.azurecr.io/ecommerce-app:${{ github.sha }}
```

---

## Cleanup (Delete Resources)

```bash
az group delete --name ecommerce-rg --yes --no-wait
```

---

## Additional Resources

- [Azure App Service Documentation](https://docs.microsoft.com/azure/app-service/)
- [Azure Container Apps Documentation](https://docs.microsoft.com/azure/container-apps/)
- [Azure Database for PostgreSQL](https://docs.microsoft.com/azure/postgresql/)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
