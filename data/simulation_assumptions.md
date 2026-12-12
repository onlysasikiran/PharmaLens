# Synthetic dataset

- Seed 42 produces 30 fictional companies, with 10 in each size cohort. Company X is mid-sized. The peer counts are 10 small, 9 mid-sized and 10 large.
- The simulator raises the expected training and governance values by size. Training enters the adoption equation, and adoption enters the reporting automation equation. Noise keeps the values from moving in lockstep.
- Company X has 65% adoption, 25% training, governance at stage 2 and 45% reporting automation. These inputs describe the chosen scenario.
- Two duplicate rows, two missing answers, two invalid numbers and three format inconsistencies are inserted. The first response per company is retained. Missing and invalid answers remain blank.
- Percent input is on the 0–100 scale. Maturity is a whole number from 1 to 5. The CSV files contain masked fictional IDs and no identifying information.
