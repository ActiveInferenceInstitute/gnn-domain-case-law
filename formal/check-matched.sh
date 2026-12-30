#!/bin/sh
set -eu
here=$(cd "$(dirname "$0")" && pwd)
packet=$(cd "$1/formal/decision-check" && pwd)
cmp "$here/Integrated.lean" "$packet/domains/gnn-domain-case-law/Integrated.lean"
cd "$packet/upstream/lean"
lean --version | grep 'version 4.37.0,'
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
mkdir "$out/FepSketches"
export LEAN_PATH="$out:$(lake env printenv LEAN_PATH)"
compile() {
  lean -DwarningAsError=true -R "$1" -o "$out/$2.olean" "$1/$2.lean"
}
for file in finite_probability finite_information markov_blanket native_blanket decision_risk; do
  compile "$PWD" "FepSketches/$file"
done
for file in BinaryObservation BinaryObservationChecks JointRiskMargins JointRiskMarginsChecks; do
  compile "$packet/upstream/specs/mathematical-foundations" "$file"
done
compile "$packet" DecisionBridge
for file in Integrated MatchedNotice MatchedBridge; do
  compile "$here" "$file"
done
