-- Universe entered as individual sets, no recurrence or time-count coefficients.
CREATE TABLE domain(h INT,mask INT);
INSERT INTO domain VALUES (4,3),(4,5),(4,6),(4,9),(4,10),(4,12);
WITH RECURSIVE pos(v) AS (SELECT 1 UNION ALL SELECT 2*v FROM pos WHERE v<64)
INSERT INTO domain SELECT 7,a.v+b.v+c.v FROM pos a,pos b,pos c WHERE a.v<b.v AND b.v<c.v;
CREATE TABLE histories AS
 SELECT a.h h,a.mask a,b.mask b,c.mask c
 FROM domain a JOIN domain b ON a.h=b.h JOIN domain c ON a.h=c.h
 WHERE (a.mask & c.mask & ~b.mask)=0;
CREATE TABLE pairs AS SELECT DISTINCT h,b,c FROM histories;
-- A common suffix response across distinct suffixes would require a common
-- available index for every exclusion mask at both instants.
CREATE TABLE blocked(h INT,mask INT);
INSERT INTO blocked VALUES (4,1),(4,2),(4,4),(4,8);
WITH RECURSIVE pos(v) AS (SELECT 1 UNION ALL SELECT 2*v FROM pos WHERE v<64)
INSERT INTO blocked SELECT 7,a.v+b.v FROM pos a,pos b WHERE a.v<b.v;
CREATE TABLE hits AS
 SELECT a.h,a.mask x,b.mask y,count(*) separating
 FROM domain a JOIN domain b ON a.h=b.h JOIN blocked z ON a.h=z.h
 WHERE a.mask<>b.mask AND (a.mask & b.mask & ~z.mask)=0
 GROUP BY a.h,a.mask,b.mask;
SELECT 'unseparated',a.h,count(*) FROM domain a JOIN domain b ON a.h=b.h
 WHERE a.mask<>b.mask AND NOT EXISTS(SELECT 1 FROM hits WHERE h=a.h AND x=a.mask AND y=b.mask)
 GROUP BY a.h;
-- First instant: count feasible rows and whether bit 1 can be present.
CREATE TABLE options AS SELECT h,a,b,c,(a & ~1) good FROM histories;
CREATE TABLE groupset AS
 SELECT h,b,c,count(*) choices,min(a&1) mind,max(a&1) maxd
 FROM options GROUP BY h,b,c;
SELECT h,choices,mind,maxd,count(*) suffixes FROM groupset GROUP BY h,choices,mind,maxd ORDER BY h,choices;
SELECT h,count(*) histories FROM histories GROUP BY h;
