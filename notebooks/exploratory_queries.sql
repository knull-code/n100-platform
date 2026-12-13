-- Q1 Total companies
SELECT COUNT(*) AS companies FROM companies;

-- Q2 Top 10 companies by sales in 2024
SELECT c.company_name, p.sales FROM profitandloss p
JOIN companies c ON c.id = p.company_id
WHERE p.year = 2024 ORDER BY p.sales DESC LIMIT 10;

-- Q3 Top 10 by net profit in 2024
SELECT c.company_name, p.net_profit FROM profitandloss p
JOIN companies c ON c.id = p.company_id
WHERE p.year = 2024 ORDER BY p.net_profit DESC LIMIT 10;

-- Q4 Average OPM by year
SELECT year, ROUND(AVG(opm_percentage), 1) AS avg_opm FROM profitandloss
WHERE year IS NOT NULL GROUP BY year ORDER BY year;

-- Q5 Companies per broad sector
SELECT broad_sector, COUNT(*) AS n FROM sectors
GROUP BY broad_sector ORDER BY n DESC;

-- Q6 Top 10 by ROE
SELECT company_name, roe_percentage FROM companies
ORDER BY roe_percentage DESC LIMIT 10;

-- Q7 Top 10 by borrowings in 2024
SELECT c.company_name, b.borrowings FROM balancesheet b
JOIN companies c ON c.id = b.company_id
WHERE b.year = 2024 ORDER BY b.borrowings DESC LIMIT 10;

-- Q8 Companies with the fewest years of P&L data
SELECT company_id, COUNT(DISTINCT year) AS years FROM profitandloss
GROUP BY company_id ORDER BY years ASC LIMIT 10;

-- Q9 Loss-making companies in 2024
SELECT c.company_name, p.net_profit FROM profitandloss p
JOIN companies c ON c.id = p.company_id
WHERE p.year = 2024 AND p.net_profit < 0 ORDER BY p.net_profit;

-- Q10 Latest closing prices
SELECT company_id, date, close_price FROM stock_prices
WHERE date = (SELECT MAX(date) FROM stock_prices)
ORDER BY close_price DESC LIMIT 10;