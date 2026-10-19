-- ==========================================
-- Recipe Service: SQL-запросы проекта
-- Значения, которые вводит пользователь, передаются через параметр ?
-- ==========================================

-- 1. Список рецептов с меткой скорости приготовления
--    (страница /recipes/)
SELECT
    id,
    title,
    category,
    cook_time_min,
    CASE
        WHEN cook_time_min <= 15 THEN 'быстрый'
        WHEN cook_time_min <= 40 THEN 'средний'
        ELSE 'долгий'
    END AS speed_label
FROM recipes
ORDER BY title;

-- 2. Список категорий рецептов без повторов
--    (выпадающий список на странице /recipes/search/)
SELECT DISTINCT category
FROM recipes
ORDER BY category;

-- 3. Поиск рецептов: не дольше заданного времени, при желании
--    только из выбранной категории (страница /recipes/search/)
--    Проверка в CLI: заменить ? на 30, '', ''
SELECT
    id,
    title,
    category,
    cook_time_min
FROM recipes
WHERE cook_time_min <= ?
  AND (? = '' OR category = ?)
ORDER BY cook_time_min, title;

-- 4. Рецепт по идентификатору (страница /recipes/<id>/)
--    Проверка в CLI: заменить ? на 1
SELECT
    id,
    title,
    category,
    servings,
    cook_time_min,
    calories_per_serving,
    CASE
        WHEN cook_time_min <= 15 THEN 'быстрый'
        WHEN cook_time_min <= 40 THEN 'средний'
        ELSE 'долгий'
    END AS speed_label
FROM recipes
WHERE id = ?;

-- 5. Ингредиенты рецепта (страница /recipes/<id>/)
SELECT
    name,
    amount,
    unit
FROM ingredients
WHERE recipe_id = ?
ORDER BY id;

-- 6. Средняя оценка рецепта по активным отзывам
--    (страница /recipes/<id>/)
SELECT ROUND(AVG(rating), 1) AS rating
FROM reviews
WHERE recipe_id = ?
  AND is_deleted = 0;

-- 7. Все отзывы с названием рецепта и именем пользователя
--    (страница /reviews/)
SELECT
    reviews.id,
    reviews.rating,
    reviews.is_deleted,
    recipes.title AS recipe_title,
    users.name AS user_name
FROM reviews
JOIN recipes ON reviews.recipe_id = recipes.id
JOIN users ON reviews.user_id = users.id
ORDER BY reviews.id;

-- 8. Отзыв по идентификатору со связанными данными
--    (страница /reviews/<id>/)
SELECT
    reviews.id,
    reviews.rating,
    reviews.comment,
    reviews.is_deleted,
    recipes.id AS recipe_id,
    recipes.title AS recipe_title,
    users.name AS user_name,
    users.email AS user_email
FROM reviews
JOIN recipes ON reviews.recipe_id = recipes.id
JOIN users ON reviews.user_id = users.id
WHERE reviews.id = ?;

-- 9. Общие показатели сервиса (страница /reviews/statistics/)
SELECT
    (SELECT COUNT(*) FROM recipes) AS recipes_count,
    (SELECT COUNT(*) FROM users) AS users_count,
    (SELECT COUNT(*) FROM reviews) AS reviews_count,
    (SELECT COUNT(*) FROM reviews WHERE is_deleted = 0)
        AS active_reviews_count;

-- 10. Количество активных отзывов и средняя оценка по каждому рецепту,
--     включая рецепты без отзывов (страница /reviews/statistics/)
SELECT
    recipes.id,
    recipes.title,
    COUNT(reviews.id) AS reviews_count,
    ROUND(AVG(reviews.rating), 1) AS avg_rating
FROM recipes
LEFT JOIN reviews
    ON reviews.recipe_id = recipes.id
    AND reviews.is_deleted = 0
GROUP BY recipes.id, recipes.title
ORDER BY reviews_count DESC, recipes.title;

-- 11. Количество рецептов и среднее время приготовления по категориям
--     (страница /reviews/statistics/)
SELECT
    category,
    COUNT(*) AS recipes_count,
    ROUND(AVG(cook_time_min)) AS avg_cook_time
FROM recipes
GROUP BY category
ORDER BY recipes_count DESC, category;

-- 12. Рецепты со средней оценкой не ниже заданной по активным отзывам
--     (страница /reviews/statistics/, порог 4)
--     Проверка в CLI: заменить ? на 4
SELECT
    recipes.id,
    recipes.title,
    ROUND(AVG(reviews.rating), 1) AS avg_rating
FROM recipes
JOIN reviews ON reviews.recipe_id = recipes.id
WHERE reviews.is_deleted = 0
GROUP BY recipes.id, recipes.title
HAVING AVG(reviews.rating) >= ?
ORDER BY avg_rating DESC;
