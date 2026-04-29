SELECT name FROM sqlite_master WHERE type='table';

-- ============================================
-- OpenClaw Messaging Analysis
-- ============================================

-- NOTE:
-- Before running queries, sync latest data:
-- rsync -av --delete openclaw@192.168.254.161:/Users/openclaw/openclaw-data/ ~/local-openclaw/

-- ============================================
-- 1. Basic sanity checks
-- ============================================

SELECT COUNT(*) AS total_messages FROM messages;

SELECT COUNT(*) AS total_training_rows FROM training_data;

-- ============================================
-- 2. Most active senders
-- ============================================

SELECT sender, COUNT(*) AS message_count
FROM messages
GROUP BY sender
ORDER BY message_count DESC
LIMIT 20;

-- ============================================
-- 3. Recent messages
-- ============================================

SELECT *
FROM messages
ORDER BY created_at DESC
LIMIT 20;

-- ============================================
-- 4. Training data preview
-- ============================================

SELECT *
FROM training_data
ORDER BY created_at DESC
LIMIT 20;

-- ============================================
-- 5. AI usage stats
-- ============================================

SELECT label, COUNT(*) AS count
FROM training_data
GROUP BY label
ORDER BY count DESC;

-- ============================================
-- 6. What YOU actually send most
-- ============================================

SELECT response, COUNT(*) AS usage_count
FROM training_data
GROUP BY response
ORDER BY usage_count DESC
LIMIT 20;

-- ============================================
-- 7. Incoming → your reply pairs (gold data)
-- ============================================

SELECT incoming, response
FROM training_data
WHERE label IN ('SELECTED', 'CUSTOM_REPLY')
LIMIT 50;

-- ============================================
-- 8. Bad suggestions tracking
-- ============================================

SELECT incoming, COUNT(*) AS bad_count
FROM training_data
WHERE label = 'BAD'
GROUP BY incoming
ORDER BY bad_count DESC
LIMIT 20;

-- ============================================
-- 9. Messages with no response yet
-- ============================================

SELECT m.*
FROM messages m
LEFT JOIN training_data t
  ON m.text = t.incoming
WHERE t.incoming IS NULL
ORDER BY m.created_at DESC
LIMIT 20;