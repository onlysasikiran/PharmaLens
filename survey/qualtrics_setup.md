# Qualtrics

1. Create a blank survey named **PharmaLens | Synthetic demo**. Remove the default question.
2. In **Survey → Tools → Import/Export → Import survey**, upload `questionnaire.txt`. Check for five blocks and 15 questions. Match export tags to `codebook.csv`.
3. Add this survey introduction. “Portfolio demonstration. Use fictional answers only. Do not enter personal or company information.”
4. Add numeric validation for Q02 (positive whole number) and Q04, Q07, Q13 and Q14 (0 to 100). Allow skipped questions. Check that Q06 and Q08–Q10 recode 1 to 5.
5. Preview on desktop and mobile. Submit one complete and one partial fictional response. Check the 0 and 100 boundaries and that missing values export blank.
6. Publish for test fielding and use the anonymous link. Check **Data & Analysis → Export Data** for CSV permission. Map Q01 to the size labels in `codebook.csv`.

The Python simulator supplies the 30 study records. The import file is ready for an authenticated Qualtrics account.

[Qualtrics import instructions](https://www.qualtrics.com/support/survey-platform/survey-module/survey-tools/import-and-export-surveys/)
