UPDATE news SET body = replace(body, 'Replit Pro', 'Replit Core') WHERE slug = 'replit-acquires-cline' AND body LIKE '%Replit Pro%';
