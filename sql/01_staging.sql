-- Staging: untouched copy of the raw table, plus a stable row id.
-- (layoffs_raw is loaded by src/run_pipeline.py with dates already converted to ISO yyyy-mm-dd.)
DROP TABLE IF EXISTS layoffs_staging;
CREATE TABLE layoffs_staging AS
SELECT ROW_NUMBER() OVER () AS row_id, * FROM layoffs_raw;
