-- Each row = one check. failures must be 0 for the pipeline to pass.
SELECT 'null_company'            AS check_name, COUNT(*) AS failures FROM layoffs_clean WHERE company IS NULL OR company = ''
UNION ALL SELECT 'null_date',            COUNT(*) FROM layoffs_clean WHERE date IS NULL
UNION ALL SELECT 'negative_laid_off',    COUNT(*) FROM layoffs_clean WHERE total_laid_off < 0
UNION ALL SELECT 'pct_out_of_range',     COUNT(*) FROM layoffs_clean WHERE percentage_laid_off < 0 OR percentage_laid_off > 1
UNION ALL SELECT 'duplicate_events',     COUNT(*) FROM (
        SELECT 1 FROM layoffs_clean
        GROUP BY company_key, location, date, total_laid_off, percentage_laid_off, industry, stage, funds_raised, country
        HAVING COUNT(*) > 1)
UNION ALL SELECT 'unparsed_year',        COUNT(*) FROM layoffs_clean WHERE year IS NULL OR year < 2019;
