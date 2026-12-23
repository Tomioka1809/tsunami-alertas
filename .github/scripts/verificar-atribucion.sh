#!/usr/bin/env bash
# Falla si algún commit del rango tiene atribución a una IA (AGENTS.md, regla
# "sin atribución de IA"): trailer Co-authored-by con una IA, firma tipo
# "Generated with ...", línea que empieza con 🤖, o una IA como autor o committer.
#
# Uso: .github/scripts/verificar-atribucion.sh <base>..<head>
# En local, antes de abrir un PR:  .github/scripts/verificar-atribucion.sh origin/develop..HEAD
set -euo pipefail

rango="${1:?Uso: verificar-atribucion.sh <base>..<head>}"

IA='claude|anthropic|openai|codex|chatgpt|gpt-[0-9]|gemini|google-labs|antigravity|copilot|cursor|orca'
# Mismas reglas que .githooks/commit-msg. `\bai\b` evita falsos positivos como "main" o "mail".
PATRON_MENSAJE="^[[:space:]]*co-authored-by:.*(${IA}|noreply@anthropic|\[bot\])|(generated|created|written) (with|by) .*(${IA}|\bai\b)|^[[:space:]]*🤖"
PATRON_IDENTIDAD="(${IA})"

errores=0
for sha in $(git rev-list --no-merges "$rango"); do
  corto="${sha:0:7}"
  titulo="$(git log -1 --format='%s' "$sha")"

  if lineas="$(git log -1 --format='%B' "$sha" | grep -inE "$PATRON_MENSAJE")"; then
    echo "::error::${corto} \"${titulo}\": el mensaje tiene atribución a una IA:"
    echo "$lineas" | sed 's/^/    /'
    errores=$((errores + 1))
  fi

  identidad="$(git log -1 --format='%an <%ae> / %cn <%ce>' "$sha")"
  if echo "$identidad" | grep -qiE "$PATRON_IDENTIDAD"; then
    echo "::error::${corto} \"${titulo}\": autor o committer es una IA (${identidad})"
    errores=$((errores + 1))
  fi
done

total="$(git rev-list --no-merges --count "$rango")"
if [ "$errores" -gt 0 ]; then
  echo "Se encontraron ${errores} problema(s) en ${total} commit(s)."
  echo "Corrige el mensaje (git commit --amend o un rebase local antes de publicar) y vuelve a subir."
  exit 1
fi
echo "Sin atribución de IA en ${total} commit(s)."
