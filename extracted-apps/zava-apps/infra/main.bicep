targetScope = 'resourceGroup'

@description('Environment name')
param environmentName string

@description('Azure region for resources')
param location string = resourceGroup().location

@description('AI Foundry project friendly name')
param aiProjectFriendlyName string = 'Zava Agent Project'

@description('AI Foundry project description')
param aiProjectDescription string = 'AI-powered sales analysis agent with voice assistant'

@description('PostgreSQL admin password')
@secure()
param postgresAdminPassword string = ''

@description('Tags to apply to all resources')
param tags object = {
  application: 'zava-agent'
  environment: environmentName
  managedBy: 'azd'
}

// Deploy Azure AI Foundry Hub and Project
module aiFoundry 'modules/ai-foundry.bicep' = {
  name: 'ai-foundry-deployment'
  params: {
    location: location
    environmentName: environmentName
    aiProjectFriendlyName: aiProjectFriendlyName
    aiProjectDescription: aiProjectDescription
    tags: tags
  }
}

// Deploy PostgreSQL database
module postgres 'modules/postgresql.bicep' = {
  name: 'postgresql-deployment'
  params: {
    location: location
    environmentName: environmentName
    tags: tags
    adminPassword: postgresAdminPassword
  }
}

// Deploy container registry
module acr 'modules/container-registry.bicep' = {
  name: 'acr-deployment'
  params: {
    location: location
    environmentName: environmentName
    tags: tags
  }
}

// Deploy container apps environment
module containerAppsEnv 'modules/container-apps-env.bicep' = {
  name: 'container-apps-env-deployment'
  params: {
    location: location
    environmentName: environmentName
    tags: tags
  }
}

// Outputs
output resourceGroupName string = resourceGroup().name
output containerRegistryName string = acr.outputs.containerRegistryName
output containerRegistryLoginServer string = acr.outputs.containerRegistryLoginServer
output containerAppsEnvironmentId string = containerAppsEnv.outputs.containerAppsEnvironmentId
output applicationInsightsConnectionString string = containerAppsEnv.outputs.applicationInsightsConnectionString
output aiServicesName string = aiFoundry.outputs.aiServicesName
output aiServicesId string = aiFoundry.outputs.aiServicesId
output aiServicesEndpoint string = aiFoundry.outputs.aiServicesEndpoint
output aiProjectName string = aiFoundry.outputs.aiProjectName
output aiProjectEndpoint string = aiFoundry.outputs.aiProjectEndpoint
output openAiEndpoint string = aiFoundry.outputs.openAiEndpoint
output postgresServerName string = postgres.outputs.postgresServerName
output postgresDatabaseName string = postgres.outputs.postgresDatabaseName
output postgresAdminUsername string = postgres.outputs.postgresAdminUsername
output postgresConnectionString string = postgres.outputs.postgresConnectionString
