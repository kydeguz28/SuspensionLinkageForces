# Mk12 minimum-weight tube candidates

Minimum tube OD: 0.375 in.

Objective: minimize tube weight at each fixed member length and common material density. Weight is proportional to A = pi/4 * (OD^2 - ID^2). Exact listed OD/ID pairs are used.

Target: MS >= +0.10 for every modeled tube, JMX proxy, bolt shear, rod-end shank, and plug check. Configured strengths and per-member tube safety factors retained. Both sides and all seven cases checked. Dimensions are inches.

Stock source: examples/sources/allowed_4130_tubes.json. Only listed tube OD/ID pairs are eligible.

| Axle | Member | Tube OD | Wall | ID | Tube FS yield / ultimate & buckling | Weight reduction vs 0.4375 OD / 0.3395 ID reference | Inboard / outboard rod end | Inboard bolt bore | Minimum MS | Governing mode |
|---|---|---:|---:|---:|---|---:|---|---|---:|---|
| front | steering_tie_rod | 0.3750 | 0.03250 | 0.3100 | 1.3 / 1.5 | 41.5% | JMX3 / JMX3 | AN3 | 9.174 | chassis JMX3 rod end tensile |
| front | lower_fore | 0.3750 | 0.03250 | 0.3100 | 1.3 / 1.5 | 41.5% | JMX4 / N/A | AN4 | 0.575 | chassis JMX4 rod end tensile |
| front | lower_aft | 0.5000 | 0.02800 | 0.4440 | 1.3 / 1.5 | 30.6% | JMX3 / N/A | AN3 | 0.236 | chassis JMX3 rod end tensile |
| front | upper_fore | 0.3750 | 0.03250 | 0.3100 | 1.3 / 1.5 | 41.5% | JMX3 / N/A | AN3 | 0.232 | tube Euler buckling |
| front | upper_aft | 0.3750 | 0.03250 | 0.3100 | 1.3 / 1.5 | 41.5% | JMX3 / N/A | AN3 | 1.647 | tube Euler buckling |
| front | pushrod | 0.5000 | 0.04900 | 0.4020 | 3 / 3 | -16.1% | JMX3 / JMX3 | AN3 | 0.270 | tube Euler buckling |
| rear | rear_tie_rod | 0.3750 | 0.03250 | 0.3100 | 1.3 / 1.5 | 41.5% | JMX3 / JMX3 | AN3 | 8.288 | chassis JMX3 rod end tensile |
| rear | lower_fore | 0.5000 | 0.02800 | 0.4440 | 1.3 / 1.5 | 30.6% | JMX4 / N/A | AN4 | 0.440 | tube Euler buckling |
| rear | lower_aft | 0.5000 | 0.02800 | 0.4440 | 1.3 / 1.5 | 30.6% | JMX4 / N/A | AN4 | 0.324 | chassis JMX4 rod end tensile |
| rear | upper_fore | 0.3750 | 0.03250 | 0.3100 | 1.3 / 1.5 | 41.5% | JMX3 / N/A | AN3 | 1.400 | chassis JMX3 rod end tensile |
| rear | upper_aft | 0.3750 | 0.03250 | 0.3100 | 1.3 / 1.5 | 41.5% | JMX4 / N/A | AN4 | 0.277 | chassis JMX4 rod end tensile |
| rear | pushrod | 0.5000 | 0.04900 | 0.4020 | 3 / 3 | -16.1% | JMX4 / JMX4 | AN4 | 0.210 | tube axial yield |

Damper ratings are not supplied. Shared upright joints, shock-eye fit, pivot moment/bending, tab and weld strength, and tube-insert fit are not verified by these member checks. Bolt lengths require measured grip stacks. Browser-saved tube/JMX overrides can supersede these defaults.
