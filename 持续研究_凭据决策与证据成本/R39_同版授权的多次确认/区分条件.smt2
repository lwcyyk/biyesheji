(set-logic QF_LIA)
; n positions, t required per file, h future files.
; z is the already aggregated number of possible exclusions, capped by n.
(declare-const n Int)
(declare-const k Int)
(declare-const z Int)
(declare-const x Int)
(declare-const y Int)
(declare-const c Int)
(assert (and (>= n 2) (<= 1 k n) (<= 1 z n)
             (<= k x n) (<= k y n) (<= 0 c x) (<= c y)
             (<= (- (+ x y) c) n)))
; x,y are sizes of two old intersections, c is their overlap.
(push 1)
(assert (and (> x c) (< y (+ z k))))
; erase y-k+1 entries of Y, taking Y outside X first.
(define-fun e () Int (+ (- y k) 1))
(define-fun loss () Int (ite (> e (- y c)) (- e (- y c)) 0))
(push 1)
(assert (and (= n 5) (= z 2) (= k 3) (= x 4) (= y 4) (= c 3)))
; CHECK feasible_pair sat
(check-sat)
(pop 1)
(assert (or (> e z) (< (- x loss) k) (>= (- y e) k)))
; CHECK separated unsat
(check-sat)
(pop 1)
(push 1)
(assert (and (>= x (+ z k)) (< (- x z) k)))
; CHECK saturation unsat
(check-sat)
(pop 1)
(push 1)
; Actual production 11,12,13. Middle set has all five positions.
(assert (and (= n 5) (= x 4) (= y 4) (= k 4) (= c 3)))
; CHECK adjacent_pass_global_fail sat
(check-sat)
(pop 1)
