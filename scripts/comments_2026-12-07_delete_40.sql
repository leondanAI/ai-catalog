-- Leon 07.12.2026: отклонить отзыв 40 (meta-ai, вставленный ответ Meta AI о себе, не отзыв пользователя)
DELETE FROM comments WHERE id = 40 AND approved = false;
