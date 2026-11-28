# Deploy Cut In with Azure CLI

CI-01 packages the React browser build and FastAPI control service in one Linux amd64 image. The container runs as UID 10001, listens on port 8080 and serves both the API and built assets. ACR Tasks does the build in Azure. Azure Container Apps pulls the image by digest using a user-assigned managed identity. Ordinary GitHub checks use npm and uv and have no Azure credentials.

```mermaid
flowchart LR
  Git[Reviewed Git commit] -->|az acr build| ACR[Azure Container Registry]
  ACR -->|Managed identity pulls digest| ACA[Azure Container Apps revision]
  AzureCLI[Operator or approved release job] -->|az containerapp create or update| ACA
  ACA --> Web[Browser build and health endpoints on port 8080]
```

The bootstrap container uses no storage, provider keys, customer data or live tools. It hosts the report and control surfaces only. The subset probes, patch reconstruction, OpenCode and hidden grading run in separately authorized Nasiko worker sandboxes. Keep raw sessions and private grader artifacts out of the Azure image and browser. [Architecture](../architecture.md) Follow the owning Unit for each new service and its network or state requirements.

## Select an Azure target

Use a dedicated, approved staging target. Run `az login` if your CLI session is expired. `az login --use-device-code` is available for terminal-based sign-in. Inspect the access and extension before deploying.

```bash
az version
az account list --query '[].{name:name,id:id,state:state}' -o table
az extension add --name containerapp --upgrade
az containerapp --help
```

Set the deployment values to the approved subscription, resource group and names. Registry names are globally unique and alphanumeric. The script passes the subscription ID on every Azure command.

```bash
export AZURE_SUBSCRIPTION='<subscription-guid>'
export AZURE_RESOURCE_GROUP='<staging-resource-group>'
export AZURE_LOCATION='<approved-azure-region>'
export AZURE_ACR_NAME='<globally-unique-registry-name>'
export AZURE_CONTAINER_APPS_ENV='<container-apps-environment>'
export AZURE_CONTAINER_APP_NAME='cut-in-staging'
export AZURE_PULL_IDENTITY_NAME='cut-in-acr-pull'
export AZURE_CONTAINER_APP_INGRESS='internal'
```

Internal ingress keeps the service reachable from permitted Azure networks. Set `external` only for an approved initial deployment that needs public HTTPS. For an existing app, the deploy command preserves ingress and scale settings. Add authentication and approve access before any external fixture, recording, control or admin route ships.

## Provision approved resources once

Skip creation for existing resources. Provisioning permissions, build permissions, and runtime pull permissions are separate. An approved principal can manage the selected staging resources and create role assignments. The deploy principal needs permission to queue and inspect ACR builds and manifests, read the target and identity, and create or update the app. The runtime identity needs pull access only. ACR Tasks, configured logging and active replicas can incur charges.

Register missing providers at subscription scope.

```bash
for provider in Microsoft.App Microsoft.ContainerRegistry Microsoft.ManagedIdentity Microsoft.OperationalInsights; do
  az provider register --subscription "$AZURE_SUBSCRIPTION" --namespace "$provider" --wait
done
```

Create the staging resources if approved. The environment command uses the Azure CLI's default logging setup.

```bash
az group create --subscription "$AZURE_SUBSCRIPTION" \
  --name "$AZURE_RESOURCE_GROUP" --location "$AZURE_LOCATION"

az acr create --subscription "$AZURE_SUBSCRIPTION" --resource-group "$AZURE_RESOURCE_GROUP" \
  --name "$AZURE_ACR_NAME" --location "$AZURE_LOCATION" --sku Basic --admin-enabled false

az containerapp env create --subscription "$AZURE_SUBSCRIPTION" \
  --name "$AZURE_CONTAINER_APPS_ENV" --resource-group "$AZURE_RESOURCE_GROUP" --location "$AZURE_LOCATION"

az identity create --subscription "$AZURE_SUBSCRIPTION" \
  --name "$AZURE_PULL_IDENTITY_NAME" --resource-group "$AZURE_RESOURCE_GROUP"
```

Configure the registry to accept ARM audience tokens for managed identity pulls. Check how the registry authorizes repositories before assigning the role. Use `AcrPull` in registry RBAC mode. Use `Container Registry Repository Reader` in ABAC repository-permissions mode, scoped to the `cut-in` repository with a condition when the registry is shared. The example below assumes a dedicated registry in RBAC mode.

