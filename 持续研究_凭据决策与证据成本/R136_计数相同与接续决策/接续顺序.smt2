(set-logic QF_LRA)
; x,y are probabilities to check item 2 first in L,R.
; L: item 2 blocked, R: item 2 feasible
(declare-const x Real)
(declare-const y Real)
(declare-const d Real)
(declare-const cost Real)
(assert (and (<= 0 x) (<= x 1) (<= 0 y) (<= y 1) (<= 0 d) (<= d 1)))
(assert (and (<= (- x y) d) (<= (- y x) d)))
(assert (and (>= cost (- 1 x)) (>= cost y)))
(push 1)
(assert (< (* 2 cost) (- 1 d)))
; CHECK cost_lower unsat
(check-sat)
(pop 1)
(push 1)
(assert (= (* 2 x) (+ 1 d)))
(assert (= (* 2 y) (- 1 d)))
(assert (= (* 2 cost) (- 1 d)))
; CHECK equality sat
(check-sat)
(pop 1)
(push 1)
(assert (and (= cost 0) (< d 1)))
; CHECK deterministic_choice unsat
(check-sat)
(pop 1)
(push 1)
(assert (and (= d 0) (or (= x 0) (= x 1)) (< cost 1)))
; CHECK deterministic_no_advice unsat
(check-sat)
(pop 1)
(push 1)
(assert (and (= (* 2 x) (+ 1 d)) (= (* 2 y) (- 1 d))))
(assert (or (distinct (- 1 x) (/ (- 1 d) 2)) (distinct y (/ (- 1 d) 2))))
; CHECK all_d unsat
(check-sat)
(pop 1)
