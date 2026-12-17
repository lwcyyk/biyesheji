(set-logic QF_LIA)
; Sizes of nested old intersections. d=1, n=4, k=1.
(declare-const x Int)
(declare-const y Int)
(declare-const z Int)
(declare-const a Int)
(assert (and (<= 0 x y z 4) (or (= a 1) (= a 2)) (<= (- y x) a) (<= (- z y) (- 2 a))))
; At first and third observations 0,1,2 represent low, exact singleton, high.
; At the middle observation there can be no exact singleton class.
(define-fun i () Int (ite (< x 2) x 2))
(define-fun j () Int (ite (= y 0) 0 2))
(define-fun l () Int (ite (< z 2) z 2))
(define-fun shape () Int (+ (* 100 i) (* 10 j) l))
(push 1)
(assert (not (or (= shape 0) (= shape 1) (= shape 21) (= shape 22) (= shape 121) (= shape 122) (= shape 222))))
; CHECK no_other_shape unsat
(check-sat)
(pop 1)
(push 1)
(assert (and (= a 1) (= shape 0)))
; CHECK split_0 sat
(check-sat)
(pop 1)
(push 1)
(assert (and (= a 1) (= shape 1)))
; CHECK split_1 sat
(check-sat)
(pop 1)
(push 1)
(assert (and (= a 1) (= shape 21)))
; CHECK split_21 sat
(check-sat)
(pop 1)
(push 1)
(assert (and (= a 1) (= shape 22)))
; CHECK split_22 sat
(check-sat)
(pop 1)
(push 1)
(assert (and (= a 1) (= shape 121)))
; CHECK split_121 sat
(check-sat)
(pop 1)
(push 1)
(assert (and (= a 1) (= shape 122)))
; CHECK split_122 sat
(check-sat)
(pop 1)
(push 1)
(assert (and (= a 1) (= shape 222)))
; CHECK split_222 sat
(check-sat)
(pop 1)
(push 1)
(assert (and (= a 2) (= shape 0)))
; CHECK together_0 sat
(check-sat)
(pop 1)
(push 1)
(assert (and (= a 2) (= shape 1)))
; CHECK together_1 unsat
(check-sat)
(pop 1)
(push 1)
(assert (and (= a 2) (= shape 21)))
; CHECK together_21 sat
(check-sat)
(pop 1)
(push 1)
(assert (and (= a 2) (= shape 22)))
; CHECK together_22 sat
(check-sat)
(pop 1)
(push 1)
(assert (and (= a 2) (= shape 121)))
; CHECK together_121 sat
(check-sat)
(pop 1)
(push 1)
(assert (and (= a 2) (= shape 122)))
; CHECK together_122 sat
(check-sat)
(pop 1)
(push 1)
(assert (and (= a 2) (= shape 222)))
; CHECK together_222 sat
(check-sat)
(pop 1)
