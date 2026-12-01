# Tiny Checkers Engine

Fresh 4 KB Python checkers engine (main.py): negamax alpha-beta to depth 8
(iterative 6/7/8) with capture quiescence, transposition table, material +
piece-square evaluation, fixed 60k node budget per move (no clock, deterministic).

Local smoke: beats a 1-ply greedy player as both Black (53 plies) and White
(42 plies); opening move chosen in ~0.8 s. Rules per kit env: men capture
forward only, compulsory captures, multi-jumps continue, crowning ends move,
40 quiet plies draw.
