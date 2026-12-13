-- 13.12.2026: имя, адрес и домен не зависят от языка — выравниваем 7 языков по EN
-- (в части строк остались FinChat/finchat.io, chat.openai.com, suno.ai, v0.dev).
-- У Seedance точный адрес модели был везде, кроме EN.
UPDATE tools SET url = 'https://seed.bytedance.com/en/seedance2_0' WHERE slug = 'seedance-2-0' AND lang = 'en';
UPDATE tools SET name = e.name, url = e.url, domain = e.domain
FROM (SELECT slug AS s, name, url, domain FROM tools WHERE lang = 'en') e
WHERE tools.slug = e.s AND tools.lang <> 'en'
  AND (tools.name, tools.url, tools.domain) IS DISTINCT FROM (e.name, e.url, e.domain);
