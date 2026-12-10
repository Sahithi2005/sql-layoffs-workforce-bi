-- Five reporting views (one per Power BI page). All carry `year` so a slicer can filter them.

DROP VIEW IF EXISTS v1_kpi_summary;
CREATE VIEW v1_kpi_summary AS
SELECT year,
       COUNT(*)                          AS layoff_events,
       COUNT(DISTINCT company_key)       AS companies,
       COALESCE(SUM(total_laid_off), 0)  AS reported_layoffs,
       SUM(missing_count_flag)           AS events_without_count,
       ROUND(AVG(total_laid_off), 1)     AS avg_layoffs_per_event
FROM layoffs_clean GROUP BY year;

DROP VIEW IF EXISTS v2_monthly_trend;
CREATE VIEW v2_monthly_trend AS
SELECT year, year_month,
       COUNT(*) AS layoff_events,
       COALESCE(SUM(total_laid_off), 0) AS reported_layoffs
FROM layoffs_clean GROUP BY year, year_month;

DROP VIEW IF EXISTS v3_top_companies;
CREATE VIEW v3_top_companies AS
SELECT year, MIN(company) AS company,
       COUNT(*) AS layoff_events,
       COALESCE(SUM(total_laid_off), 0) AS reported_layoffs,
       RANK() OVER (PARTITION BY year ORDER BY COALESCE(SUM(total_laid_off), 0) DESC) AS rank_in_year
FROM layoffs_clean GROUP BY year, company_key;

DROP VIEW IF EXISTS v4_industry_breakdown;
CREATE VIEW v4_industry_breakdown AS
SELECT year, industry,
       COUNT(*) AS layoff_events,
       COUNT(DISTINCT company_key) AS companies,
       COALESCE(SUM(total_laid_off), 0) AS reported_layoffs
FROM layoffs_clean GROUP BY year, industry;

DROP VIEW IF EXISTS v5_geography_breakdown;
CREATE VIEW v5_geography_breakdown AS
SELECT year, country,
       COUNT(*) AS layoff_events,
       COUNT(DISTINCT company_key) AS companies,
       COALESCE(SUM(total_laid_off), 0) AS reported_layoffs
FROM layoffs_clean GROUP BY year, country;
