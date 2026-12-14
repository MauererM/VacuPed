#!/usr/bin/env bash
set -eu
mkdir -p build
cli=${KICAD_CLI:-kicad-cli}
"$cli" sch erc --exit-code-violations -o build/ERC.rpt hardware/controller/E1.kicad_sch
"$cli" pcb drc --all-track-errors --schematic-parity --exit-code-violations -o build/DRC.rpt hardware/controller/E1.kicad_pcb
