# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""cnf_v.py: a second solver for the decided negatives of routes 29 and 31 (PREREG_rules_bm.md).

cnf_check.py (committed in 5a80dfa, unchanged) writes lrule.encode's model as plain CNF and gives
it to Glucose 4.1 through PySAT with a conflict budget; covering-length cuts are implied and left
out. This file only replaces its list of checks:

  C2_L24, C2_L32, C2_L40   base 2, every speed, W = 24 / 32 / 40 (route 29: CP-SAT INFEASIBLE)
  T4w324_t256 / t216 / t288 / t324
                           base 4, 3-smooth, W = 324, split by the largest touched speed
                           (route 31: CP-SAT INFEASIBLE). The four W = 324 pieces imply the
                           W = 288 ones (a rule on a shorter base is a rule on a longer one).

Expected answer UNSAT for all. A SAT answer is decoded and re-checked by lrule.local_check; a valid
rule would mean CP-SAT was wrong. Results go to /out/cnf_check.json as each check finishes.
"""
import cnf_check

CHECKS_V = (
    # tag, Lmax, base, smooth, conflict budget, expect
    ("C2_L24", 24, 2, None, 5000000, "UNSAT"),
    ("C2_L32", 32, 2, None, 10000000, "UNSAT"),
    ("C2_L40", 40, 2, None, 30000000, "UNSAT"),
    ("T4w324_t256", 324, 4, [3, 256, 4, True], 30000000, "UNSAT"),
    ("T4w324_t216", 324, 4, [3, 216, 4, False], 30000000, "UNSAT"),
    ("T4w324_t288", 324, 4, [3, 288, 4, True], 30000000, "UNSAT"),
    ("T4w324_t324", 324, 4, [3, 324, 4, True], 30000000, "UNSAT"),
)


def main(argv=None):
    cnf_check.CHECKS = CHECKS_V
    cnf_check.main(argv)


if __name__ == "__main__":
    main()
