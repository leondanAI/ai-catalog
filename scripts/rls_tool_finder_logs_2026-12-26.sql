-- Запросы людей в подборщик не должны читаться публичным ключом.
-- Подборщик (worker.js) только добавляет строки: политика "Public insert" остаётся.
-- Вернуть: CREATE POLICY "Public read" ON tool_finder_logs FOR SELECT USING (true);
DROP POLICY "Public read" ON tool_finder_logs;
