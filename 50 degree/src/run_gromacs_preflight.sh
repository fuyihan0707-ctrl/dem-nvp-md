#!/usr/bin/env bash
# Build one immutable 50 C configuration-check run after AM1-BCC/GAFF2 succeeds.
set -euo pipefail

case_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
build_dir="$case_dir/build/gaff2_am1bcc_seed13054"
run_id="${1:-20260928T323K_grompp_preflight}"
run_dir="$case_dir/runs/$run_id"
python_bin="/root/autodl-tmp/conda-envs/dem-nvp-prep/bin/python"
tleap_bin="/root/autodl-tmp/conda-envs/dem-nvp-prep/bin/tleap"

if [[ -e "$run_dir" ]]; then
  echo "Refusing to overwrite existing run directory: $run_dir" >&2
  exit 1
fi
mkdir -p "$run_dir"/{amber,packmol,gromacs,checks,frozen_inputs}

while [[ ! -f "$build_dir/postprocess.status" ]]; do
  sleep 60
done
if ! grep -q '^parmchk2 completed' "$build_dir/postprocess.status"; then
  cp "$build_dir/postprocess.status" "$run_dir/checks/postprocess.status"
  echo "Parameterization did not produce a successful parmchk2 status." >&2
  exit 1
fi

cp "$case_dir/config/pilot_323K.json" "$run_dir/frozen_inputs/"
cp "$case_dir/mdp/em.mdp" "$run_dir/frozen_inputs/"
cp "$case_dir/src/validate_gaff2_mol2.py" "$case_dir/src/check_parmchk_log.py" \
   "$case_dir/src/write_tip3p_water_pdb.py" "$case_dir/src/assemble_gromacs_system.py" \
   "$case_dir/src/run_gromacs_preflight.sh" "$run_dir/frozen_inputs/"
cp "$build_dir/dem_nvp_alt10_gaff2.mol2" "$build_dir/dem_nvp_alt10_gaff2.frcmod" "$run_dir/amber/"

"$python_bin" "$case_dir/src/validate_gaff2_mol2.py" \
  --input "$run_dir/amber/dem_nvp_alt10_gaff2.mol2" --expected-charge 0 \
  --write "$run_dir/checks/charge_validation.json"
"$python_bin" "$case_dir/src/check_parmchk_log.py" \
  --log "$build_dir/parmchk2.log" --frcmod "$run_dir/amber/dem_nvp_alt10_gaff2.frcmod" \
  --write "$run_dir/checks/parmchk_validation.json"

cat > "$run_dir/amber/leap_polymer.in" <<'EOF'
source leaprc.gaff2
polymer = loadMol2 dem_nvp_alt10_gaff2.mol2
loadAmberParams dem_nvp_alt10_gaff2.frcmod
check polymer
saveAmberParm polymer dem_nvp_alt10.prmtop dem_nvp_alt10.inpcrd
savePdb polymer dem_nvp_alt10.pdb
quit
EOF
( cd "$run_dir/amber" && "$tleap_bin" -f leap_polymer.in > leap_polymer.log 2>&1 )

"$python_bin" "$case_dir/src/write_tip3p_water_pdb.py" --output "$run_dir/amber/tip3p_water.pdb"
cat > "$run_dir/amber/leap_water.in" <<'EOF'
source leaprc.water.tip3p
water = loadPdb tip3p_water.pdb
check water
saveAmberParm water tip3p_water.prmtop tip3p_water.inpcrd
quit
EOF
( cd "$run_dir/amber" && "$tleap_bin" -f leap_water.in > leap_water.log 2>&1 )

"$python_bin" "$case_dir/src/build_packmol_input.py" \
  --polymer-pdb "$run_dir/amber/dem_nvp_alt10.pdb" --water-pdb "$run_dir/amber/tip3p_water.pdb" \
  --write "$run_dir/packmol/packmol.inp"
( cd "$run_dir/packmol" && packmol < packmol.inp > packmol.log 2>&1 )

"$python_bin" "$case_dir/src/assemble_gromacs_system.py" \
  --polymer-prmtop "$run_dir/amber/dem_nvp_alt10.prmtop" --polymer-inpcrd "$run_dir/amber/dem_nvp_alt10.inpcrd" \
  --water-prmtop "$run_dir/amber/tip3p_water.prmtop" --water-inpcrd "$run_dir/amber/tip3p_water.inpcrd" \
  --packed-pdb "$run_dir/packmol/packed_system.pdb" --polymer-count 4 --water-count 420 --box-nm 3.2 \
  --top-out "$run_dir/gromacs/system.top" --gro-out "$run_dir/gromacs/system.gro" \
  --report-out "$run_dir/checks/assembly.json"

gmx --version > "$run_dir/gromacs/gmx_version.txt"
gmx grompp -f "$case_dir/mdp/em.mdp" -c "$run_dir/gromacs/system.gro" -p "$run_dir/gromacs/system.top" \
  -o "$run_dir/gromacs/em.tpr" -po "$run_dir/gromacs/em_processed.mdp" -maxwarn 0 \
  > "$run_dir/gromacs/grompp.log" 2>&1
printf '%s\n' 'grompp preflight passed; no MD run was started.' > "$run_dir/status.txt"
echo "Preflight passed: $run_dir"
