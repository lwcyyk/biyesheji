(set-logic QF_LIA)
; Residual cardinalities on 3 x 4 x 5. Positive coordinates only.
(declare-const u Int)
(declare-const v Int)
(declare-const w Int)
(assert (and (<= 1 u 3) (<= 1 v 4) (<= 1 w 5)))
(define-fun q () Int (- 12 (+ u v w)))
(define-fun vw () Int (ite (= v 1) w (ite (= v 2) (* 2 w) (ite (= v 3) (* 3 w) (* 4 w)))))
(define-fun p () Int (ite (= u 1) vw (ite (= u 2) (* 2 vw) (* 3 vw))))
(push 1)
(assert (and (<= p 4) (<= q 5)))
; CHECK residual_4_cost_5 unsat
(check-sat)
(pop 1)
(push 1)
(assert (and (<= p 9) (<= q 4)))
; CHECK residual_9_cost_4 unsat
(check-sat)
(pop 1)
(push 1)
(assert (and (<= p 9) (<= q 5)))
; CHECK residual_9_cost_5 sat
(check-sat)
(pop 1)
(push 1)
(assert (and (<= p 19) (<= q 2)))
; CHECK residual_19_cost_2 unsat
(check-sat)
(pop 1)
(push 1)
(assert (and (<= p 19) (<= q 3)))
; CHECK residual_19_cost_3 sat
(check-sat)
(pop 1)
(push 1)
(assert (and (<= p 20) (<= q 1)))
; CHECK residual_20_cost_1 unsat
(check-sat)
(pop 1)
(push 1)
(assert (and (<= p 20) (<= q 2)))
; CHECK residual_20_cost_2 sat
(check-sat)
(pop 1)
