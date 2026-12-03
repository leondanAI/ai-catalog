-- 2026-12-03: remove.bg закрыт 01.12.2026 (www.remove.bg → 301 на Canva Background Remover) — снять с каталога, страница станет страницей альтернатив.
UPDATE tools SET published = false WHERE slug = 'remove-bg';
-- Сверены с сайтами вендоров 2026-12-03, без изменений.
UPDATE tools SET last_updated = '2026-12-03' WHERE slug IN ('slidesgo','youlearn','frase','seedance-2-0','adobe-firefly','bubble','elicit','github-copilot','google-veo-3','julius-ai','kiro','looka','make','murf-ai','nano-banana','otter-ai','pika','power-bi','quillbot','relume','scite','synthesis','uxpilot','v0-by-vercel','zed');
