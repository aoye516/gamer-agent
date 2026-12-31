-- Descriptive audit only. Run on a read-only local copy of the source tables.
-- The private database is neither distributed nor required for replication of A/B.
-- Minimal columns:
-- turns(k, quality, accepted, refused)
-- decisions(k, woke, reconsider_json)
-- orders(k, accepted)
-- k is the chronological turn key. An accepted order has value 1, a refusal 0.
-- reconsider_json is an array of within-turn re-evaluations.

-- Require exactly one decision for each complete turn. Expected exceptions: 0.
SELECT COUNT(*) AS exceptions FROM (
  SELECT t.k FROM turns AS t LEFT JOIN decisions AS d ON t.k = d.k
  WHERE t.quality = 'full' GROUP BY t.k HAVING COUNT(d.k) <> 1
);

-- Validate both quantities per complete turn against the individual orders.
WITH by_turn AS (
  SELECT k, SUM(accepted) AS n_ok, SUM(1-accepted) AS n_no FROM orders GROUP BY k
)
SELECT COUNT(*) AS mismatches FROM turns AS t LEFT JOIN by_turn AS o USING (k)
WHERE quality = 'full' AND
  (COALESCE(o.n_ok,0) <> t.accepted OR COALESCE(o.n_no,0) <> t.refused);

SELECT d.woke, COUNT(*) AS n_turns,
       SUM(t.accepted) AS n_ok, SUM(t.refused) AS n_no,
       SUM(json_array_length(d.reconsider_json)>0) AS reopened_turns,
       SUM(json_array_length(d.reconsider_json)) AS reconsiderations
FROM turns AS t JOIN decisions AS d USING (k)
WHERE t.quality = 'full' GROUP BY d.woke ORDER BY d.woke;

SELECT quality, COUNT(*) AS n_turns, SUM(accepted) AS n_ok, SUM(refused) AS n_no
FROM turns WHERE quality <> 'full' GROUP BY quality ORDER BY quality;
