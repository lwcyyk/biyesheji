(set-logic QF_LIA)
; Symbolic necessary conditions for two batches and three stock limits.
; No strategy, countermodel, or assignment requested.
(declare-const q Int)
(declare-const a Int)
(declare-const b Int)
(declare-const d Int)
(declare-const e Int)
(declare-const f Int)
(declare-const g Int)
(define-fun c () Int (* 2 q))
(define-fun s () Int (* 3 q))
(define-fun w () Int (+ a b d))
(define-fun h () Int (+ e f g))
(assert (>= q 5))
(assert (and (>= a 0) (>= b 0) (>= d 0) (>= e 0) (>= f 0) (>= g 0)))
(assert (and (<= w c) (<= h c)))
(assert (and (<= (+ a e) 4) (<= (+ b f) (- s 3)) (<= (+ d g) (- s 3))))
; Necessary if all questions in two specified groups go unanswered, others negative.
(assert (and (> (+ a b c) s) (> (+ a d c) s) (> (+ b d c) s)))
; Necessary on the all-erased first-batch branch, valid since w <= 2q <= s.
(assert (and (> (+ w e f) s) (> (+ w e g) s) (> (+ w f g) s)))
(push 1)
(assert (= q 5))
; CHECK nonempty_limit sat
(check-sat)
(pop 1)
(push 1)
(assert (< (+ w h) (* 4 q)))
; CHECK below_total unsat
(check-sat)
(pop 1)
(push 1)
(assert (or (distinct a 2) (distinct b (- q 1)) (distinct d (- q 1))))
; CHECK different_first unsat
(check-sat)
(pop 1)
(push 1)
(assert (or (distinct e 2) (distinct f (- q 1)) (distinct g (- q 1))))
; CHECK different_followup_if_all_erased unsat
(check-sat)
(pop 1)
(push 1)
(assert (=> (< a 4) (and (<= b (+ a 1)) (<= d (+ a 1)))))
; CHECK balanced_first_relaxed unsat
(check-sat)
(pop 1)
(push 1)
(assert (and (= q 6) (= a 2) (= b 5) (= d 5)))
; CHECK nonempty_interior sat
(check-sat)
(pop 1)
