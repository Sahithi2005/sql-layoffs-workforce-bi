-- Cleaning: standardise text, remove duplicates, handle nulls, keep an audit trail.

-- 1) Standardise text fields
DROP TABLE IF EXISTS layoffs_std;
CREATE TABLE layoffs_std AS
SELECT
    row_id,
    TRIM(company)                                   AS company,
    LOWER(TRIM(company))                            AS company_key,   -- used to count distinct companies
    NULLIF(TRIM(location), '')                      AS location,
    total_laid_off,
    percentage_laid_off,
    COALESCE(NULLIF(TRIM(industry), ''), 'Unknown') AS industry,
    COALESCE(NULLIF(TRIM(stage), ''), 'Unknown')    AS stage,
    funds_raised,
    CASE
        WHEN TRIM(country) IN ('UAE')               THEN 'United Arab Emirates'
        WHEN TRIM(country) IN ('USA', 'US')         THEN 'United States'
        WHEN TRIM(country) IN ('UK')                THEN 'United Kingdom'
        WHEN TRIM(country) LIKE '%.'                THEN RTRIM(TRIM(country), '.')
        WHEN country IS NULL OR TRIM(country) = ''  THEN 'Unknown'
        ELSE TRIM(country)
    END                                             AS country,
    date,
    date_added
FROM layoffs_staging;

-- 2) De-duplicate: same company / place / date / counts / profile = same event.
--    Keep the earliest-added copy.
DROP TABLE IF EXISTS layoffs_ranked;
CREATE TABLE layoffs_ranked AS
SELECT *,
       ROW_NUMBER() OVER (
           PARTITION BY company_key, location, date, total_laid_off, percentage_laid_off,
                        industry, stage, funds_raised, country
           ORDER BY date_added, row_id
       ) AS rn
FROM layoffs_std;

-- 3) Final clean table. Missing layoff counts are NOT imputed: they stay NULL and are flagged,
--    so sums never include invented numbers.
DROP TABLE IF EXISTS layoffs_clean;
CREATE TABLE layoffs_clean AS
SELECT
    row_id, company, company_key, location, total_laid_off, percentage_laid_off,
    industry, stage, funds_raised, country, date,
    CAST(SUBSTR(date, 1, 4) AS INTEGER)  AS year,
    SUBSTR(date, 1, 7)                   AS year_month,
    CASE WHEN total_laid_off IS NULL THEN 1 ELSE 0 END        AS missing_count_flag,
    CASE WHEN percentage_laid_off IS NULL THEN 1 ELSE 0 END   AS missing_pct_flag
FROM layoffs_ranked
WHERE rn = 1;
