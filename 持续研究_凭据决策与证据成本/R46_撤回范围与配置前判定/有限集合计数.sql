-- Exhaustive finite set counts only. W is a bit mask for a nonempty family of subsets.
-- The host supplies n, q and deterministic bit_count.
WITH RECURSIVE
 U(s) AS (SELECT 0 UNION ALL SELECT s+1 FROM U WHERE s+1 < (1 << :n)),
 Fam(w) AS (SELECT 1 UNION ALL SELECT w+1 FROM Fam WHERE w+1 < (1 << (1 << :n))),
 Disjoint(s,mask) AS (
   SELECT a.s, sum(1 << u.s) FROM U a CROSS JOIN U u
   WHERE (a.s & u.s)=0 GROUP BY a.s
 ),
 Bounds(w,g,p) AS (
   SELECT w,sum(CASE WHEN (w & mask)=0 THEN s ELSE 0 END),
            sum(CASE WHEN (w & ~mask)<>0 THEN s ELSE 0 END)
   FROM Fam CROSS JOIN Disjoint WHERE bit_count(s)=1 GROUP BY w
 ),
 Projections(w,g,none,miss) AS (
   SELECT w,g,sum(CASE WHEN (s & p)=0 THEN 1 << s ELSE 0 END),
              sum(CASE WHEN (mask & w)<>0 THEN 1 << s ELSE 0 END)
   FROM Bounds CROSS JOIN Disjoint
   WHERE bit_count(s)=:q AND bit_count(g)<=:n-:q GROUP BY w,g
 )
SELECT (SELECT count(*) FROM Fam),
       (SELECT count(*) FROM (SELECT DISTINCT g,none FROM Projections)),
       (SELECT count(*) FROM (SELECT DISTINCT g,none,miss FROM Projections)),
       (SELECT count(*) FROM U WHERE bit_count(s)=:n-:q+1);
