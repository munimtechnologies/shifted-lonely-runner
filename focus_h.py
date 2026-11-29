# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19h2 (PREREG_rules_ac.md): route 19h's long run, restricted to the three tiers where the
n = 79 rule's own copy shape is still undecided at gain 1.

Route 19j's copy menu j(D) at base N adds to route 19g's menu the m-copy of the pattern (m = N
with the factors 2 and 3 removed). At the 5-smooth first bases N = 60 and 90 the copy factor is
m = 5, exactly the factor of the n = 79 rule at N = 80, and every copy speed is already touchable
in route 19g's menu, so (checked in test_focus_h.py):

  * j(9) = g(45) and j(27) = g(135): INFEASIBLE (route 19g);
  * j(45) = h(225): INFEASIBLE (route 19h);
  * j(81) = h(405): UNKNOWN after two 900-s turns at both bases (route 19h).

At N = 75 (m = 25) the menus j(27) and j(81) lie inside h(2025), also UNKNOWN. These three tiers,
h60d405 (n = 59), h90d405 (n = 89) and h75d2025 (n = 74), get long turns here. Everything else is
top_h.py unchanged (same CEGAR loop, exact fixed-N test, four exact global checks of any FOUND
rule); only the list of tiers the long run visits is cut down. INFEASIBLE says only "no rule of
gain >= 1 in this finite menu at this base"; it is never a statement about the conjecture.

    python focus_h.py --out OUT [--r1 DIR] [--t1 DIR] [--g1 DIR] [--hours 44] [--cap 14400]
                      [--workers 4] [--max-rss-gb 3.5]

Copy route 19h's final state.json into OUT first, so the three tiers resume with their classes.
"""
import sys

import top_h

FOCUS = ("h60d405", "h90d405", "h75d2025")


def focus():
    """Cut top_h's tier list down to FOCUS (in top_h's own order) and return it. top_h.run_long and
    top_h.probe_h read the module-level ORDER when they are called."""
    top_h.ORDER = [t for t in top_h.ORDER if t in FOCUS]
    return top_h.ORDER


def main(argv=None):
    focus()
    return top_h.main(argv)


if __name__ == "__main__":
    sys.exit(main())
