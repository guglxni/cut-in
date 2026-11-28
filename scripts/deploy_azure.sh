#!/usr/bin/env bash
set -euo pipefail

: "${AZURE_SUBSCRIPTION:?Set AZURE_SUBSCRIPTION to the deployment subscription ID}"
: "${AZURE_RESOURCE_GROUP:?Set AZURE_RESOURCE_GROUP to the app resource group}"
: "${AZURE_ACR_NAME:?Set AZURE_ACR_NAME to the registry name}"
: "${AZURE_CONTAINER_APPS_ENV:?Set AZURE_CONTAINER_APPS_ENV to the environment name}"
: "${AZURE_CONTAINER_APP_NAME:?Set AZURE_CONTAINER_APP_NAME to the app name}"
: "${AZURE_REGISTRY_IDENTITY:?Set AZURE_REGISTRY_IDENTITY to the pull identity resource ID}"

fail() {
  printf 'Azure deployment: %s\n' "$*" >&2
  exit 1
}

ingress=${AZURE_CONTAINER_APP_INGRESS:-internal}
[[ "$ingress" == internal || "$ingress" == external ]] || fail "Use internal or external ingress."
[[ "$AZURE_SUBSCRIPTION" =~ ^[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}$ ]] ||
  fail "Use the subscription ID instead of its display name."
[[ "$AZURE_CONTAINER_APP_NAME" =~ ^[a-z][a-z0-9-]{0,30}[a-z0-9]$ || "$AZURE_CONTAINER_APP_NAME" =~ ^[a-z]$ ]] ||
  fail "Use a valid Container App name."
[[ "$AZURE_CONTAINER_APP_NAME" != *--* ]] || fail "Consecutive dashes are invalid in a Container App name."

azure() {
  az "$@" --subscription "$AZURE_SUBSCRIPTION" --only-show-errors
}

# Without an argument, publish the committed HEAD of this checkout.
[[ $# -le 1 ]] || fail "Usage: bash scripts/deploy_azure.sh [git-revision]"
cd "$(git rev-parse --show-toplevel)"
commit=$(git rev-parse --verify --end-of-options "${1:-HEAD}^{commit}")
image_tag="cut-in:$commit"
registry_server=$(azure acr show --name "$AZURE_ACR_NAME" --query loginServer -o tsv)
[[ -n "$registry_server" ]] || fail "Registry login server is unavailable."
environment_id=$(azure containerapp env show --name "$AZURE_CONTAINER_APPS_ENV" \
  --resource-group "$AZURE_RESOURCE_GROUP" --query id -o tsv)
[[ -n "$environment_id" ]] || fail "Container Apps environment ID is unavailable."
identity_id=$(azure identity show --ids "$AZURE_REGISTRY_IDENTITY" --query id -o tsv)
[[ -n "$identity_id" ]] || fail "Pull identity ID is unavailable."

app_args=(--name "$AZURE_CONTAINER_APP_NAME" --resource-group "$AZURE_RESOURCE_GROUP")
existing_app=$(azure containerapp list --resource-group "$AZURE_RESOURCE_GROUP" \
  --query "[?name=='$AZURE_CONTAINER_APP_NAME'].name | [0]" -o tsv)
if [[ -n "$existing_app" ]]; then
  existing_environment=$(azure containerapp show "${app_args[@]}" \
    --query 'properties.environmentId || properties.managedEnvironmentId' -o tsv)
  [[ "$existing_environment" == "$environment_id" ]] || fail "Existing app uses another environment."
  existing_pull_identity=$(azure containerapp show "${app_args[@]}" \
    --query "properties.configuration.registries[?server=='$registry_server'].identity | [0]" -o tsv)
  [[ "$existing_pull_identity" == "$identity_id" ]] ||
    fail "Existing app registry identity differs. See the Azure runbook."
  existing_mode=$(azure containerapp show "${app_args[@]}" \
    --query properties.configuration.activeRevisionsMode -o tsv)
  [[ "$existing_mode" == Single ]] || fail "This deploy script requires single revision mode."
  existing_port=$(azure containerapp show "${app_args[@]}" \
    --query properties.configuration.ingress.targetPort -o tsv)
  [[ "$existing_port" == 8080 ]] || fail "Existing app ingress must target port 8080."
  existing_image=$(azure containerapp show "${app_args[@]}" \
    --query 'properties.template.containers[0].image' -o tsv)
  case "$existing_image" in
    "$registry_server/cut-in:"* | "$registry_server/cut-in@"*) ;;
    *) fail "Existing app is not running an image from the Cut In repository." ;;
  esac
fi

# Send the build inputs from the selected commit, excluding tests and local configuration.
context=$(mktemp -d)
trap 'rm -rf "$context"' EXIT
git archive "$commit" .dockerignore Dockerfile package.json package-lock.json \
  apps/web/package.json apps/web/tsconfig.json apps/web/index.html apps/web/src \
  services/control/pyproject.toml services/control/uv.lock services/control/cut_in_control |
  tar -xf - -C "$context"
azure acr build --registry "$AZURE_ACR_NAME" --image "$image_tag" \
  --platform linux/amd64 --file Dockerfile "$context"
digest=$(azure acr manifest show-metadata --registry "$AZURE_ACR_NAME" \
  --name "$image_tag" --query digest -o tsv)
[[ "$digest" =~ ^sha256:[0-9a-f]{64}$ ]] || fail "Registry returned no usable image digest."
image="$registry_server/cut-in@$digest"
latest_args=(--query properties.latestRevisionName -o tsv)
if [[ -z "$existing_app" ]]; then
  revision=$(azure containerapp create "${app_args[@]}" --environment "$environment_id" \
    --image "$image" --registry-server "$registry_server" --registry-identity "$identity_id" \
    --user-assigned "$identity_id" --revisions-mode single --ingress "$ingress" \
    --target-port 8080 --min-replicas 1 --max-replicas 2 --cpu 0.25 --memory 0.5Gi "${latest_args[@]}")
else
  revision=$(azure containerapp update "${app_args[@]}" --image "$image" "${latest_args[@]}")
fi
[[ -n "$revision" ]] || fail "Azure returned no revision name."

for attempt in {1..36}; do
  ready=$(azure containerapp show "${app_args[@]}" --query properties.latestReadyRevisionName -o tsv)
  if [[ "$ready" == "$revision" ]]; then
    ready_image=$(azure containerapp revision show "${app_args[@]}" --revision "$revision" \
      --query 'properties.template.containers[0].image' -o tsv)
    [[ "$ready_image" == "$image" ]] || fail "Ready revision references an unexpected image."
    printf 'Commit %s\nImage %s\nReady revision %s\n' "$commit" "$image" "$revision"
    if [[ -n ${GITHUB_OUTPUT:-} ]]; then
      [[ "$revision" =~ ^[a-z0-9-]+$ ]] || fail "Unexpected revision name."
      printf 'revision=%s\n' "$revision" >> "$GITHUB_OUTPUT"
    fi
    if [[ -n ${GITHUB_STEP_SUMMARY:-} ]]; then
      printf '### Azure staging deployment\n\n| Commit | ACR image | Ready revision |\n| --- | --- | --- |\n| `%s` | `%s` | `%s` |\n' \
        "$commit" "$image" "$revision" >> "$GITHUB_STEP_SUMMARY"
    fi
    exit 0
  fi
  if (( attempt < 36 )); then sleep 5; fi
done
fail "Revision $revision did not become ready. Check system logs and the previous revision."