```bash
export AZURE_REGISTRY_IDENTITY="$(az identity show --subscription "$AZURE_SUBSCRIPTION" \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_PULL_IDENTITY_NAME" --query id -o tsv)"

pull_principal=$(az identity show --subscription "$AZURE_SUBSCRIPTION" --ids "$AZURE_REGISTRY_IDENTITY" \
  --query principalId -o tsv)
registry_id=$(az acr show --subscription "$AZURE_SUBSCRIPTION" --name "$AZURE_ACR_NAME" --query id -o tsv)

az acr config authentication-as-arm update --subscription "$AZURE_SUBSCRIPTION" \
  --registry "$AZURE_ACR_NAME" --status enabled
az role assignment create --subscription "$AZURE_SUBSCRIPTION" \
  --assignee-object-id "$pull_principal" --assignee-principal-type ServicePrincipal \
  --role AcrPull --scope "$registry_id"
```

Role propagation can take several minutes. For an existing Cut In app with an approved identity change, attach the identity and set its registry binding before running the deploy script.

```bash
registry_server=$(az acr show --subscription "$AZURE_SUBSCRIPTION" \
  --name "$AZURE_ACR_NAME" --query loginServer -o tsv)
az containerapp identity assign --subscription "$AZURE_SUBSCRIPTION" --name "$AZURE_CONTAINER_APP_NAME" \
  --resource-group "$AZURE_RESOURCE_GROUP" --user-assigned "$AZURE_REGISTRY_IDENTITY"
az containerapp registry set --subscription "$AZURE_SUBSCRIPTION" --name "$AZURE_CONTAINER_APP_NAME" \
  --resource-group "$AZURE_RESOURCE_GROUP" --server "$registry_server" --identity "$AZURE_REGISTRY_IDENTITY"
```

