-- Несуществующий continue-dev в «Смотрите также» → opencode.
UPDATE tools SET also_consider = array_replace(also_consider, 'continue-dev', 'opencode') WHERE slug IN ('cline','zed') AND NOT ('opencode' = ANY(also_consider));
UPDATE tools SET also_consider = array_remove(also_consider, 'continue-dev') WHERE slug IN ('cline','zed');
