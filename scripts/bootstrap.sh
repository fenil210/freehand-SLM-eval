#!/usr/bin/env bash
# Restore verified upstream sources, and optionally the Linux CPU runtime/weights.
set -euo pipefail
cd "$(dirname "$0")/.."
usage() { printf '%s\n' 'Usage: bash scripts/bootstrap.sh sources|all' >&2; }
mode=${1:-}
if [[ $# != 1 || ! "$mode" =~ ^(sources|all)$ ]]; then
  usage
  exit 2
fi
if [[ "$mode" == all && "$(uname -sm)" != "Linux x86_64" ]]; then
  echo "The pinned llama.cpp binary requires Linux x86-64." >&2
  exit 2
fi

fetch() {
  local url=$1 target=$2 digest=$3 partial
  if [[ ! -f "$target" ]]; then
    partial=$(mktemp "$target.part.XXXXXX")
    if ! curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 --max-time 900 "$url" -o "$partial" ||
       ! printf '%s  %s\n' "$digest" "$partial" | sha256sum -c -; then
      rm -f -- "$partial"
      return 1
    fi
    mv -- "$partial" "$target"
  fi
  printf '%s  %s\n' "$digest" "$target" | sha256sum -c -
}

extract() (
  set -euo pipefail
  local archive=$1 destination=$2 temp
  [[ ! -e "$destination" ]] || return 0
  temp=$(mktemp -d "$destination.part.XXXXXX")
  trap 'rm -rf -- "$temp"' EXIT
  tar --extract --gzip --file="$archive" --directory="$temp" --strip-components=1 --no-same-owner --no-same-permissions
  mv -T -- "$temp" "$destination"
)

version=890235e3245e0ce34ab41c42e99431d48497c266
fetch "https://codeload.github.com/microsoft/FreeHand/tar.gz/$version" \
  upstream-freehand.tar.gz 48e9822fefffde6a7aab05d06598382223df5a5cfa5c7947c5cddb29fd7a7de3
extract upstream-freehand.tar.gz src

cd phase1/infoorg
bash restore-infoorg.sh
bash restore-controls.sh
bash restore-recap-dev.sh
bash restore-comparative.sh
cd ../..

if [[ "$mode" == all ]]; then
  release=b13034
  archive=llama-$release-bin-ubuntu-x64.tar.gz
  fetch "https://github.com/ggml-org/llama.cpp/releases/download/$release/$archive" \
    "phase1/setup/$archive" 481b8b0411d9a0e0147b159ebcd3eab20a23cc602d9615f97e748b73266e3c39
  extract "phase1/setup/$archive" "phase1/setup/llama-$release"
  IFS=$'\t' read -r repo rev filename digest size < phase1/setup/qwen4-pin.tsv
  [[ "$repo" == bartowski/Qwen_Qwen3-4B-Instruct-2507-GGUF && "$rev" =~ ^[a-f0-9]{40}$ ]]
  [[ "$filename" == Qwen_Qwen3-4B-Instruct-2507-Q4_K_M.gguf && "$digest" =~ ^[a-f0-9]{64}$ && "$size" =~ ^[0-9]+$ ]]
  fetch "https://huggingface.co/$repo/resolve/$rev/$filename?download=true" "phase1/setup/$filename" "$digest"
  [[ $(wc -c < "phase1/setup/$filename") -eq $size ]]
fi