[Deploy from code with ACR Tasks](https://learn.microsoft.com/en-us/azure/container-apps/tutorial-deploy-from-code) · [Pull images with managed identity](https://learn.microsoft.com/en-us/azure/container-apps/managed-identity-image-pull) · [ACR role directory](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-rbac-built-in-roles-directory)

## Build and deploy

Use these commands with an approved Azure target. Record Azure smoke evidence after executing the build and revision checks.

Run from the branch or checkout containing the deployment script. Supply the reviewed source commit. The command archives that commit's selected paths and uploads the allowlisted build context to ACR Tasks. Tests and the working tree’s local files are excluded. Keep tracked paths free of credentials, raw sessions and private evaluation material. ACR Tasks needs network access to the upstream image, npm and Python package registries.

```bash
bash scripts/deploy_azure.sh <reviewed-commit-sha>
```

Omitting the commit uses the current `HEAD`. The command tags the result `cut-in:<commit>`, resolves that tag to a registry digest, and sets the Container App image to `<login-server>/cut-in@sha256:…`. It creates a single-revision app on first use and verifies an existing app's environment, port, mode, pull identity and existing image repository before an update. It waits up to about three minutes for the target revision and verifies the digest on the ready revision. Run deployments to the same app serially. Keep the previous known-good digest available in ACR during rollout.

## GitHub Actions release

The `deploy-staging` job in the [workflow](../.github/workflows/ci.yml) runs after the host checks succeed for the same commit. It sends the committed build context to Azure using `az acr build`. Azure Container Apps pulls the resulting digest. The job serializes updates and verifies the ready revision. Its summary records the commit, digest and revision. The ACR build log identifies the cloud run. The following job verifies the live health and readiness JSON, loads the browser entry and fetches its referenced JavaScript. The target is the verified revision’s FQDN, so a concurrent later deployment cannot satisfy the smoke check for this image. Runner selection uses the app’s actual ingress configuration. External ingress uses a GitHub-hosted runner. For private ingress set the `azure-staging` variable `AZURE_SMOKE_RUNNER` to the label of a runner with DNS and network access to the app and Python 3 installed. It receives read-only repository access. If private access is unconfigured, the deployment summary records the HTTP check as pending.

1. Configure the GitHub environment `azure-staging` with a deployment branch rule for `main` and your staging reviewers. Give the Azure deployment principal the resource-scoped permissions described above. Configure its federated credential with issuer `https://token.actions.githubusercontent.com`, audience `api://AzureADTokenExchange` and subject `repo:guglxni/cut-in:environment:azure-staging`. [Azure OIDC setup](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure)
2. Set environment variables `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION`, `AZURE_RESOURCE_GROUP`, `AZURE_ACR_NAME`, `AZURE_CONTAINER_APPS_ENV`, `AZURE_CONTAINER_APP_NAME` and `AZURE_REGISTRY_IDENTITY` with `gh variable set NAME --env azure-staging`. The last value is the full ARM resource ID of the app's pull identity. Optional `AZURE_CONTAINER_APP_INGRESS` defaults to `internal`.
3. For the first release, run `gh workflow run ci.yml --ref main` and inspect the run with `gh run view`. Once the target is ready for continuous deployment, run `gh variable set AZURE_DEPLOY_ENABLED --body true` at repository scope. Successful pushes to main then run the same release job. Set the variable to `false` to return to manual releases. Pull requests run the credential-free checks.

## Verify the app over HTTP

For an approved external app, get the FQDN from Azure and probe its endpoints.

```bash
fqdn=$(az containerapp show --subscription "$AZURE_SUBSCRIPTION" \
  --name "$AZURE_CONTAINER_APP_NAME" --resource-group "$AZURE_RESOURCE_GROUP" \
  --query properties.configuration.ingress.fqdn -o tsv)
curl -fsS "https://$fqdn/healthz"
curl -fsS "https://$fqdn/readyz"
curl -fsS "https://$fqdn/" | grep -F '<title>Cut In</title>'
```

For internal ingress, use the same probes from a permitted client in the Azure network. If you only have CLI access, use the Container Apps console to verify the running container over loopback.

```bash
az containerapp exec --subscription "$AZURE_SUBSCRIPTION" \
  --name "$AZURE_CONTAINER_APP_NAME" --resource-group "$AZURE_RESOURCE_GROUP" --command /bin/sh
```

Inside the container console, check liveness, web asset readiness, and the browser entry point.

```bash
python -c 'from urllib.request import urlopen; print(urlopen("http://127.0.0.1:8080/healthz").read().decode())'
python -c 'from urllib.request import urlopen; print(urlopen("http://127.0.0.1:8080/readyz").read().decode())'
python -c 'from urllib.request import urlopen; assert b"<title>Cut In</title>" in urlopen("http://127.0.0.1:8080/").read()'
```

Expected JSON bodies are `{"status":"ok"}` and `{"status":"ready"}`. A configured web root missing the browser build returns 503 on readiness. Azure Container Apps readiness tracks replica startup. The HTTP checks establish that the intended API and browser build respond. [Health probes](https://learn.microsoft.com/en-us/azure/container-apps/health-probes) · [Container console](https://learn.microsoft.com/en-us/azure/container-apps/container-console)

## Diagnose and roll back

Start with the ACR run and Azure system logs. Inspect the image and revision that actually became ready.

```bash
az acr task list-runs --subscription "$AZURE_SUBSCRIPTION" --registry "$AZURE_ACR_NAME" -o table
az containerapp revision list --subscription "$AZURE_SUBSCRIPTION" \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_CONTAINER_APP_NAME" -o table
az containerapp logs show --subscription "$AZURE_SUBSCRIPTION" \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_CONTAINER_APP_NAME" --type system --tail 40
```

| Symptom | Check |
| --- | --- |
| Registry build fails before dependency install | ACR Tasks capability and quota, provider registration, ACR build permission, Dockerfile path |
| Dependency build fails | npm and uv locks, public package access from ACR workers, base image tag and architecture |
| App reports image pull failure | Identity attachment and registry binding, role mode, ARM audience setting, RBAC propagation and registry reachability |
| Revision fails to become ready | Correct digest, revision logs, port 8080 ingress, startup, memory and the image runtime command |
| Health works and readiness fails | Verify the selected image includes the built browser entry point and assets |
| Internal app returns an ingress error from the internet | Run the smoke from an authorized Azure network or use the console |

In single-revision mode the previous ready revision keeps serving while Azure prepares its replacement. To restore a known-good image, use its exact recorded registry digest. Verify revision and HTTP checks again before concluding recovery.

```bash
az containerapp update --subscription "$AZURE_SUBSCRIPTION" --resource-group "$AZURE_RESOURCE_GROUP" \
  --name "$AZURE_CONTAINER_APP_NAME" --image '<registry>/cut-in@sha256:<known-good-digest>'
```

This changes the application image, preserving app settings. Durable state, migration and staging-release rollback have separate procedures. Retire disposable resources only after approval, and retain the required image and release evidence. [Revision behavior](https://learn.microsoft.com/en-us/azure/container-apps/revisions) · [Deployment troubleshooting](https://learn.microsoft.com/en-us/azure/container-apps/troubleshoot-deployment-errors) · [Operations](OPERATIONS.md)
