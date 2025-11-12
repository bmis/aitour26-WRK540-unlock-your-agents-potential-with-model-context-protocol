@description('Azure region for resources')
param location string

@description('Environment name (e.g., test, prod)')
param environmentName string

@description('Tags to apply')
param tags object

@description('Principal ID of the MCP Server Managed Identity')
param mcpServerPrincipalId string = ''

@description('Principal ID of the Agent Service Managed Identity')
param agentServicePrincipalId string = ''

@secure()
@description('Administrator password for PostgreSQL')
param adminPassword string

var uniqueSuffix = take(uniqueString(resourceGroup().id), 10)
var postgresServerName = 'psql-${environmentName}-${uniqueSuffix}'
var databaseName = 'zava'
var adminUsername = 'zavaadmin'

// PostgreSQL Flexible Server with Entra ID authentication
resource postgresServer 'Microsoft.DBforPostgreSQL/flexibleServers@2023-03-01-preview' = {
  name: postgresServerName
  location: location
  tags: tags
  sku: {
    name: 'Standard_B2s'
    tier: 'Burstable'
  }
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    // Administrator credentials
    administratorLogin: adminUsername
    administratorLoginPassword: adminPassword
    // Enable Entra ID (Azure AD) authentication
    authConfig: {
      activeDirectoryAuth: 'Enabled'
      passwordAuth: 'Enabled' // Keep password auth for migration period
      tenantId: subscription().tenantId
    }
    version: '16'
    storage: {
      storageSizeGB: 32
      autoGrow: 'Enabled'
    }
    backup: {
      backupRetentionDays: 7
      geoRedundantBackup: 'Disabled'
    }
    highAvailability: {
      mode: 'Disabled'
    }
  }
}

// Firewall rule to allow Azure services
resource allowAzureServices 'Microsoft.DBforPostgreSQL/flexibleServers/firewallRules@2023-03-01-preview' = {
  name: 'AllowAzureServices'
  parent: postgresServer
  properties: {
    startIpAddress: '0.0.0.0'
    endIpAddress: '0.0.0.0'
  }
}

// Firewall rule to allow all IPs (for development)
resource allowAllIPs 'Microsoft.DBforPostgreSQL/flexibleServers/firewallRules@2023-03-01-preview' = {
  name: 'AllowAllIPs'
  parent: postgresServer
  properties: {
    startIpAddress: '0.0.0.0'
    endIpAddress: '255.255.255.255'
  }
}

// Configure pgvector extension
resource pgvectorConfiguration 'Microsoft.DBforPostgreSQL/flexibleServers/configurations@2023-03-01-preview' = {
  name: 'azure.extensions'
  parent: postgresServer
  properties: {
    value: 'VECTOR,UUID-OSSP'
    source: 'user-override'
  }
}

// Create database
resource database 'Microsoft.DBforPostgreSQL/flexibleServers/databases@2023-03-01-preview' = {
  name: databaseName
  parent: postgresServer
  properties: {
    charset: 'UTF8'
    collation: 'en_US.utf8'
  }
  dependsOn: [
    pgvectorConfiguration
  ]
}

output postgresServerName string = postgresServer.name
output postgresServerFqdn string = postgresServer.properties.fullyQualifiedDomainName
output postgresDatabaseName string = database.name
output postgresAdminUsername string = adminUsername
// Connection string for Managed Identity authentication (no password in string)
output postgresConnectionString string = 'postgresql://${postgresServer.properties.fullyQualifiedDomainName}:5432/${databaseName}?sslmode=require'
output postgresServerId string = postgresServer.id
