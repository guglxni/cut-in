#!/usr/bin/env bash
# Restore the report image by digest (CI-27). Prints the commands unless --execute is given.
# Moves no policy pointer: that is a separate authorized compare-and-set (gate.Staging.rollback).
set -euo pipefail

usage() { echo "usage: $0 <registry>/cut-in@sha256:<digest> [--execute]" >&2; exit 2; }
[[ $# -ge 1 && $# -le 2 ]] || usage
image="$1"
[[ "$image" =~ ^[a-z0-9.-]+/cut-in@sha256:[0-9a-f]{64}$ ]] || usage
[[ $# -eq 1 || "$2" == "--execute" ]] || usage
: "${AZURE_SUBSCRIPTION:?}" "${AZURE_RESOURCE_GROUP:?}" "${AZURE_CONTAINER_APP_NAME:?}"

target=(--subscription "$AZURE_SUBSCRIPTION" --resource-group "$AZURE_RESOURCE_GROUP"
        --name "$AZURE_CONTAINER_APP_NAME")

if [[ "${2:-}" != "--execute" ]]; then
  echo "dry run, nothing changed:"
  printf '%q ' az containerapp update "${target[@]}" --image "$image"; echo
  exit 0
fi

echo "before: $(az containerapp show "${target[@]}" --query 'properties.template.containers[0].image' -o tsv)"
az containerapp update "${target[@]}" --image "$image" --output none
after="$(az containerapp show "${target[@]}" --query 'properties.template.containers[0].image' -o tsv)"
echo "after: $after"
echo "ready revision: $(az containerapp show "${target[@]}" --query properties.latestReadyRevisionName -o tsv)"
[[ "$after" == "$image" ]] || { echo "image does not match the requested digest" >&2; exit 1; }
echo "now run the HTTP smoke checks and confirm the ready revision is the new one"
