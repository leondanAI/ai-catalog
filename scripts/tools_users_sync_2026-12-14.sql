-- Число пользователей одинаковое во всех языках: берётся из EN (в EN неподтверждённые
-- цифры давно убраны, в других языках оставались старые)
UPDATE tools t SET users = e.users FROM tools e
 WHERE e.slug = t.slug AND e.lang = 'en' AND t.lang <> 'en' AND t.users IS DISTINCT FROM e.users;
