-- Fixed finite proof instance. A row encodes availability in three instants.
CREATE TABLE iv(x INTEGER PRIMARY KEY);
INSERT INTO iv VALUES (0),(1),(2),(3),(4),(6),(7);
CREATE TABLE queries(t INT,s INT);
INSERT INTO queries VALUES (1,3),(1,5),(1,6),(1,9),(1,10),(1,12),(2,15),
 (4,3),(4,5),(4,6),(4,9),(4,10),(4,12);
CREATE TABLE histories AS
SELECT a.x+8*b.x+64*c.x+512*d.x id,
 (a.x&1)+2*(b.x&1)+4*(c.x&1)+8*(d.x&1) l,
 ((a.x&2)+2*(b.x&2)+4*(c.x&2)+8*(d.x&2))/2 m,
 ((a.x&4)+2*(b.x&4)+4*(c.x&4)+8*(d.x&4))/4 r
FROM iv a,iv b,iv c,iv d;
CREATE TABLE answers AS
SELECT id,queries.rowid q, CASE t WHEN 1 THEN l&s WHEN 2 THEN m&s WHEN 4 THEN r&s END options
FROM histories,queries;
CREATE UNIQUE INDEX aq ON answers(id,q);
CREATE TABLE sig AS
SELECT id,sum((options<>0)*(1<<q)) pattern FROM answers GROUP BY id;
CREATE INDEX si ON sig(pattern);
-- Count strict subhistories preserving all yes/no answers.
CREATE TABLE minimal AS SELECT a.id,a.pattern FROM sig a
 WHERE NOT EXISTS (SELECT 1 FROM sig b WHERE a.pattern=b.pattern AND b.id<>a.id AND (a.id & b.id)=b.id);
CREATE INDEX mi ON minimal(pattern);
-- Distinct rows with same yes/no responses might require incompatible witnesses.
SELECT 'histories',count(*) FROM histories;
SELECT 'minimal',count(*) FROM minimal;
SELECT 'middle_over_one',count(*) FROM histories JOIN minimal USING(id) WHERE m&(m-1);
SELECT 'no_smaller_minimum',count(*) FROM sig a WHERE NOT EXISTS
 (SELECT 1 FROM minimal b WHERE a.pattern=b.pattern AND (a.id & b.id)=b.id);
SELECT 'compatible_minimum_pairs',count(*) FROM minimal a JOIN minimal b ON a.id<b.id AND a.pattern=b.pattern
 WHERE NOT EXISTS (SELECT 1 FROM answers p JOIN answers z ON p.q=z.q
 WHERE p.id=a.id AND z.id=b.id AND p.options<>0 AND (p.options & z.options)=0);
SELECT 'distinct_binary_responses',count(DISTINCT pattern) FROM sig;
SELECT 'direct_depth_cap',count(*) FROM histories WHERE l<>15 AND r<>15 AND (m&(m-1))=0;
