@description('Azure region for resources')
param location string

@description('Environment name (e.g., test, prod)')
param environmentName string

@description('AI Project friendly name')
param aiProjectFriendlyName string

@description('AI Project description')
param aiProjectDescription string

@description('Tags to apply')
param tags object

var uniqueSuffix = take(uniqueString(resourceGroup().id), 8)
var aiServicesName = 'fdy-${environmentName}-${uniqueSuffix}'
var aiProjectName = 'prj-${environmentName}-${uniqueSuffix}'

// AI Services account (replaces Hub + Project architecture)
resource aiServices 'Microsoft.CognitiveServices/accounts@2025-09-01' = {
  name: aiServicesName
  location: location
  tags: tags
  kind: 'AIServices'
  identity: {
    type: 'SystemAssigned'
  }
  sku: {
    name: 'S0'
  }
  properties: {
    customSubDomainName: aiServicesName
    publicNetworkAccess: 'Enabled'
    allowProjectManagement: true
    networkAcls: {
      defaultAction: 'Allow'
    }
  }
}

// AI Project as child resource
resource aiProject 'Microsoft.CognitiveServices/accounts/projects@2025-09-01' = {
  parent: aiServices
  name: aiProjectName
  location: location
  kind: 'AIServices'
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    friendlyName: aiProjectFriendlyName
    description: aiProjectDescription
  }
}

output aiServicesId string = aiServices.id
output aiServicesName string = aiServices.name
output aiServicesEndpoint string = aiServices.properties.endpoint
output aiProjectId string = aiProject.id
output aiProjectName string = aiProject.name
output aiProjectEndpoint string = 'https://${aiServicesName}.services.ai.azure.com/api/projects/${aiProjectName}'
output openAiEndpoint string = 'https://${aiServicesName}.openai.azure.com/'
