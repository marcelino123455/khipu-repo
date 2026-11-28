#!/usr/bin/env bash
# Descarga los datos y materiales oficiales de la Hackatón Global del Quipu 2026
# y verifica los SHA-256 del corpus Open Quipu (commit fijado por la organización).
# Uso: bash scripts/descargar_recursos.sh   (desde la raíz del repo)
set -euo pipefail

cd "$(dirname "$0")/.."

SITE="https://hackatonquipu.com"
COMMIT="00f56d77fd021ead55177dd046c34340638c2609"
RAW="https://raw.githubusercontent.com/open-quipu/quipus/${COMMIT}"

mkdir -p data/small data/medium data/large data/huanuco docs/fuentes

fetch() { echo "↓ $2"; curl -sfL "$1" -o "$2"; }

# Corpus Open Quipu (Small, Medium, Large)
for ed in small medium; do
  for f in quipus.sqlite cords.csv quipus.csv; do
    fetch "${RAW}/${ed}/${f}" "data/${ed}/${f}"
  done
done
fetch "${RAW}/large/quipus.sqlite" "data/large/quipus.sqlite"
fetch "${RAW}/SHA256SUMS" "data/SHA256SUMS"

# Ficha de referencia de Huánuco (QU1001)
for f in quipus.sqlite cords.csv quipus.csv model_group_spacing.csv; do
  fetch "${SITE}/recursos/huanuco/${f}" "data/huanuco/${f}"
done

# Materiales oficiales
fetch "${SITE}/bases-y-reglas.md" "docs/fuentes/bases-y-reglas.md"
fetch "${SITE}/recursos/guia-reconstruir-un-quipu.pdf" "docs/fuentes/guia-reconstruir-un-quipu.pdf"
fetch "${SITE}/recursos/huanuco/presentation.pdf" "docs/fuentes/huanuco-presentacion-alejo-rojas.pdf"
fetch "${SITE}/recursos/huanuco/diagram-es.png" "docs/fuentes/huanuco-diagrama.png"
fetch "${RAW}/README.md" "docs/fuentes/open-quipu-README.md"

echo "Verificando SHA-256..."
(cd data && grep -E ' (small|medium|large)/(quipus\.sqlite|cords\.csv|quipus\.csv)$' SHA256SUMS | sha256sum -c -)
echo "Listo."
