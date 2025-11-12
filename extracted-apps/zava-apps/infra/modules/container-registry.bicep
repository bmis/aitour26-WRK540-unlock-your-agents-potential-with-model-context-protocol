@description('Azure region for resources')
param location string

@description('Environment name (e.g., test, prod)')
param environmentName string

@description('Tags to apply')
param tags object

// ACR name cannot contain hyphens, so we remove them from environment name
var containerRegistryName = 'acr${replace(environmentName, '-', '')}${take(uniqueString(resourceGroup().id), 8)}'

resource containerRegistry 'Microsoft.ContainerRegistry/registries@2023-07-01' = {
  name: containerRegistryName
  location: location
  tags: tags
  sku: {
    name: 'Basic'
  }
  properties: {
    adminUserEnabled: true
    publicNetworkAccess: 'Enabled'
  }
}

output containerRegistryName string = containerRegistry.name
output containerRegistryLoginServer string = containerRegistry.properties.loginServer
output containerRegistryId string = containerRegistry.id
