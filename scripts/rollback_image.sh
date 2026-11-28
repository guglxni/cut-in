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

previous=$(az containerapp show "${target[@]}" --query 'properties.template.containers[0].image' -o tsv)
[[ "${previous%%[:@]*}" == "${image%@*}" ]] || { echo "Rollback repository differs from the active image" >&2; exit 1; }
known=$(az containerapp revision list "${target[@]}" --all \
  --query "[?properties.template.containers[0].image=='$image'].name | [0]" -o tsv)
[[ -n "$known" ]] || { echo "Requested digest has no prior app revision" >&2; exit 1; }
revision=$(az containerapp update "${target[@]}" --image "$image" --query properties.latestRevisionName -o tsv)
[[ -n "$revision" ]] || exit 1
for attempt in {1..36}; do
  ready=$(az containerapp show "${target[@]}" --query properties.latestReadyRevisionName -o tsv)
  if [[ "$ready" == "$revision" ]]; then
    observed=$(az containerapp revision show "${target[@]}" --revision "$revision" \
      --query 'properties.template.containers[0].image' -o tsv)
    [[ "$observed" == "$image" ]] || { echo "Ready revision digest mismatch" >&2; exit 1; }
    printf 'Previous image %s\nRestored image %s\nReady revision %s\n' "$previous" "$observed" "$revision"
    exit 0
  fi
  if (( attempt < 36 )); then sleep 5; fi
done
echo "Rollback revision did not become ready" >&2
exit 1
