# Qualtrics

[Open the published demo](https://qualtricsxmrr542b6dc.qualtrics.com/jfe/form/SV_7aCywkBxfihxqGq)

- The live survey has 15 questions and a display-only intro. Response anonymization is enabled.
- Desktop and mobile previews loaded. The survey rejected a fractional team size and 101% adoption, and accepted 0% training and 100% automation.
- CSV export returned both preview responses. Skipped answers stayed blank and maturity scores exported as numbers. The benchmark uses the 30 records from the Python simulator.

## Recreate the survey

1. Create a blank survey. Convert its default question to **Text / Graphic** and add the fictional-data notice.
2. Use **Survey → Tools → Import/Export → Import survey** to upload `questionnaire.txt`. Check that Q01–Q15 match `codebook.csv`.
3. Add number validation for Q02 (minimum 1, zero decimals) and Q04, Q07, Q13 and Q14 (0 to 100). Leave responses optional. Verify Q06 and Q08–Q10 recode 1 to 5.
4. Enable **Anonymize responses** under **Survey options → Security**. Preview a full and partial response, then publish using the anonymous link.
5. Use **Data & Analysis → Export & Import → Export Data → CSV → Export values** to check the numeric recodes.

[Qualtrics import instructions](https://www.qualtrics.com/support/survey-platform/survey-module/survey-tools/import-and-export-surveys/)
