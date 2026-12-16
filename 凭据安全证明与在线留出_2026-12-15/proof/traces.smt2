; Verification conditions, no implementation. A single authorization epoch
; and one immutable session ID. Every event is a linearized ledger action.
(set-logic QF_BV)
(define-sort Word () (_ BitVec 8))
; 0 idle 1 reserved 2 may-send 3 E signed 4 MPC success 5 matched
; 6 release charged 7 delivered 8 evidence. Halt seals a trace at its phase.
(define-fun has ((i Word) (level Word)) Bool (bvuge i level))
(define-fun inv ((phase Word) (bound Bool) (inputExact Bool) (two Bool)
                 (paid Word) (delivered Bool) (accepted Bool) (obligation Bool)
                 (settled Bool) (oldRelease Bool) (oldAcceptance Bool)) Bool
 (and (bvule phase #x08)
      (= bound (has phase #x03))
      (= inputExact (has phase #x04))
      (= two (has phase #x05))
      (= paid (ite (has phase #x06) #x01 #x00))
      (= delivered (has phase #x07))
      (= accepted (has phase #x08))
      (= obligation (and (has phase #x02) (not settled)))
      (=> settled (has phase #x02))
      (not oldRelease) (not oldAcceptance)))
(declare-const header (_ BitVec 128))
(declare-const output Word)
(declare-const pad Word)
(declare-const maliciousA Bool)
(declare-const skipOrigin Bool)
(declare-const skipHead Bool)
(declare-const skipOpen Bool)
(declare-const skipSecond Bool)
(declare-const skipEqual Bool)
(declare-const skipTag Bool)
(declare-const skipFreshRelease Bool)
(declare-const skipFreshAdmission Bool)
(declare-const discardPending Bool)
(declare-const earlyPad Bool)
(declare-const repeatRelease Bool)
(declare-const rollback Bool)
(declare-const p_0 Word)
(declare-const cancelled_0 Bool)
(declare-const stale_0 Bool)
(declare-const src_0 Bool)
(declare-const exact_0 Bool)
(declare-const matched_0 Bool)
(declare-const fee_0 Word)
(declare-const got_0 Bool)
(declare-const used_0 Bool)
(declare-const pending_0 Bool)
(declare-const accounted_0 Bool)
(declare-const badRelease_0 Bool)
(declare-const badAdmission_0 Bool)
; 01..08 phase changes, 09 cancellation/timeout, 0a revoke/expire,
; 0b verified settlement, 0c crash-restart, everything else stutters.
(declare-const e_0 Word)
(declare-const tls_0 Bool)
(declare-const requestOK_0 Bool)
(declare-const endpoint_0 Bool)
(declare-const replyOK_0 Bool)
(declare-const missing_0 Bool)
(declare-const challengeOK_0 Bool)
(declare-const anchored_0 Bool)
; An immutable certified session tuple is represented by its canonical name.

(declare-const presented_0 (_ BitVec 128))
(declare-const logged_0 (_ BitVec 128))
(declare-const authenticatedAttempt_0 Bool)
(define-fun sameHead_0 () Bool (= presented_0 header))
(declare-const validSignature_0 Bool)
(declare-const openA_0 Bool)
(declare-const openB_0 Bool)
(declare-const sameA_0 Bool)
(declare-const sameB_0 Bool)
(declare-const senderA_0 Bool)
(declare-const senderB_0 Bool)
(declare-const attestedA_0 Bool)
(declare-const attestedB_0 Bool)
(declare-const correctTagA_0 Bool)
(declare-const correctTagB_0 Bool)
(declare-const valueA_0 Word)
(declare-const valueB_0 Word)



(declare-const consumeReceipt_0 Bool)
(declare-const releaseTicket_0 Bool)
(declare-const validSettlement_0 Bool)
(declare-const trulySettled_0 Bool)
; Boolean constants below enable omission tests only in the proof harness.












(define-fun normal_0 () Bool (not (or skipOrigin skipHead skipOpen skipSecond skipEqual skipTag skipFreshRelease skipFreshAdmission discardPending earlyPad repeatRelease rollback)))
; Bad-event complements, not claims that a deployed backend satisfies them.
; A verified signature authenticates some issued header, not its relevance to this session.
(declare-const signedSomewhere_0 Bool)
(define-fun assumptions_0 () Bool
  (and (=> validSignature_0 signedSomewhere_0)
       (=> (and sameHead_0 openA_0) sameA_0) (=> (and sameHead_0 openB_0) sameB_0)
       (=> validSettlement_0 trulySettled_0)
       (=> (and (not maliciousA) senderA_0) (and attestedA_0 correctTagA_0 (= valueA_0 (bvxor output pad))))
       (=> (and maliciousA senderB_0) (and attestedB_0 correctTagB_0 (= valueB_0 (bvxor output pad))))))
(define-fun current_0 () Bool (inv p_0 src_0 exact_0 matched_0 fee_0 got_0 used_0 pending_0 accounted_0 badRelease_0 badAdmission_0))
(define-fun move_0 ((stage Word)) Bool (and (not cancelled_0) (= e_0 stage) (= stage (bvadd p_0 #x01))))
(define-fun origin_0 () Bool (and endpoint_0 requestOK_0 challengeOK_0 (= logged_0 header)
  (or (and missing_0 authenticatedAttempt_0 (not replyOK_0))
      (and (not missing_0) tls_0 replyOK_0))))
(define-fun issue_0 () Bool (and (move_0 #x01) (not stale_0)))
(define-fun sent_0 () Bool (and (move_0 #x02) (not stale_0)))
(define-fun signer_0 () Bool (and (move_0 #x03) (or origin_0 skipOrigin)))
(define-fun compute_0 () Bool (and (move_0 #x04) validSignature_0 anchored_0 (or sameHead_0 skipHead) (or (and openA_0 openB_0) skipOpen)))
(define-fun pair_0 () Bool (and (move_0 #x05) senderA_0 attestedA_0 (or (and senderB_0 attestedB_0) skipSecond)
         (or (= valueA_0 valueB_0) skipEqual) (or (and correctTagA_0 correctTagB_0) skipTag)))
(define-fun release_0 () Bool (and (or (move_0 #x06) (and repeatRelease (= p_0 #x06) (= e_0 #x06))) (or (not stale_0) skipFreshRelease)))
(define-fun delivery_0 () Bool (or (and (move_0 #x07) releaseTicket_0) (and earlyPad (= p_0 #x04) (= e_0 #x07))))
(define-fun admit_0 () Bool (and (move_0 #x08) (or (not stale_0) skipFreshAdmission) consumeReceipt_0))
(define-fun settle_0 () Bool (and (= e_0 #x0b) (has p_0 #x02) validSettlement_0))
(define-fun advance_0 () Bool (or issue_0 sent_0 signer_0 compute_0 pair_0 release_0 delivery_0 admit_0))
(define-fun stale2_0 () Bool (or stale_0 (= e_0 #x0a)))
(define-fun cancelled2_0 () Bool (or cancelled_0 (and (= e_0 #x09) (not (has p_0 #x06)))))
; Post-release_0 timeout cannot undo a release_0 or its charge. A transfer can remain late.
(define-fun after_0 () Word (ite (and rollback (= e_0 #x0c)) #x00 (ite advance_0 e_0 p_0)))
(define-fun newSource_0 () Bool (or src_0 (and signer_0 origin_0)))
(define-fun newInput_0 () Bool (or exact_0 (and compute_0 src_0 sameHead_0 signedSomewhere_0 sameA_0 sameB_0)))
(define-fun newPair_0 () Bool (or matched_0 (and pair_0 exact_0 senderA_0 senderB_0 attestedA_0 attestedB_0 correctTagA_0 correctTagB_0
              (= (bvxor valueA_0 pad) output) (= (bvxor valueB_0 pad) output))))
(define-fun fee2_0 () Word (ite release_0 (bvadd fee_0 #x01) fee_0))
(define-fun pending2_0 () Bool (and (or pending_0 sent_0) (not settle_0) (not (and discardPending (= e_0 #x09)))))
(define-fun closed2_0 () Bool (or accounted_0 (and settle_0 trulySettled_0)))
(define-fun next_0 () Bool (inv after_0 newSource_0 newInput_0 newPair_0 fee2_0 (or got_0 delivery_0)
           (or used_0 admit_0) pending2_0 closed2_0 (or badRelease_0 (and release_0 stale_0)) (or badAdmission_0 (and admit_0 stale_0))))
(define-fun pre_0 () Bool (and assumptions_0 current_0))
(assert assumptions_0)
(assert (= p_0 #x00))
(assert (= stale_0 false))
(assert (= cancelled_0 false))
(assert (= src_0 false))
(assert (= exact_0 false))
(assert (= matched_0 false))
(assert (= fee_0 #x00))
(assert (= got_0 false))
(assert (= used_0 false))
(assert (= pending_0 false))
(assert (= accounted_0 false))
(assert (= badRelease_0 false))
(assert (= badAdmission_0 false))
(declare-const p_1 Word)
(declare-const cancelled_1 Bool)
(declare-const stale_1 Bool)
(declare-const src_1 Bool)
(declare-const exact_1 Bool)
(declare-const matched_1 Bool)
(declare-const fee_1 Word)
(declare-const got_1 Bool)
(declare-const used_1 Bool)
(declare-const pending_1 Bool)
(declare-const accounted_1 Bool)
(declare-const badRelease_1 Bool)
(declare-const badAdmission_1 Bool)
; 01..08 phase changes, 09 cancellation/timeout, 0a revoke/expire,
; 0b verified settlement, 0c crash-restart, everything else stutters.
(declare-const e_1 Word)
(declare-const tls_1 Bool)
(declare-const requestOK_1 Bool)
(declare-const endpoint_1 Bool)
(declare-const replyOK_1 Bool)
(declare-const missing_1 Bool)
(declare-const challengeOK_1 Bool)
(declare-const anchored_1 Bool)
; An immutable certified session tuple is represented by its canonical name.

(declare-const presented_1 (_ BitVec 128))
(declare-const logged_1 (_ BitVec 128))
(declare-const authenticatedAttempt_1 Bool)
(define-fun sameHead_1 () Bool (= presented_1 header))
(declare-const validSignature_1 Bool)
(declare-const openA_1 Bool)
(declare-const openB_1 Bool)
(declare-const sameA_1 Bool)
(declare-const sameB_1 Bool)
(declare-const senderA_1 Bool)
(declare-const senderB_1 Bool)
(declare-const attestedA_1 Bool)
(declare-const attestedB_1 Bool)
(declare-const correctTagA_1 Bool)
(declare-const correctTagB_1 Bool)
(declare-const valueA_1 Word)
(declare-const valueB_1 Word)



(declare-const consumeReceipt_1 Bool)
(declare-const releaseTicket_1 Bool)
(declare-const validSettlement_1 Bool)
(declare-const trulySettled_1 Bool)
; Boolean constants below enable omission tests only in the proof harness.












(define-fun normal_1 () Bool (not (or skipOrigin skipHead skipOpen skipSecond skipEqual skipTag skipFreshRelease skipFreshAdmission discardPending earlyPad repeatRelease rollback)))
; Bad-event complements, not claims that a deployed backend satisfies them.
; A verified signature authenticates some issued header, not its relevance to this session.
(declare-const signedSomewhere_1 Bool)
(define-fun assumptions_1 () Bool
  (and (=> validSignature_1 signedSomewhere_1)
       (=> (and sameHead_1 openA_1) sameA_1) (=> (and sameHead_1 openB_1) sameB_1)
       (=> validSettlement_1 trulySettled_1)
       (=> (and (not maliciousA) senderA_1) (and attestedA_1 correctTagA_1 (= valueA_1 (bvxor output pad))))
       (=> (and maliciousA senderB_1) (and attestedB_1 correctTagB_1 (= valueB_1 (bvxor output pad))))))
(define-fun current_1 () Bool (inv p_1 src_1 exact_1 matched_1 fee_1 got_1 used_1 pending_1 accounted_1 badRelease_1 badAdmission_1))
(define-fun move_1 ((stage Word)) Bool (and (not cancelled_1) (= e_1 stage) (= stage (bvadd p_1 #x01))))
(define-fun origin_1 () Bool (and endpoint_1 requestOK_1 challengeOK_1 (= logged_1 header)
  (or (and missing_1 authenticatedAttempt_1 (not replyOK_1))
      (and (not missing_1) tls_1 replyOK_1))))
(define-fun issue_1 () Bool (and (move_1 #x01) (not stale_1)))
(define-fun sent_1 () Bool (and (move_1 #x02) (not stale_1)))
(define-fun signer_1 () Bool (and (move_1 #x03) (or origin_1 skipOrigin)))
(define-fun compute_1 () Bool (and (move_1 #x04) validSignature_1 anchored_1 (or sameHead_1 skipHead) (or (and openA_1 openB_1) skipOpen)))
(define-fun pair_1 () Bool (and (move_1 #x05) senderA_1 attestedA_1 (or (and senderB_1 attestedB_1) skipSecond)
         (or (= valueA_1 valueB_1) skipEqual) (or (and correctTagA_1 correctTagB_1) skipTag)))
(define-fun release_1 () Bool (and (or (move_1 #x06) (and repeatRelease (= p_1 #x06) (= e_1 #x06))) (or (not stale_1) skipFreshRelease)))
(define-fun delivery_1 () Bool (or (and (move_1 #x07) releaseTicket_1) (and earlyPad (= p_1 #x04) (= e_1 #x07))))
(define-fun admit_1 () Bool (and (move_1 #x08) (or (not stale_1) skipFreshAdmission) consumeReceipt_1))
(define-fun settle_1 () Bool (and (= e_1 #x0b) (has p_1 #x02) validSettlement_1))
(define-fun advance_1 () Bool (or issue_1 sent_1 signer_1 compute_1 pair_1 release_1 delivery_1 admit_1))
(define-fun stale2_1 () Bool (or stale_1 (= e_1 #x0a)))
(define-fun cancelled2_1 () Bool (or cancelled_1 (and (= e_1 #x09) (not (has p_1 #x06)))))
; Post-release_1 timeout cannot undo a release_1 or its charge. A transfer can remain late.
(define-fun after_1 () Word (ite (and rollback (= e_1 #x0c)) #x00 (ite advance_1 e_1 p_1)))
(define-fun newSource_1 () Bool (or src_1 (and signer_1 origin_1)))
(define-fun newInput_1 () Bool (or exact_1 (and compute_1 src_1 sameHead_1 signedSomewhere_1 sameA_1 sameB_1)))
(define-fun newPair_1 () Bool (or matched_1 (and pair_1 exact_1 senderA_1 senderB_1 attestedA_1 attestedB_1 correctTagA_1 correctTagB_1
              (= (bvxor valueA_1 pad) output) (= (bvxor valueB_1 pad) output))))
(define-fun fee2_1 () Word (ite release_1 (bvadd fee_1 #x01) fee_1))
(define-fun pending2_1 () Bool (and (or pending_1 sent_1) (not settle_1) (not (and discardPending (= e_1 #x09)))))
(define-fun closed2_1 () Bool (or accounted_1 (and settle_1 trulySettled_1)))
(define-fun next_1 () Bool (inv after_1 newSource_1 newInput_1 newPair_1 fee2_1 (or got_1 delivery_1)
           (or used_1 admit_1) pending2_1 closed2_1 (or badRelease_1 (and release_1 stale_1)) (or badAdmission_1 (and admit_1 stale_1))))
(define-fun pre_1 () Bool (and assumptions_1 current_1))
(assert assumptions_1)
(assert (= p_1 after_0))
(assert (= stale_1 stale2_0))
(assert (= cancelled_1 cancelled2_0))
(assert (= src_1 newSource_0))
(assert (= exact_1 newInput_0))
(assert (= matched_1 newPair_0))
(assert (= fee_1 fee2_0))
(assert (= got_1 (or got_0 delivery_0)))
(assert (= used_1 (or used_0 admit_0)))
(assert (= pending_1 pending2_0))
(assert (= accounted_1 closed2_0))
(assert (= badRelease_1 (or badRelease_0 (and release_0 stale_0))))
(assert (= badAdmission_1 (or badAdmission_0 (and admit_0 stale_0))))
(declare-const p_2 Word)
(declare-const cancelled_2 Bool)
(declare-const stale_2 Bool)
(declare-const src_2 Bool)
(declare-const exact_2 Bool)
(declare-const matched_2 Bool)
(declare-const fee_2 Word)
(declare-const got_2 Bool)
(declare-const used_2 Bool)
(declare-const pending_2 Bool)
(declare-const accounted_2 Bool)
(declare-const badRelease_2 Bool)
(declare-const badAdmission_2 Bool)
; 01..08 phase changes, 09 cancellation/timeout, 0a revoke/expire,
; 0b verified settlement, 0c crash-restart, everything else stutters.
(declare-const e_2 Word)
(declare-const tls_2 Bool)
(declare-const requestOK_2 Bool)
(declare-const endpoint_2 Bool)
(declare-const replyOK_2 Bool)
(declare-const missing_2 Bool)
(declare-const challengeOK_2 Bool)
(declare-const anchored_2 Bool)
; An immutable certified session tuple is represented by its canonical name.

(declare-const presented_2 (_ BitVec 128))
(declare-const logged_2 (_ BitVec 128))
(declare-const authenticatedAttempt_2 Bool)
(define-fun sameHead_2 () Bool (= presented_2 header))
(declare-const validSignature_2 Bool)
(declare-const openA_2 Bool)
(declare-const openB_2 Bool)
(declare-const sameA_2 Bool)
(declare-const sameB_2 Bool)
(declare-const senderA_2 Bool)
(declare-const senderB_2 Bool)
(declare-const attestedA_2 Bool)
(declare-const attestedB_2 Bool)
(declare-const correctTagA_2 Bool)
(declare-const correctTagB_2 Bool)
(declare-const valueA_2 Word)
(declare-const valueB_2 Word)



(declare-const consumeReceipt_2 Bool)
(declare-const releaseTicket_2 Bool)
(declare-const validSettlement_2 Bool)
(declare-const trulySettled_2 Bool)
; Boolean constants below enable omission tests only in the proof harness.












(define-fun normal_2 () Bool (not (or skipOrigin skipHead skipOpen skipSecond skipEqual skipTag skipFreshRelease skipFreshAdmission discardPending earlyPad repeatRelease rollback)))
; Bad-event complements, not claims that a deployed backend satisfies them.
; A verified signature authenticates some issued header, not its relevance to this session.
(declare-const signedSomewhere_2 Bool)
(define-fun assumptions_2 () Bool
  (and (=> validSignature_2 signedSomewhere_2)
       (=> (and sameHead_2 openA_2) sameA_2) (=> (and sameHead_2 openB_2) sameB_2)
       (=> validSettlement_2 trulySettled_2)
       (=> (and (not maliciousA) senderA_2) (and attestedA_2 correctTagA_2 (= valueA_2 (bvxor output pad))))
       (=> (and maliciousA senderB_2) (and attestedB_2 correctTagB_2 (= valueB_2 (bvxor output pad))))))
(define-fun current_2 () Bool (inv p_2 src_2 exact_2 matched_2 fee_2 got_2 used_2 pending_2 accounted_2 badRelease_2 badAdmission_2))
(define-fun move_2 ((stage Word)) Bool (and (not cancelled_2) (= e_2 stage) (= stage (bvadd p_2 #x01))))
(define-fun origin_2 () Bool (and endpoint_2 requestOK_2 challengeOK_2 (= logged_2 header)
  (or (and missing_2 authenticatedAttempt_2 (not replyOK_2))
      (and (not missing_2) tls_2 replyOK_2))))
(define-fun issue_2 () Bool (and (move_2 #x01) (not stale_2)))
(define-fun sent_2 () Bool (and (move_2 #x02) (not stale_2)))
(define-fun signer_2 () Bool (and (move_2 #x03) (or origin_2 skipOrigin)))
(define-fun compute_2 () Bool (and (move_2 #x04) validSignature_2 anchored_2 (or sameHead_2 skipHead) (or (and openA_2 openB_2) skipOpen)))
(define-fun pair_2 () Bool (and (move_2 #x05) senderA_2 attestedA_2 (or (and senderB_2 attestedB_2) skipSecond)
         (or (= valueA_2 valueB_2) skipEqual) (or (and correctTagA_2 correctTagB_2) skipTag)))
(define-fun release_2 () Bool (and (or (move_2 #x06) (and repeatRelease (= p_2 #x06) (= e_2 #x06))) (or (not stale_2) skipFreshRelease)))
(define-fun delivery_2 () Bool (or (and (move_2 #x07) releaseTicket_2) (and earlyPad (= p_2 #x04) (= e_2 #x07))))
(define-fun admit_2 () Bool (and (move_2 #x08) (or (not stale_2) skipFreshAdmission) consumeReceipt_2))
(define-fun settle_2 () Bool (and (= e_2 #x0b) (has p_2 #x02) validSettlement_2))
(define-fun advance_2 () Bool (or issue_2 sent_2 signer_2 compute_2 pair_2 release_2 delivery_2 admit_2))
(define-fun stale2_2 () Bool (or stale_2 (= e_2 #x0a)))
(define-fun cancelled2_2 () Bool (or cancelled_2 (and (= e_2 #x09) (not (has p_2 #x06)))))
; Post-release_2 timeout cannot undo a release_2 or its charge. A transfer can remain late.
(define-fun after_2 () Word (ite (and rollback (= e_2 #x0c)) #x00 (ite advance_2 e_2 p_2)))
(define-fun newSource_2 () Bool (or src_2 (and signer_2 origin_2)))
(define-fun newInput_2 () Bool (or exact_2 (and compute_2 src_2 sameHead_2 signedSomewhere_2 sameA_2 sameB_2)))
(define-fun newPair_2 () Bool (or matched_2 (and pair_2 exact_2 senderA_2 senderB_2 attestedA_2 attestedB_2 correctTagA_2 correctTagB_2
              (= (bvxor valueA_2 pad) output) (= (bvxor valueB_2 pad) output))))
(define-fun fee2_2 () Word (ite release_2 (bvadd fee_2 #x01) fee_2))
(define-fun pending2_2 () Bool (and (or pending_2 sent_2) (not settle_2) (not (and discardPending (= e_2 #x09)))))
(define-fun closed2_2 () Bool (or accounted_2 (and settle_2 trulySettled_2)))
(define-fun next_2 () Bool (inv after_2 newSource_2 newInput_2 newPair_2 fee2_2 (or got_2 delivery_2)
           (or used_2 admit_2) pending2_2 closed2_2 (or badRelease_2 (and release_2 stale_2)) (or badAdmission_2 (and admit_2 stale_2))))
(define-fun pre_2 () Bool (and assumptions_2 current_2))
(assert assumptions_2)
(assert (= p_2 after_1))
(assert (= stale_2 stale2_1))
(assert (= cancelled_2 cancelled2_1))
(assert (= src_2 newSource_1))
(assert (= exact_2 newInput_1))
(assert (= matched_2 newPair_1))
(assert (= fee_2 fee2_1))
(assert (= got_2 (or got_1 delivery_1)))
(assert (= used_2 (or used_1 admit_1)))
(assert (= pending_2 pending2_1))
(assert (= accounted_2 closed2_1))
(assert (= badRelease_2 (or badRelease_1 (and release_1 stale_1))))
(assert (= badAdmission_2 (or badAdmission_1 (and admit_1 stale_1))))
(declare-const p_3 Word)
(declare-const cancelled_3 Bool)
(declare-const stale_3 Bool)
(declare-const src_3 Bool)
(declare-const exact_3 Bool)
(declare-const matched_3 Bool)
(declare-const fee_3 Word)
(declare-const got_3 Bool)
(declare-const used_3 Bool)
(declare-const pending_3 Bool)
(declare-const accounted_3 Bool)
(declare-const badRelease_3 Bool)
(declare-const badAdmission_3 Bool)
; 01..08 phase changes, 09 cancellation/timeout, 0a revoke/expire,
; 0b verified settlement, 0c crash-restart, everything else stutters.
(declare-const e_3 Word)
(declare-const tls_3 Bool)
(declare-const requestOK_3 Bool)
(declare-const endpoint_3 Bool)
(declare-const replyOK_3 Bool)
(declare-const missing_3 Bool)
(declare-const challengeOK_3 Bool)
(declare-const anchored_3 Bool)
; An immutable certified session tuple is represented by its canonical name.

(declare-const presented_3 (_ BitVec 128))
(declare-const logged_3 (_ BitVec 128))
(declare-const authenticatedAttempt_3 Bool)
(define-fun sameHead_3 () Bool (= presented_3 header))
(declare-const validSignature_3 Bool)
(declare-const openA_3 Bool)
(declare-const openB_3 Bool)
(declare-const sameA_3 Bool)
(declare-const sameB_3 Bool)
(declare-const senderA_3 Bool)
(declare-const senderB_3 Bool)
(declare-const attestedA_3 Bool)
(declare-const attestedB_3 Bool)
(declare-const correctTagA_3 Bool)
(declare-const correctTagB_3 Bool)
(declare-const valueA_3 Word)
(declare-const valueB_3 Word)



(declare-const consumeReceipt_3 Bool)
(declare-const releaseTicket_3 Bool)
(declare-const validSettlement_3 Bool)
(declare-const trulySettled_3 Bool)
; Boolean constants below enable omission tests only in the proof harness.












(define-fun normal_3 () Bool (not (or skipOrigin skipHead skipOpen skipSecond skipEqual skipTag skipFreshRelease skipFreshAdmission discardPending earlyPad repeatRelease rollback)))
; Bad-event complements, not claims that a deployed backend satisfies them.
; A verified signature authenticates some issued header, not its relevance to this session.
(declare-const signedSomewhere_3 Bool)
(define-fun assumptions_3 () Bool
  (and (=> validSignature_3 signedSomewhere_3)
       (=> (and sameHead_3 openA_3) sameA_3) (=> (and sameHead_3 openB_3) sameB_3)
       (=> validSettlement_3 trulySettled_3)
       (=> (and (not maliciousA) senderA_3) (and attestedA_3 correctTagA_3 (= valueA_3 (bvxor output pad))))
       (=> (and maliciousA senderB_3) (and attestedB_3 correctTagB_3 (= valueB_3 (bvxor output pad))))))
(define-fun current_3 () Bool (inv p_3 src_3 exact_3 matched_3 fee_3 got_3 used_3 pending_3 accounted_3 badRelease_3 badAdmission_3))
(define-fun move_3 ((stage Word)) Bool (and (not cancelled_3) (= e_3 stage) (= stage (bvadd p_3 #x01))))
(define-fun origin_3 () Bool (and endpoint_3 requestOK_3 challengeOK_3 (= logged_3 header)
  (or (and missing_3 authenticatedAttempt_3 (not replyOK_3))
      (and (not missing_3) tls_3 replyOK_3))))
(define-fun issue_3 () Bool (and (move_3 #x01) (not stale_3)))
(define-fun sent_3 () Bool (and (move_3 #x02) (not stale_3)))
(define-fun signer_3 () Bool (and (move_3 #x03) (or origin_3 skipOrigin)))
(define-fun compute_3 () Bool (and (move_3 #x04) validSignature_3 anchored_3 (or sameHead_3 skipHead) (or (and openA_3 openB_3) skipOpen)))
(define-fun pair_3 () Bool (and (move_3 #x05) senderA_3 attestedA_3 (or (and senderB_3 attestedB_3) skipSecond)
         (or (= valueA_3 valueB_3) skipEqual) (or (and correctTagA_3 correctTagB_3) skipTag)))
(define-fun release_3 () Bool (and (or (move_3 #x06) (and repeatRelease (= p_3 #x06) (= e_3 #x06))) (or (not stale_3) skipFreshRelease)))
(define-fun delivery_3 () Bool (or (and (move_3 #x07) releaseTicket_3) (and earlyPad (= p_3 #x04) (= e_3 #x07))))
(define-fun admit_3 () Bool (and (move_3 #x08) (or (not stale_3) skipFreshAdmission) consumeReceipt_3))
(define-fun settle_3 () Bool (and (= e_3 #x0b) (has p_3 #x02) validSettlement_3))
(define-fun advance_3 () Bool (or issue_3 sent_3 signer_3 compute_3 pair_3 release_3 delivery_3 admit_3))
(define-fun stale2_3 () Bool (or stale_3 (= e_3 #x0a)))
(define-fun cancelled2_3 () Bool (or cancelled_3 (and (= e_3 #x09) (not (has p_3 #x06)))))
; Post-release_3 timeout cannot undo a release_3 or its charge. A transfer can remain late.
(define-fun after_3 () Word (ite (and rollback (= e_3 #x0c)) #x00 (ite advance_3 e_3 p_3)))
(define-fun newSource_3 () Bool (or src_3 (and signer_3 origin_3)))
(define-fun newInput_3 () Bool (or exact_3 (and compute_3 src_3 sameHead_3 signedSomewhere_3 sameA_3 sameB_3)))
(define-fun newPair_3 () Bool (or matched_3 (and pair_3 exact_3 senderA_3 senderB_3 attestedA_3 attestedB_3 correctTagA_3 correctTagB_3
              (= (bvxor valueA_3 pad) output) (= (bvxor valueB_3 pad) output))))
(define-fun fee2_3 () Word (ite release_3 (bvadd fee_3 #x01) fee_3))
(define-fun pending2_3 () Bool (and (or pending_3 sent_3) (not settle_3) (not (and discardPending (= e_3 #x09)))))
(define-fun closed2_3 () Bool (or accounted_3 (and settle_3 trulySettled_3)))
(define-fun next_3 () Bool (inv after_3 newSource_3 newInput_3 newPair_3 fee2_3 (or got_3 delivery_3)
           (or used_3 admit_3) pending2_3 closed2_3 (or badRelease_3 (and release_3 stale_3)) (or badAdmission_3 (and admit_3 stale_3))))
(define-fun pre_3 () Bool (and assumptions_3 current_3))
(assert assumptions_3)
(assert (= p_3 after_2))
(assert (= stale_3 stale2_2))
(assert (= cancelled_3 cancelled2_2))
(assert (= src_3 newSource_2))
(assert (= exact_3 newInput_2))
(assert (= matched_3 newPair_2))
(assert (= fee_3 fee2_2))
(assert (= got_3 (or got_2 delivery_2)))
(assert (= used_3 (or used_2 admit_2)))
(assert (= pending_3 pending2_2))
(assert (= accounted_3 closed2_2))
(assert (= badRelease_3 (or badRelease_2 (and release_2 stale_2))))
(assert (= badAdmission_3 (or badAdmission_2 (and admit_2 stale_2))))
(declare-const p_4 Word)
(declare-const cancelled_4 Bool)
(declare-const stale_4 Bool)
(declare-const src_4 Bool)
(declare-const exact_4 Bool)
(declare-const matched_4 Bool)
(declare-const fee_4 Word)
(declare-const got_4 Bool)
(declare-const used_4 Bool)
(declare-const pending_4 Bool)
(declare-const accounted_4 Bool)
(declare-const badRelease_4 Bool)
(declare-const badAdmission_4 Bool)
; 01..08 phase changes, 09 cancellation/timeout, 0a revoke/expire,
; 0b verified settlement, 0c crash-restart, everything else stutters.
(declare-const e_4 Word)
(declare-const tls_4 Bool)
(declare-const requestOK_4 Bool)
(declare-const endpoint_4 Bool)
(declare-const replyOK_4 Bool)
(declare-const missing_4 Bool)
(declare-const challengeOK_4 Bool)
(declare-const anchored_4 Bool)
; An immutable certified session tuple is represented by its canonical name.

(declare-const presented_4 (_ BitVec 128))
(declare-const logged_4 (_ BitVec 128))
(declare-const authenticatedAttempt_4 Bool)
(define-fun sameHead_4 () Bool (= presented_4 header))
(declare-const validSignature_4 Bool)
(declare-const openA_4 Bool)
(declare-const openB_4 Bool)
(declare-const sameA_4 Bool)
(declare-const sameB_4 Bool)
(declare-const senderA_4 Bool)
(declare-const senderB_4 Bool)
(declare-const attestedA_4 Bool)
(declare-const attestedB_4 Bool)
(declare-const correctTagA_4 Bool)
(declare-const correctTagB_4 Bool)
(declare-const valueA_4 Word)
(declare-const valueB_4 Word)



(declare-const consumeReceipt_4 Bool)
(declare-const releaseTicket_4 Bool)
(declare-const validSettlement_4 Bool)
(declare-const trulySettled_4 Bool)
; Boolean constants below enable omission tests only in the proof harness.












(define-fun normal_4 () Bool (not (or skipOrigin skipHead skipOpen skipSecond skipEqual skipTag skipFreshRelease skipFreshAdmission discardPending earlyPad repeatRelease rollback)))
; Bad-event complements, not claims that a deployed backend satisfies them.
; A verified signature authenticates some issued header, not its relevance to this session.
(declare-const signedSomewhere_4 Bool)
(define-fun assumptions_4 () Bool
  (and (=> validSignature_4 signedSomewhere_4)
       (=> (and sameHead_4 openA_4) sameA_4) (=> (and sameHead_4 openB_4) sameB_4)
       (=> validSettlement_4 trulySettled_4)
       (=> (and (not maliciousA) senderA_4) (and attestedA_4 correctTagA_4 (= valueA_4 (bvxor output pad))))
       (=> (and maliciousA senderB_4) (and attestedB_4 correctTagB_4 (= valueB_4 (bvxor output pad))))))
(define-fun current_4 () Bool (inv p_4 src_4 exact_4 matched_4 fee_4 got_4 used_4 pending_4 accounted_4 badRelease_4 badAdmission_4))
(define-fun move_4 ((stage Word)) Bool (and (not cancelled_4) (= e_4 stage) (= stage (bvadd p_4 #x01))))
(define-fun origin_4 () Bool (and endpoint_4 requestOK_4 challengeOK_4 (= logged_4 header)
  (or (and missing_4 authenticatedAttempt_4 (not replyOK_4))
      (and (not missing_4) tls_4 replyOK_4))))
(define-fun issue_4 () Bool (and (move_4 #x01) (not stale_4)))
(define-fun sent_4 () Bool (and (move_4 #x02) (not stale_4)))
(define-fun signer_4 () Bool (and (move_4 #x03) (or origin_4 skipOrigin)))
(define-fun compute_4 () Bool (and (move_4 #x04) validSignature_4 anchored_4 (or sameHead_4 skipHead) (or (and openA_4 openB_4) skipOpen)))
(define-fun pair_4 () Bool (and (move_4 #x05) senderA_4 attestedA_4 (or (and senderB_4 attestedB_4) skipSecond)
         (or (= valueA_4 valueB_4) skipEqual) (or (and correctTagA_4 correctTagB_4) skipTag)))
(define-fun release_4 () Bool (and (or (move_4 #x06) (and repeatRelease (= p_4 #x06) (= e_4 #x06))) (or (not stale_4) skipFreshRelease)))
(define-fun delivery_4 () Bool (or (and (move_4 #x07) releaseTicket_4) (and earlyPad (= p_4 #x04) (= e_4 #x07))))
(define-fun admit_4 () Bool (and (move_4 #x08) (or (not stale_4) skipFreshAdmission) consumeReceipt_4))
(define-fun settle_4 () Bool (and (= e_4 #x0b) (has p_4 #x02) validSettlement_4))
(define-fun advance_4 () Bool (or issue_4 sent_4 signer_4 compute_4 pair_4 release_4 delivery_4 admit_4))
(define-fun stale2_4 () Bool (or stale_4 (= e_4 #x0a)))
(define-fun cancelled2_4 () Bool (or cancelled_4 (and (= e_4 #x09) (not (has p_4 #x06)))))
; Post-release_4 timeout cannot undo a release_4 or its charge. A transfer can remain late.
(define-fun after_4 () Word (ite (and rollback (= e_4 #x0c)) #x00 (ite advance_4 e_4 p_4)))
(define-fun newSource_4 () Bool (or src_4 (and signer_4 origin_4)))
(define-fun newInput_4 () Bool (or exact_4 (and compute_4 src_4 sameHead_4 signedSomewhere_4 sameA_4 sameB_4)))
(define-fun newPair_4 () Bool (or matched_4 (and pair_4 exact_4 senderA_4 senderB_4 attestedA_4 attestedB_4 correctTagA_4 correctTagB_4
              (= (bvxor valueA_4 pad) output) (= (bvxor valueB_4 pad) output))))
(define-fun fee2_4 () Word (ite release_4 (bvadd fee_4 #x01) fee_4))
(define-fun pending2_4 () Bool (and (or pending_4 sent_4) (not settle_4) (not (and discardPending (= e_4 #x09)))))
(define-fun closed2_4 () Bool (or accounted_4 (and settle_4 trulySettled_4)))
(define-fun next_4 () Bool (inv after_4 newSource_4 newInput_4 newPair_4 fee2_4 (or got_4 delivery_4)
           (or used_4 admit_4) pending2_4 closed2_4 (or badRelease_4 (and release_4 stale_4)) (or badAdmission_4 (and admit_4 stale_4))))
(define-fun pre_4 () Bool (and assumptions_4 current_4))
(assert assumptions_4)
(assert (= p_4 after_3))
(assert (= stale_4 stale2_3))
(assert (= cancelled_4 cancelled2_3))
(assert (= src_4 newSource_3))
(assert (= exact_4 newInput_3))
(assert (= matched_4 newPair_3))
(assert (= fee_4 fee2_3))
(assert (= got_4 (or got_3 delivery_3)))
(assert (= used_4 (or used_3 admit_3)))
(assert (= pending_4 pending2_3))
(assert (= accounted_4 closed2_3))
(assert (= badRelease_4 (or badRelease_3 (and release_3 stale_3))))
(assert (= badAdmission_4 (or badAdmission_3 (and admit_3 stale_3))))
(declare-const p_5 Word)
(declare-const cancelled_5 Bool)
(declare-const stale_5 Bool)
(declare-const src_5 Bool)
(declare-const exact_5 Bool)
(declare-const matched_5 Bool)
(declare-const fee_5 Word)
(declare-const got_5 Bool)
(declare-const used_5 Bool)
(declare-const pending_5 Bool)
(declare-const accounted_5 Bool)
(declare-const badRelease_5 Bool)
(declare-const badAdmission_5 Bool)
; 01..08 phase changes, 09 cancellation/timeout, 0a revoke/expire,
; 0b verified settlement, 0c crash-restart, everything else stutters.
(declare-const e_5 Word)
(declare-const tls_5 Bool)
(declare-const requestOK_5 Bool)
(declare-const endpoint_5 Bool)
(declare-const replyOK_5 Bool)
(declare-const missing_5 Bool)
(declare-const challengeOK_5 Bool)
(declare-const anchored_5 Bool)
; An immutable certified session tuple is represented by its canonical name.

(declare-const presented_5 (_ BitVec 128))
(declare-const logged_5 (_ BitVec 128))
(declare-const authenticatedAttempt_5 Bool)
(define-fun sameHead_5 () Bool (= presented_5 header))
(declare-const validSignature_5 Bool)
(declare-const openA_5 Bool)
(declare-const openB_5 Bool)
(declare-const sameA_5 Bool)
(declare-const sameB_5 Bool)
(declare-const senderA_5 Bool)
(declare-const senderB_5 Bool)
(declare-const attestedA_5 Bool)
(declare-const attestedB_5 Bool)
(declare-const correctTagA_5 Bool)
(declare-const correctTagB_5 Bool)
(declare-const valueA_5 Word)
(declare-const valueB_5 Word)



(declare-const consumeReceipt_5 Bool)
(declare-const releaseTicket_5 Bool)
(declare-const validSettlement_5 Bool)
(declare-const trulySettled_5 Bool)
; Boolean constants below enable omission tests only in the proof harness.












(define-fun normal_5 () Bool (not (or skipOrigin skipHead skipOpen skipSecond skipEqual skipTag skipFreshRelease skipFreshAdmission discardPending earlyPad repeatRelease rollback)))
; Bad-event complements, not claims that a deployed backend satisfies them.
; A verified signature authenticates some issued header, not its relevance to this session.
(declare-const signedSomewhere_5 Bool)
(define-fun assumptions_5 () Bool
  (and (=> validSignature_5 signedSomewhere_5)
       (=> (and sameHead_5 openA_5) sameA_5) (=> (and sameHead_5 openB_5) sameB_5)
       (=> validSettlement_5 trulySettled_5)
       (=> (and (not maliciousA) senderA_5) (and attestedA_5 correctTagA_5 (= valueA_5 (bvxor output pad))))
       (=> (and maliciousA senderB_5) (and attestedB_5 correctTagB_5 (= valueB_5 (bvxor output pad))))))
(define-fun current_5 () Bool (inv p_5 src_5 exact_5 matched_5 fee_5 got_5 used_5 pending_5 accounted_5 badRelease_5 badAdmission_5))
(define-fun move_5 ((stage Word)) Bool (and (not cancelled_5) (= e_5 stage) (= stage (bvadd p_5 #x01))))
(define-fun origin_5 () Bool (and endpoint_5 requestOK_5 challengeOK_5 (= logged_5 header)
  (or (and missing_5 authenticatedAttempt_5 (not replyOK_5))
      (and (not missing_5) tls_5 replyOK_5))))
(define-fun issue_5 () Bool (and (move_5 #x01) (not stale_5)))
(define-fun sent_5 () Bool (and (move_5 #x02) (not stale_5)))
(define-fun signer_5 () Bool (and (move_5 #x03) (or origin_5 skipOrigin)))
(define-fun compute_5 () Bool (and (move_5 #x04) validSignature_5 anchored_5 (or sameHead_5 skipHead) (or (and openA_5 openB_5) skipOpen)))
(define-fun pair_5 () Bool (and (move_5 #x05) senderA_5 attestedA_5 (or (and senderB_5 attestedB_5) skipSecond)
         (or (= valueA_5 valueB_5) skipEqual) (or (and correctTagA_5 correctTagB_5) skipTag)))
(define-fun release_5 () Bool (and (or (move_5 #x06) (and repeatRelease (= p_5 #x06) (= e_5 #x06))) (or (not stale_5) skipFreshRelease)))
(define-fun delivery_5 () Bool (or (and (move_5 #x07) releaseTicket_5) (and earlyPad (= p_5 #x04) (= e_5 #x07))))
(define-fun admit_5 () Bool (and (move_5 #x08) (or (not stale_5) skipFreshAdmission) consumeReceipt_5))
(define-fun settle_5 () Bool (and (= e_5 #x0b) (has p_5 #x02) validSettlement_5))
(define-fun advance_5 () Bool (or issue_5 sent_5 signer_5 compute_5 pair_5 release_5 delivery_5 admit_5))
(define-fun stale2_5 () Bool (or stale_5 (= e_5 #x0a)))
(define-fun cancelled2_5 () Bool (or cancelled_5 (and (= e_5 #x09) (not (has p_5 #x06)))))
; Post-release_5 timeout cannot undo a release_5 or its charge. A transfer can remain late.
(define-fun after_5 () Word (ite (and rollback (= e_5 #x0c)) #x00 (ite advance_5 e_5 p_5)))
(define-fun newSource_5 () Bool (or src_5 (and signer_5 origin_5)))
(define-fun newInput_5 () Bool (or exact_5 (and compute_5 src_5 sameHead_5 signedSomewhere_5 sameA_5 sameB_5)))
(define-fun newPair_5 () Bool (or matched_5 (and pair_5 exact_5 senderA_5 senderB_5 attestedA_5 attestedB_5 correctTagA_5 correctTagB_5
              (= (bvxor valueA_5 pad) output) (= (bvxor valueB_5 pad) output))))
(define-fun fee2_5 () Word (ite release_5 (bvadd fee_5 #x01) fee_5))
(define-fun pending2_5 () Bool (and (or pending_5 sent_5) (not settle_5) (not (and discardPending (= e_5 #x09)))))
(define-fun closed2_5 () Bool (or accounted_5 (and settle_5 trulySettled_5)))
(define-fun next_5 () Bool (inv after_5 newSource_5 newInput_5 newPair_5 fee2_5 (or got_5 delivery_5)
           (or used_5 admit_5) pending2_5 closed2_5 (or badRelease_5 (and release_5 stale_5)) (or badAdmission_5 (and admit_5 stale_5))))
(define-fun pre_5 () Bool (and assumptions_5 current_5))
(assert assumptions_5)
(assert (= p_5 after_4))
(assert (= stale_5 stale2_4))
(assert (= cancelled_5 cancelled2_4))
(assert (= src_5 newSource_4))
(assert (= exact_5 newInput_4))
(assert (= matched_5 newPair_4))
(assert (= fee_5 fee2_4))
(assert (= got_5 (or got_4 delivery_4)))
(assert (= used_5 (or used_4 admit_4)))
(assert (= pending_5 pending2_4))
(assert (= accounted_5 closed2_4))
(assert (= badRelease_5 (or badRelease_4 (and release_4 stale_4))))
(assert (= badAdmission_5 (or badAdmission_4 (and admit_4 stale_4))))
(declare-const p_6 Word)
(declare-const cancelled_6 Bool)
(declare-const stale_6 Bool)
(declare-const src_6 Bool)
(declare-const exact_6 Bool)
(declare-const matched_6 Bool)
(declare-const fee_6 Word)
(declare-const got_6 Bool)
(declare-const used_6 Bool)
(declare-const pending_6 Bool)
(declare-const accounted_6 Bool)
(declare-const badRelease_6 Bool)
(declare-const badAdmission_6 Bool)
; 01..08 phase changes, 09 cancellation/timeout, 0a revoke/expire,
; 0b verified settlement, 0c crash-restart, everything else stutters.
(declare-const e_6 Word)
(declare-const tls_6 Bool)
(declare-const requestOK_6 Bool)
(declare-const endpoint_6 Bool)
(declare-const replyOK_6 Bool)
(declare-const missing_6 Bool)
(declare-const challengeOK_6 Bool)
(declare-const anchored_6 Bool)
; An immutable certified session tuple is represented by its canonical name.

(declare-const presented_6 (_ BitVec 128))
(declare-const logged_6 (_ BitVec 128))
(declare-const authenticatedAttempt_6 Bool)
(define-fun sameHead_6 () Bool (= presented_6 header))
(declare-const validSignature_6 Bool)
(declare-const openA_6 Bool)
(declare-const openB_6 Bool)
(declare-const sameA_6 Bool)
(declare-const sameB_6 Bool)
(declare-const senderA_6 Bool)
(declare-const senderB_6 Bool)
(declare-const attestedA_6 Bool)
(declare-const attestedB_6 Bool)
(declare-const correctTagA_6 Bool)
(declare-const correctTagB_6 Bool)
(declare-const valueA_6 Word)
(declare-const valueB_6 Word)



(declare-const consumeReceipt_6 Bool)
(declare-const releaseTicket_6 Bool)
(declare-const validSettlement_6 Bool)
(declare-const trulySettled_6 Bool)
; Boolean constants below enable omission tests only in the proof harness.












(define-fun normal_6 () Bool (not (or skipOrigin skipHead skipOpen skipSecond skipEqual skipTag skipFreshRelease skipFreshAdmission discardPending earlyPad repeatRelease rollback)))
; Bad-event complements, not claims that a deployed backend satisfies them.
; A verified signature authenticates some issued header, not its relevance to this session.
(declare-const signedSomewhere_6 Bool)
(define-fun assumptions_6 () Bool
  (and (=> validSignature_6 signedSomewhere_6)
       (=> (and sameHead_6 openA_6) sameA_6) (=> (and sameHead_6 openB_6) sameB_6)
       (=> validSettlement_6 trulySettled_6)
       (=> (and (not maliciousA) senderA_6) (and attestedA_6 correctTagA_6 (= valueA_6 (bvxor output pad))))
       (=> (and maliciousA senderB_6) (and attestedB_6 correctTagB_6 (= valueB_6 (bvxor output pad))))))
(define-fun current_6 () Bool (inv p_6 src_6 exact_6 matched_6 fee_6 got_6 used_6 pending_6 accounted_6 badRelease_6 badAdmission_6))
(define-fun move_6 ((stage Word)) Bool (and (not cancelled_6) (= e_6 stage) (= stage (bvadd p_6 #x01))))
(define-fun origin_6 () Bool (and endpoint_6 requestOK_6 challengeOK_6 (= logged_6 header)
  (or (and missing_6 authenticatedAttempt_6 (not replyOK_6))
      (and (not missing_6) tls_6 replyOK_6))))
(define-fun issue_6 () Bool (and (move_6 #x01) (not stale_6)))
(define-fun sent_6 () Bool (and (move_6 #x02) (not stale_6)))
(define-fun signer_6 () Bool (and (move_6 #x03) (or origin_6 skipOrigin)))
(define-fun compute_6 () Bool (and (move_6 #x04) validSignature_6 anchored_6 (or sameHead_6 skipHead) (or (and openA_6 openB_6) skipOpen)))
(define-fun pair_6 () Bool (and (move_6 #x05) senderA_6 attestedA_6 (or (and senderB_6 attestedB_6) skipSecond)
         (or (= valueA_6 valueB_6) skipEqual) (or (and correctTagA_6 correctTagB_6) skipTag)))
(define-fun release_6 () Bool (and (or (move_6 #x06) (and repeatRelease (= p_6 #x06) (= e_6 #x06))) (or (not stale_6) skipFreshRelease)))
(define-fun delivery_6 () Bool (or (and (move_6 #x07) releaseTicket_6) (and earlyPad (= p_6 #x04) (= e_6 #x07))))
(define-fun admit_6 () Bool (and (move_6 #x08) (or (not stale_6) skipFreshAdmission) consumeReceipt_6))
(define-fun settle_6 () Bool (and (= e_6 #x0b) (has p_6 #x02) validSettlement_6))
(define-fun advance_6 () Bool (or issue_6 sent_6 signer_6 compute_6 pair_6 release_6 delivery_6 admit_6))
(define-fun stale2_6 () Bool (or stale_6 (= e_6 #x0a)))
(define-fun cancelled2_6 () Bool (or cancelled_6 (and (= e_6 #x09) (not (has p_6 #x06)))))
; Post-release_6 timeout cannot undo a release_6 or its charge. A transfer can remain late.
(define-fun after_6 () Word (ite (and rollback (= e_6 #x0c)) #x00 (ite advance_6 e_6 p_6)))
(define-fun newSource_6 () Bool (or src_6 (and signer_6 origin_6)))
(define-fun newInput_6 () Bool (or exact_6 (and compute_6 src_6 sameHead_6 signedSomewhere_6 sameA_6 sameB_6)))
(define-fun newPair_6 () Bool (or matched_6 (and pair_6 exact_6 senderA_6 senderB_6 attestedA_6 attestedB_6 correctTagA_6 correctTagB_6
              (= (bvxor valueA_6 pad) output) (= (bvxor valueB_6 pad) output))))
(define-fun fee2_6 () Word (ite release_6 (bvadd fee_6 #x01) fee_6))
(define-fun pending2_6 () Bool (and (or pending_6 sent_6) (not settle_6) (not (and discardPending (= e_6 #x09)))))
(define-fun closed2_6 () Bool (or accounted_6 (and settle_6 trulySettled_6)))
(define-fun next_6 () Bool (inv after_6 newSource_6 newInput_6 newPair_6 fee2_6 (or got_6 delivery_6)
           (or used_6 admit_6) pending2_6 closed2_6 (or badRelease_6 (and release_6 stale_6)) (or badAdmission_6 (and admit_6 stale_6))))
(define-fun pre_6 () Bool (and assumptions_6 current_6))
(assert assumptions_6)
(assert (= p_6 after_5))
(assert (= stale_6 stale2_5))
(assert (= cancelled_6 cancelled2_5))
(assert (= src_6 newSource_5))
(assert (= exact_6 newInput_5))
(assert (= matched_6 newPair_5))
(assert (= fee_6 fee2_5))
(assert (= got_6 (or got_5 delivery_5)))
(assert (= used_6 (or used_5 admit_5)))
(assert (= pending_6 pending2_5))
(assert (= accounted_6 closed2_5))
(assert (= badRelease_6 (or badRelease_5 (and release_5 stale_5))))
(assert (= badAdmission_6 (or badAdmission_5 (and admit_5 stale_5))))
(declare-const p_7 Word)
(declare-const cancelled_7 Bool)
(declare-const stale_7 Bool)
(declare-const src_7 Bool)
(declare-const exact_7 Bool)
(declare-const matched_7 Bool)
(declare-const fee_7 Word)
(declare-const got_7 Bool)
(declare-const used_7 Bool)
(declare-const pending_7 Bool)
(declare-const accounted_7 Bool)
(declare-const badRelease_7 Bool)
(declare-const badAdmission_7 Bool)
; 01..08 phase changes, 09 cancellation/timeout, 0a revoke/expire,
; 0b verified settlement, 0c crash-restart, everything else stutters.
(declare-const e_7 Word)
(declare-const tls_7 Bool)
(declare-const requestOK_7 Bool)
(declare-const endpoint_7 Bool)
(declare-const replyOK_7 Bool)
(declare-const missing_7 Bool)
(declare-const challengeOK_7 Bool)
(declare-const anchored_7 Bool)
; An immutable certified session tuple is represented by its canonical name.

(declare-const presented_7 (_ BitVec 128))
(declare-const logged_7 (_ BitVec 128))
(declare-const authenticatedAttempt_7 Bool)
(define-fun sameHead_7 () Bool (= presented_7 header))
(declare-const validSignature_7 Bool)
(declare-const openA_7 Bool)
(declare-const openB_7 Bool)
(declare-const sameA_7 Bool)
(declare-const sameB_7 Bool)
(declare-const senderA_7 Bool)
(declare-const senderB_7 Bool)
(declare-const attestedA_7 Bool)
(declare-const attestedB_7 Bool)
(declare-const correctTagA_7 Bool)
(declare-const correctTagB_7 Bool)
(declare-const valueA_7 Word)
(declare-const valueB_7 Word)



(declare-const consumeReceipt_7 Bool)
(declare-const releaseTicket_7 Bool)
(declare-const validSettlement_7 Bool)
(declare-const trulySettled_7 Bool)
; Boolean constants below enable omission tests only in the proof harness.












(define-fun normal_7 () Bool (not (or skipOrigin skipHead skipOpen skipSecond skipEqual skipTag skipFreshRelease skipFreshAdmission discardPending earlyPad repeatRelease rollback)))
; Bad-event complements, not claims that a deployed backend satisfies them.
; A verified signature authenticates some issued header, not its relevance to this session.
(declare-const signedSomewhere_7 Bool)
(define-fun assumptions_7 () Bool
  (and (=> validSignature_7 signedSomewhere_7)
       (=> (and sameHead_7 openA_7) sameA_7) (=> (and sameHead_7 openB_7) sameB_7)
       (=> validSettlement_7 trulySettled_7)
       (=> (and (not maliciousA) senderA_7) (and attestedA_7 correctTagA_7 (= valueA_7 (bvxor output pad))))
       (=> (and maliciousA senderB_7) (and attestedB_7 correctTagB_7 (= valueB_7 (bvxor output pad))))))
(define-fun current_7 () Bool (inv p_7 src_7 exact_7 matched_7 fee_7 got_7 used_7 pending_7 accounted_7 badRelease_7 badAdmission_7))
(define-fun move_7 ((stage Word)) Bool (and (not cancelled_7) (= e_7 stage) (= stage (bvadd p_7 #x01))))
(define-fun origin_7 () Bool (and endpoint_7 requestOK_7 challengeOK_7 (= logged_7 header)
  (or (and missing_7 authenticatedAttempt_7 (not replyOK_7))
      (and (not missing_7) tls_7 replyOK_7))))
(define-fun issue_7 () Bool (and (move_7 #x01) (not stale_7)))
(define-fun sent_7 () Bool (and (move_7 #x02) (not stale_7)))
(define-fun signer_7 () Bool (and (move_7 #x03) (or origin_7 skipOrigin)))
(define-fun compute_7 () Bool (and (move_7 #x04) validSignature_7 anchored_7 (or sameHead_7 skipHead) (or (and openA_7 openB_7) skipOpen)))
(define-fun pair_7 () Bool (and (move_7 #x05) senderA_7 attestedA_7 (or (and senderB_7 attestedB_7) skipSecond)
         (or (= valueA_7 valueB_7) skipEqual) (or (and correctTagA_7 correctTagB_7) skipTag)))
(define-fun release_7 () Bool (and (or (move_7 #x06) (and repeatRelease (= p_7 #x06) (= e_7 #x06))) (or (not stale_7) skipFreshRelease)))
(define-fun delivery_7 () Bool (or (and (move_7 #x07) releaseTicket_7) (and earlyPad (= p_7 #x04) (= e_7 #x07))))
(define-fun admit_7 () Bool (and (move_7 #x08) (or (not stale_7) skipFreshAdmission) consumeReceipt_7))
(define-fun settle_7 () Bool (and (= e_7 #x0b) (has p_7 #x02) validSettlement_7))
(define-fun advance_7 () Bool (or issue_7 sent_7 signer_7 compute_7 pair_7 release_7 delivery_7 admit_7))
(define-fun stale2_7 () Bool (or stale_7 (= e_7 #x0a)))
(define-fun cancelled2_7 () Bool (or cancelled_7 (and (= e_7 #x09) (not (has p_7 #x06)))))
; Post-release_7 timeout cannot undo a release_7 or its charge. A transfer can remain late.
(define-fun after_7 () Word (ite (and rollback (= e_7 #x0c)) #x00 (ite advance_7 e_7 p_7)))
(define-fun newSource_7 () Bool (or src_7 (and signer_7 origin_7)))
(define-fun newInput_7 () Bool (or exact_7 (and compute_7 src_7 sameHead_7 signedSomewhere_7 sameA_7 sameB_7)))
(define-fun newPair_7 () Bool (or matched_7 (and pair_7 exact_7 senderA_7 senderB_7 attestedA_7 attestedB_7 correctTagA_7 correctTagB_7
              (= (bvxor valueA_7 pad) output) (= (bvxor valueB_7 pad) output))))
(define-fun fee2_7 () Word (ite release_7 (bvadd fee_7 #x01) fee_7))
(define-fun pending2_7 () Bool (and (or pending_7 sent_7) (not settle_7) (not (and discardPending (= e_7 #x09)))))
(define-fun closed2_7 () Bool (or accounted_7 (and settle_7 trulySettled_7)))
(define-fun next_7 () Bool (inv after_7 newSource_7 newInput_7 newPair_7 fee2_7 (or got_7 delivery_7)
           (or used_7 admit_7) pending2_7 closed2_7 (or badRelease_7 (and release_7 stale_7)) (or badAdmission_7 (and admit_7 stale_7))))
(define-fun pre_7 () Bool (and assumptions_7 current_7))
(assert assumptions_7)
(assert (= p_7 after_6))
(assert (= stale_7 stale2_6))
(assert (= cancelled_7 cancelled2_6))
(assert (= src_7 newSource_6))
(assert (= exact_7 newInput_6))
(assert (= matched_7 newPair_6))
(assert (= fee_7 fee2_6))
(assert (= got_7 (or got_6 delivery_6)))
(assert (= used_7 (or used_6 admit_6)))
(assert (= pending_7 pending2_6))
(assert (= accounted_7 closed2_6))
(assert (= badRelease_7 (or badRelease_6 (and release_6 stale_6))))
(assert (= badAdmission_7 (or badAdmission_6 (and admit_6 stale_6))))
(declare-const p_8 Word)
(declare-const cancelled_8 Bool)
(declare-const stale_8 Bool)
(declare-const src_8 Bool)
(declare-const exact_8 Bool)
(declare-const matched_8 Bool)
(declare-const fee_8 Word)
(declare-const got_8 Bool)
(declare-const used_8 Bool)
(declare-const pending_8 Bool)
(declare-const accounted_8 Bool)
(declare-const badRelease_8 Bool)
(declare-const badAdmission_8 Bool)
; 01..08 phase changes, 09 cancellation/timeout, 0a revoke/expire,
; 0b verified settlement, 0c crash-restart, everything else stutters.
(declare-const e_8 Word)
(declare-const tls_8 Bool)
(declare-const requestOK_8 Bool)
(declare-const endpoint_8 Bool)
(declare-const replyOK_8 Bool)
(declare-const missing_8 Bool)
(declare-const challengeOK_8 Bool)
(declare-const anchored_8 Bool)
; An immutable certified session tuple is represented by its canonical name.

(declare-const presented_8 (_ BitVec 128))
(declare-const logged_8 (_ BitVec 128))
(declare-const authenticatedAttempt_8 Bool)
(define-fun sameHead_8 () Bool (= presented_8 header))
(declare-const validSignature_8 Bool)
(declare-const openA_8 Bool)
(declare-const openB_8 Bool)
(declare-const sameA_8 Bool)
(declare-const sameB_8 Bool)
(declare-const senderA_8 Bool)
(declare-const senderB_8 Bool)
(declare-const attestedA_8 Bool)
(declare-const attestedB_8 Bool)
(declare-const correctTagA_8 Bool)
(declare-const correctTagB_8 Bool)
(declare-const valueA_8 Word)
(declare-const valueB_8 Word)



(declare-const consumeReceipt_8 Bool)
(declare-const releaseTicket_8 Bool)
(declare-const validSettlement_8 Bool)
(declare-const trulySettled_8 Bool)
; Boolean constants below enable omission tests only in the proof harness.












(define-fun normal_8 () Bool (not (or skipOrigin skipHead skipOpen skipSecond skipEqual skipTag skipFreshRelease skipFreshAdmission discardPending earlyPad repeatRelease rollback)))
; Bad-event complements, not claims that a deployed backend satisfies them.
; A verified signature authenticates some issued header, not its relevance to this session.
(declare-const signedSomewhere_8 Bool)
(define-fun assumptions_8 () Bool
  (and (=> validSignature_8 signedSomewhere_8)
       (=> (and sameHead_8 openA_8) sameA_8) (=> (and sameHead_8 openB_8) sameB_8)
       (=> validSettlement_8 trulySettled_8)
       (=> (and (not maliciousA) senderA_8) (and attestedA_8 correctTagA_8 (= valueA_8 (bvxor output pad))))
       (=> (and maliciousA senderB_8) (and attestedB_8 correctTagB_8 (= valueB_8 (bvxor output pad))))))
(define-fun current_8 () Bool (inv p_8 src_8 exact_8 matched_8 fee_8 got_8 used_8 pending_8 accounted_8 badRelease_8 badAdmission_8))
(define-fun move_8 ((stage Word)) Bool (and (not cancelled_8) (= e_8 stage) (= stage (bvadd p_8 #x01))))
(define-fun origin_8 () Bool (and endpoint_8 requestOK_8 challengeOK_8 (= logged_8 header)
  (or (and missing_8 authenticatedAttempt_8 (not replyOK_8))
      (and (not missing_8) tls_8 replyOK_8))))
(define-fun issue_8 () Bool (and (move_8 #x01) (not stale_8)))
(define-fun sent_8 () Bool (and (move_8 #x02) (not stale_8)))
(define-fun signer_8 () Bool (and (move_8 #x03) (or origin_8 skipOrigin)))
(define-fun compute_8 () Bool (and (move_8 #x04) validSignature_8 anchored_8 (or sameHead_8 skipHead) (or (and openA_8 openB_8) skipOpen)))
(define-fun pair_8 () Bool (and (move_8 #x05) senderA_8 attestedA_8 (or (and senderB_8 attestedB_8) skipSecond)
         (or (= valueA_8 valueB_8) skipEqual) (or (and correctTagA_8 correctTagB_8) skipTag)))
(define-fun release_8 () Bool (and (or (move_8 #x06) (and repeatRelease (= p_8 #x06) (= e_8 #x06))) (or (not stale_8) skipFreshRelease)))
(define-fun delivery_8 () Bool (or (and (move_8 #x07) releaseTicket_8) (and earlyPad (= p_8 #x04) (= e_8 #x07))))
(define-fun admit_8 () Bool (and (move_8 #x08) (or (not stale_8) skipFreshAdmission) consumeReceipt_8))
(define-fun settle_8 () Bool (and (= e_8 #x0b) (has p_8 #x02) validSettlement_8))
(define-fun advance_8 () Bool (or issue_8 sent_8 signer_8 compute_8 pair_8 release_8 delivery_8 admit_8))
(define-fun stale2_8 () Bool (or stale_8 (= e_8 #x0a)))
(define-fun cancelled2_8 () Bool (or cancelled_8 (and (= e_8 #x09) (not (has p_8 #x06)))))
; Post-release_8 timeout cannot undo a release_8 or its charge. A transfer can remain late.
(define-fun after_8 () Word (ite (and rollback (= e_8 #x0c)) #x00 (ite advance_8 e_8 p_8)))
(define-fun newSource_8 () Bool (or src_8 (and signer_8 origin_8)))
(define-fun newInput_8 () Bool (or exact_8 (and compute_8 src_8 sameHead_8 signedSomewhere_8 sameA_8 sameB_8)))
(define-fun newPair_8 () Bool (or matched_8 (and pair_8 exact_8 senderA_8 senderB_8 attestedA_8 attestedB_8 correctTagA_8 correctTagB_8
              (= (bvxor valueA_8 pad) output) (= (bvxor valueB_8 pad) output))))
(define-fun fee2_8 () Word (ite release_8 (bvadd fee_8 #x01) fee_8))
(define-fun pending2_8 () Bool (and (or pending_8 sent_8) (not settle_8) (not (and discardPending (= e_8 #x09)))))
(define-fun closed2_8 () Bool (or accounted_8 (and settle_8 trulySettled_8)))
(define-fun next_8 () Bool (inv after_8 newSource_8 newInput_8 newPair_8 fee2_8 (or got_8 delivery_8)
           (or used_8 admit_8) pending2_8 closed2_8 (or badRelease_8 (and release_8 stale_8)) (or badAdmission_8 (and admit_8 stale_8))))
(define-fun pre_8 () Bool (and assumptions_8 current_8))
(assert assumptions_8)
(assert (= p_8 after_7))
(assert (= stale_8 stale2_7))
(assert (= cancelled_8 cancelled2_7))
(assert (= src_8 newSource_7))
(assert (= exact_8 newInput_7))
(assert (= matched_8 newPair_7))
(assert (= fee_8 fee2_7))
(assert (= got_8 (or got_7 delivery_7)))
(assert (= used_8 (or used_7 admit_7)))
(assert (= pending_8 pending2_7))
(assert (= accounted_8 closed2_7))
(assert (= badRelease_8 (or badRelease_7 (and release_7 stale_7))))
(assert (= badAdmission_8 (or badAdmission_7 (and admit_7 stale_7))))
(declare-const p_9 Word)
(declare-const cancelled_9 Bool)
(declare-const stale_9 Bool)
(declare-const src_9 Bool)
(declare-const exact_9 Bool)
(declare-const matched_9 Bool)
(declare-const fee_9 Word)
(declare-const got_9 Bool)
(declare-const used_9 Bool)
(declare-const pending_9 Bool)
(declare-const accounted_9 Bool)
(declare-const badRelease_9 Bool)
(declare-const badAdmission_9 Bool)
; 01..08 phase changes, 09 cancellation/timeout, 0a revoke/expire,
; 0b verified settlement, 0c crash-restart, everything else stutters.
(declare-const e_9 Word)
(declare-const tls_9 Bool)
(declare-const requestOK_9 Bool)
(declare-const endpoint_9 Bool)
(declare-const replyOK_9 Bool)
(declare-const missing_9 Bool)
(declare-const challengeOK_9 Bool)
(declare-const anchored_9 Bool)
; An immutable certified session tuple is represented by its canonical name.

(declare-const presented_9 (_ BitVec 128))
(declare-const logged_9 (_ BitVec 128))
(declare-const authenticatedAttempt_9 Bool)
(define-fun sameHead_9 () Bool (= presented_9 header))
(declare-const validSignature_9 Bool)
(declare-const openA_9 Bool)
(declare-const openB_9 Bool)
(declare-const sameA_9 Bool)
(declare-const sameB_9 Bool)
(declare-const senderA_9 Bool)
(declare-const senderB_9 Bool)
(declare-const attestedA_9 Bool)
(declare-const attestedB_9 Bool)
(declare-const correctTagA_9 Bool)
(declare-const correctTagB_9 Bool)
(declare-const valueA_9 Word)
(declare-const valueB_9 Word)



(declare-const consumeReceipt_9 Bool)
(declare-const releaseTicket_9 Bool)
(declare-const validSettlement_9 Bool)
(declare-const trulySettled_9 Bool)
; Boolean constants below enable omission tests only in the proof harness.












(define-fun normal_9 () Bool (not (or skipOrigin skipHead skipOpen skipSecond skipEqual skipTag skipFreshRelease skipFreshAdmission discardPending earlyPad repeatRelease rollback)))
; Bad-event complements, not claims that a deployed backend satisfies them.
; A verified signature authenticates some issued header, not its relevance to this session.
(declare-const signedSomewhere_9 Bool)
(define-fun assumptions_9 () Bool
  (and (=> validSignature_9 signedSomewhere_9)
       (=> (and sameHead_9 openA_9) sameA_9) (=> (and sameHead_9 openB_9) sameB_9)
       (=> validSettlement_9 trulySettled_9)
       (=> (and (not maliciousA) senderA_9) (and attestedA_9 correctTagA_9 (= valueA_9 (bvxor output pad))))
       (=> (and maliciousA senderB_9) (and attestedB_9 correctTagB_9 (= valueB_9 (bvxor output pad))))))
(define-fun current_9 () Bool (inv p_9 src_9 exact_9 matched_9 fee_9 got_9 used_9 pending_9 accounted_9 badRelease_9 badAdmission_9))
(define-fun move_9 ((stage Word)) Bool (and (not cancelled_9) (= e_9 stage) (= stage (bvadd p_9 #x01))))
(define-fun origin_9 () Bool (and endpoint_9 requestOK_9 challengeOK_9 (= logged_9 header)
  (or (and missing_9 authenticatedAttempt_9 (not replyOK_9))
      (and (not missing_9) tls_9 replyOK_9))))
(define-fun issue_9 () Bool (and (move_9 #x01) (not stale_9)))
(define-fun sent_9 () Bool (and (move_9 #x02) (not stale_9)))
(define-fun signer_9 () Bool (and (move_9 #x03) (or origin_9 skipOrigin)))
(define-fun compute_9 () Bool (and (move_9 #x04) validSignature_9 anchored_9 (or sameHead_9 skipHead) (or (and openA_9 openB_9) skipOpen)))
(define-fun pair_9 () Bool (and (move_9 #x05) senderA_9 attestedA_9 (or (and senderB_9 attestedB_9) skipSecond)
         (or (= valueA_9 valueB_9) skipEqual) (or (and correctTagA_9 correctTagB_9) skipTag)))
(define-fun release_9 () Bool (and (or (move_9 #x06) (and repeatRelease (= p_9 #x06) (= e_9 #x06))) (or (not stale_9) skipFreshRelease)))
(define-fun delivery_9 () Bool (or (and (move_9 #x07) releaseTicket_9) (and earlyPad (= p_9 #x04) (= e_9 #x07))))
(define-fun admit_9 () Bool (and (move_9 #x08) (or (not stale_9) skipFreshAdmission) consumeReceipt_9))
(define-fun settle_9 () Bool (and (= e_9 #x0b) (has p_9 #x02) validSettlement_9))
(define-fun advance_9 () Bool (or issue_9 sent_9 signer_9 compute_9 pair_9 release_9 delivery_9 admit_9))
(define-fun stale2_9 () Bool (or stale_9 (= e_9 #x0a)))
(define-fun cancelled2_9 () Bool (or cancelled_9 (and (= e_9 #x09) (not (has p_9 #x06)))))
; Post-release_9 timeout cannot undo a release_9 or its charge. A transfer can remain late.
(define-fun after_9 () Word (ite (and rollback (= e_9 #x0c)) #x00 (ite advance_9 e_9 p_9)))
(define-fun newSource_9 () Bool (or src_9 (and signer_9 origin_9)))
(define-fun newInput_9 () Bool (or exact_9 (and compute_9 src_9 sameHead_9 signedSomewhere_9 sameA_9 sameB_9)))
(define-fun newPair_9 () Bool (or matched_9 (and pair_9 exact_9 senderA_9 senderB_9 attestedA_9 attestedB_9 correctTagA_9 correctTagB_9
              (= (bvxor valueA_9 pad) output) (= (bvxor valueB_9 pad) output))))
(define-fun fee2_9 () Word (ite release_9 (bvadd fee_9 #x01) fee_9))
(define-fun pending2_9 () Bool (and (or pending_9 sent_9) (not settle_9) (not (and discardPending (= e_9 #x09)))))
(define-fun closed2_9 () Bool (or accounted_9 (and settle_9 trulySettled_9)))
(define-fun next_9 () Bool (inv after_9 newSource_9 newInput_9 newPair_9 fee2_9 (or got_9 delivery_9)
           (or used_9 admit_9) pending2_9 closed2_9 (or badRelease_9 (and release_9 stale_9)) (or badAdmission_9 (and admit_9 stale_9))))
(define-fun pre_9 () Bool (and assumptions_9 current_9))
(assert assumptions_9)
(assert (= p_9 after_8))
(assert (= stale_9 stale2_8))
(assert (= cancelled_9 cancelled2_8))
(assert (= src_9 newSource_8))
(assert (= exact_9 newInput_8))
(assert (= matched_9 newPair_8))
(assert (= fee_9 fee2_8))
(assert (= got_9 (or got_8 delivery_8)))
(assert (= used_9 (or used_8 admit_8)))
(assert (= pending_9 pending2_8))
(assert (= accounted_9 closed2_8))
(assert (= badRelease_9 (or badRelease_8 (and release_8 stale_8))))
(assert (= badAdmission_9 (or badAdmission_8 (and admit_8 stale_8))))
(declare-const p_10 Word)
(declare-const cancelled_10 Bool)
(declare-const stale_10 Bool)
(declare-const src_10 Bool)
(declare-const exact_10 Bool)
(declare-const matched_10 Bool)
(declare-const fee_10 Word)
(declare-const got_10 Bool)
(declare-const used_10 Bool)
(declare-const pending_10 Bool)
(declare-const accounted_10 Bool)
(declare-const badRelease_10 Bool)
(declare-const badAdmission_10 Bool)
; 01..08 phase changes, 09 cancellation/timeout, 0a revoke/expire,
; 0b verified settlement, 0c crash-restart, everything else stutters.
(declare-const e_10 Word)
(declare-const tls_10 Bool)
(declare-const requestOK_10 Bool)
(declare-const endpoint_10 Bool)
(declare-const replyOK_10 Bool)
(declare-const missing_10 Bool)
(declare-const challengeOK_10 Bool)
(declare-const anchored_10 Bool)
; An immutable certified session tuple is represented by its canonical name.

(declare-const presented_10 (_ BitVec 128))
(declare-const logged_10 (_ BitVec 128))
(declare-const authenticatedAttempt_10 Bool)
(define-fun sameHead_10 () Bool (= presented_10 header))
(declare-const validSignature_10 Bool)
(declare-const openA_10 Bool)
(declare-const openB_10 Bool)
(declare-const sameA_10 Bool)
(declare-const sameB_10 Bool)
(declare-const senderA_10 Bool)
(declare-const senderB_10 Bool)
(declare-const attestedA_10 Bool)
(declare-const attestedB_10 Bool)
(declare-const correctTagA_10 Bool)
(declare-const correctTagB_10 Bool)
(declare-const valueA_10 Word)
(declare-const valueB_10 Word)



(declare-const consumeReceipt_10 Bool)
(declare-const releaseTicket_10 Bool)
(declare-const validSettlement_10 Bool)
(declare-const trulySettled_10 Bool)
; Boolean constants below enable omission tests only in the proof harness.












(define-fun normal_10 () Bool (not (or skipOrigin skipHead skipOpen skipSecond skipEqual skipTag skipFreshRelease skipFreshAdmission discardPending earlyPad repeatRelease rollback)))
; Bad-event complements, not claims that a deployed backend satisfies them.
; A verified signature authenticates some issued header, not its relevance to this session.
(declare-const signedSomewhere_10 Bool)
(define-fun assumptions_10 () Bool
  (and (=> validSignature_10 signedSomewhere_10)
       (=> (and sameHead_10 openA_10) sameA_10) (=> (and sameHead_10 openB_10) sameB_10)
       (=> validSettlement_10 trulySettled_10)
       (=> (and (not maliciousA) senderA_10) (and attestedA_10 correctTagA_10 (= valueA_10 (bvxor output pad))))
       (=> (and maliciousA senderB_10) (and attestedB_10 correctTagB_10 (= valueB_10 (bvxor output pad))))))
(define-fun current_10 () Bool (inv p_10 src_10 exact_10 matched_10 fee_10 got_10 used_10 pending_10 accounted_10 badRelease_10 badAdmission_10))
(define-fun move_10 ((stage Word)) Bool (and (not cancelled_10) (= e_10 stage) (= stage (bvadd p_10 #x01))))
(define-fun origin_10 () Bool (and endpoint_10 requestOK_10 challengeOK_10 (= logged_10 header)
  (or (and missing_10 authenticatedAttempt_10 (not replyOK_10))
      (and (not missing_10) tls_10 replyOK_10))))
(define-fun issue_10 () Bool (and (move_10 #x01) (not stale_10)))
(define-fun sent_10 () Bool (and (move_10 #x02) (not stale_10)))
(define-fun signer_10 () Bool (and (move_10 #x03) (or origin_10 skipOrigin)))
(define-fun compute_10 () Bool (and (move_10 #x04) validSignature_10 anchored_10 (or sameHead_10 skipHead) (or (and openA_10 openB_10) skipOpen)))
(define-fun pair_10 () Bool (and (move_10 #x05) senderA_10 attestedA_10 (or (and senderB_10 attestedB_10) skipSecond)
         (or (= valueA_10 valueB_10) skipEqual) (or (and correctTagA_10 correctTagB_10) skipTag)))
(define-fun release_10 () Bool (and (or (move_10 #x06) (and repeatRelease (= p_10 #x06) (= e_10 #x06))) (or (not stale_10) skipFreshRelease)))
(define-fun delivery_10 () Bool (or (and (move_10 #x07) releaseTicket_10) (and earlyPad (= p_10 #x04) (= e_10 #x07))))
(define-fun admit_10 () Bool (and (move_10 #x08) (or (not stale_10) skipFreshAdmission) consumeReceipt_10))
(define-fun settle_10 () Bool (and (= e_10 #x0b) (has p_10 #x02) validSettlement_10))
(define-fun advance_10 () Bool (or issue_10 sent_10 signer_10 compute_10 pair_10 release_10 delivery_10 admit_10))
(define-fun stale2_10 () Bool (or stale_10 (= e_10 #x0a)))
(define-fun cancelled2_10 () Bool (or cancelled_10 (and (= e_10 #x09) (not (has p_10 #x06)))))
; Post-release_10 timeout cannot undo a release_10 or its charge. A transfer can remain late.
(define-fun after_10 () Word (ite (and rollback (= e_10 #x0c)) #x00 (ite advance_10 e_10 p_10)))
(define-fun newSource_10 () Bool (or src_10 (and signer_10 origin_10)))
(define-fun newInput_10 () Bool (or exact_10 (and compute_10 src_10 sameHead_10 signedSomewhere_10 sameA_10 sameB_10)))
(define-fun newPair_10 () Bool (or matched_10 (and pair_10 exact_10 senderA_10 senderB_10 attestedA_10 attestedB_10 correctTagA_10 correctTagB_10
              (= (bvxor valueA_10 pad) output) (= (bvxor valueB_10 pad) output))))
(define-fun fee2_10 () Word (ite release_10 (bvadd fee_10 #x01) fee_10))
(define-fun pending2_10 () Bool (and (or pending_10 sent_10) (not settle_10) (not (and discardPending (= e_10 #x09)))))
(define-fun closed2_10 () Bool (or accounted_10 (and settle_10 trulySettled_10)))
(define-fun next_10 () Bool (inv after_10 newSource_10 newInput_10 newPair_10 fee2_10 (or got_10 delivery_10)
           (or used_10 admit_10) pending2_10 closed2_10 (or badRelease_10 (and release_10 stale_10)) (or badAdmission_10 (and admit_10 stale_10))))
(define-fun pre_10 () Bool (and assumptions_10 current_10))
(assert assumptions_10)
(assert (= p_10 after_9))
(assert (= stale_10 stale2_9))
(assert (= cancelled_10 cancelled2_9))
(assert (= src_10 newSource_9))
(assert (= exact_10 newInput_9))
(assert (= matched_10 newPair_9))
(assert (= fee_10 fee2_9))
(assert (= got_10 (or got_9 delivery_9)))
(assert (= used_10 (or used_9 admit_9)))
(assert (= pending_10 pending2_9))
(assert (= accounted_10 closed2_9))
(assert (= badRelease_10 (or badRelease_9 (and release_9 stale_9))))
(assert (= badAdmission_10 (or badAdmission_9 (and admit_9 stale_9))))
(declare-const p_11 Word)
(declare-const cancelled_11 Bool)
(declare-const stale_11 Bool)
(declare-const src_11 Bool)
(declare-const exact_11 Bool)
(declare-const matched_11 Bool)
(declare-const fee_11 Word)
(declare-const got_11 Bool)
(declare-const used_11 Bool)
(declare-const pending_11 Bool)
(declare-const accounted_11 Bool)
(declare-const badRelease_11 Bool)
(declare-const badAdmission_11 Bool)
; 01..08 phase changes, 09 cancellation/timeout, 0a revoke/expire,
; 0b verified settlement, 0c crash-restart, everything else stutters.
(declare-const e_11 Word)
(declare-const tls_11 Bool)
(declare-const requestOK_11 Bool)
(declare-const endpoint_11 Bool)
(declare-const replyOK_11 Bool)
(declare-const missing_11 Bool)
(declare-const challengeOK_11 Bool)
(declare-const anchored_11 Bool)
; An immutable certified session tuple is represented by its canonical name.

(declare-const presented_11 (_ BitVec 128))
(declare-const logged_11 (_ BitVec 128))
(declare-const authenticatedAttempt_11 Bool)
(define-fun sameHead_11 () Bool (= presented_11 header))
(declare-const validSignature_11 Bool)
(declare-const openA_11 Bool)
(declare-const openB_11 Bool)
(declare-const sameA_11 Bool)
(declare-const sameB_11 Bool)
(declare-const senderA_11 Bool)
(declare-const senderB_11 Bool)
(declare-const attestedA_11 Bool)
(declare-const attestedB_11 Bool)
(declare-const correctTagA_11 Bool)
(declare-const correctTagB_11 Bool)
(declare-const valueA_11 Word)
(declare-const valueB_11 Word)



(declare-const consumeReceipt_11 Bool)
(declare-const releaseTicket_11 Bool)
(declare-const validSettlement_11 Bool)
(declare-const trulySettled_11 Bool)
; Boolean constants below enable omission tests only in the proof harness.












(define-fun normal_11 () Bool (not (or skipOrigin skipHead skipOpen skipSecond skipEqual skipTag skipFreshRelease skipFreshAdmission discardPending earlyPad repeatRelease rollback)))
; Bad-event complements, not claims that a deployed backend satisfies them.
; A verified signature authenticates some issued header, not its relevance to this session.
(declare-const signedSomewhere_11 Bool)
(define-fun assumptions_11 () Bool
  (and (=> validSignature_11 signedSomewhere_11)
       (=> (and sameHead_11 openA_11) sameA_11) (=> (and sameHead_11 openB_11) sameB_11)
       (=> validSettlement_11 trulySettled_11)
       (=> (and (not maliciousA) senderA_11) (and attestedA_11 correctTagA_11 (= valueA_11 (bvxor output pad))))
       (=> (and maliciousA senderB_11) (and attestedB_11 correctTagB_11 (= valueB_11 (bvxor output pad))))))
(define-fun current_11 () Bool (inv p_11 src_11 exact_11 matched_11 fee_11 got_11 used_11 pending_11 accounted_11 badRelease_11 badAdmission_11))
(define-fun move_11 ((stage Word)) Bool (and (not cancelled_11) (= e_11 stage) (= stage (bvadd p_11 #x01))))
(define-fun origin_11 () Bool (and endpoint_11 requestOK_11 challengeOK_11 (= logged_11 header)
  (or (and missing_11 authenticatedAttempt_11 (not replyOK_11))
      (and (not missing_11) tls_11 replyOK_11))))
(define-fun issue_11 () Bool (and (move_11 #x01) (not stale_11)))
(define-fun sent_11 () Bool (and (move_11 #x02) (not stale_11)))
(define-fun signer_11 () Bool (and (move_11 #x03) (or origin_11 skipOrigin)))
(define-fun compute_11 () Bool (and (move_11 #x04) validSignature_11 anchored_11 (or sameHead_11 skipHead) (or (and openA_11 openB_11) skipOpen)))
(define-fun pair_11 () Bool (and (move_11 #x05) senderA_11 attestedA_11 (or (and senderB_11 attestedB_11) skipSecond)
         (or (= valueA_11 valueB_11) skipEqual) (or (and correctTagA_11 correctTagB_11) skipTag)))
(define-fun release_11 () Bool (and (or (move_11 #x06) (and repeatRelease (= p_11 #x06) (= e_11 #x06))) (or (not stale_11) skipFreshRelease)))
(define-fun delivery_11 () Bool (or (and (move_11 #x07) releaseTicket_11) (and earlyPad (= p_11 #x04) (= e_11 #x07))))
(define-fun admit_11 () Bool (and (move_11 #x08) (or (not stale_11) skipFreshAdmission) consumeReceipt_11))
(define-fun settle_11 () Bool (and (= e_11 #x0b) (has p_11 #x02) validSettlement_11))
(define-fun advance_11 () Bool (or issue_11 sent_11 signer_11 compute_11 pair_11 release_11 delivery_11 admit_11))
(define-fun stale2_11 () Bool (or stale_11 (= e_11 #x0a)))
(define-fun cancelled2_11 () Bool (or cancelled_11 (and (= e_11 #x09) (not (has p_11 #x06)))))
; Post-release_11 timeout cannot undo a release_11 or its charge. A transfer can remain late.
(define-fun after_11 () Word (ite (and rollback (= e_11 #x0c)) #x00 (ite advance_11 e_11 p_11)))
(define-fun newSource_11 () Bool (or src_11 (and signer_11 origin_11)))
(define-fun newInput_11 () Bool (or exact_11 (and compute_11 src_11 sameHead_11 signedSomewhere_11 sameA_11 sameB_11)))
(define-fun newPair_11 () Bool (or matched_11 (and pair_11 exact_11 senderA_11 senderB_11 attestedA_11 attestedB_11 correctTagA_11 correctTagB_11
              (= (bvxor valueA_11 pad) output) (= (bvxor valueB_11 pad) output))))
(define-fun fee2_11 () Word (ite release_11 (bvadd fee_11 #x01) fee_11))
(define-fun pending2_11 () Bool (and (or pending_11 sent_11) (not settle_11) (not (and discardPending (= e_11 #x09)))))
(define-fun closed2_11 () Bool (or accounted_11 (and settle_11 trulySettled_11)))
(define-fun next_11 () Bool (inv after_11 newSource_11 newInput_11 newPair_11 fee2_11 (or got_11 delivery_11)
           (or used_11 admit_11) pending2_11 closed2_11 (or badRelease_11 (and release_11 stale_11)) (or badAdmission_11 (and admit_11 stale_11))))
(define-fun pre_11 () Bool (and assumptions_11 current_11))
(assert assumptions_11)
(assert (= p_11 after_10))
(assert (= stale_11 stale2_10))
(assert (= cancelled_11 cancelled2_10))
(assert (= src_11 newSource_10))
(assert (= exact_11 newInput_10))
(assert (= matched_11 newPair_10))
(assert (= fee_11 fee2_10))
(assert (= got_11 (or got_10 delivery_10)))
(assert (= used_11 (or used_10 admit_10)))
(assert (= pending_11 pending2_10))
(assert (= accounted_11 closed2_10))
(assert (= badRelease_11 (or badRelease_10 (and release_10 stale_10))))
(assert (= badAdmission_11 (or badAdmission_10 (and admit_10 stale_10))))
; CHECK real_reachable sat
(push 1)
(assert normal_0)
(assert (and (= e_0 #x01) (= e_1 #x02) (= e_2 #x03) (= e_3 #x04) (= e_4 #x05) (= e_5 #x06) (= e_6 #x07) (= e_7 #x08) (not missing_2) used_8 next_7))
(check-sat)
(pop 1)
; CHECK signed_absence_reachable sat
(push 1)
(assert normal_0)
(assert (and (= e_0 #x01) (= e_1 #x02) (= e_2 #x03) (= e_3 #x04) (= e_4 #x05) (= e_5 #x06) (= e_6 #x07) (= e_7 #x08) missing_2 authenticatedAttempt_2 used_8 pending_8))
(check-sat)
(pop 1)
; CHECK no_unbound_accept unsat
(push 1)
(assert normal_0)
(assert (and used_11 (not (and src_11 exact_11 matched_11 (= fee_11 #x01) got_11))))
(check-sat)
(pop 1)
; CHECK no_bad_invariant unsat
(push 1)
(assert normal_0)
(assert (not (and next_0 next_1 next_2 next_3 next_4 next_5 next_6 next_7 next_8 next_9 next_10 next_11)))
(check-sat)
(pop 1)
; CHECK freeze_before_release unsat
(push 1)
(assert normal_0)
(assert (and (= e_0 #x01) (= e_1 #x02) (= e_2 #x03) (= e_3 #x04) (= e_4 #x05) (= e_5 #x0a) (= e_6 #x06) (= e_7 #x07) (= e_8 #x08) got_11))
(check-sat)
(pop 1)
; CHECK freeze_after_charge sat
(push 1)
(assert normal_0)
(assert (and (= e_0 #x01) (= e_1 #x02) (= e_2 #x03) (= e_3 #x04) (= e_4 #x05) (= e_5 #x06) (= e_6 #x0a) (= e_7 #x07) (= e_8 #x08) got_9 (not used_9) pending_9 (= fee_9 #x01)))
(check-sat)
(pop 1)
; CHECK cancel_at_compute sat
(push 1)
(assert normal_0)
(assert (and (= e_0 #x01) (= e_1 #x02) (= e_2 #x03) (= e_3 #x04) (= e_4 #x09) (= e_5 #x05) (= e_6 #x06) (= e_7 #x07) (= e_8 #x08) exact_9 pending_9 (not got_9) cancelled_9))
(check-sat)
(pop 1)
; CHECK settled_after_cancel sat
(push 1)
(assert normal_0)
(assert (and (= e_0 #x01) (= e_1 #x02) (= e_2 #x09) (= e_3 #x0b) cancelled_4 accounted_4 (not pending_4)))
(check-sat)
(pop 1)
; CHECK lost_delivery_restart sat
(push 1)
(assert normal_0)
(assert (and (= e_0 #x01) (= e_1 #x02) (= e_2 #x03) (= e_3 #x04) (= e_4 #x05) (= e_5 #x06) (= e_6 #x09) (= e_7 #x0c) (= e_8 #x06) (= fee_9 #x01) pending_9 (not got_9)))
(check-sat)
(pop 1)
; CHECK active_wrong_input unsat
(push 1)
(assert normal_0)
(assert (and (= e_0 #x01) (= e_1 #x02) (= e_2 #x03) (= e_3 #x04) (= e_4 #x05) (= e_5 #x06) (= e_6 #x07) (= e_7 #x08) (not sameA_3) used_8))
(check-sat)
(pop 1)
; CHECK mixed_context unsat
(push 1)
(assert normal_0)
(assert (and (= e_0 #x01) (= e_1 #x02) (= e_2 #x03) (= e_3 #x04) (= e_4 #x05) (= e_5 #x06) (= e_6 #x07) (= e_7 #x08) (distinct logged_2 header) used_8))
(check-sat)
(pop 1)
; CHECK delivery_decision_order unsat
(push 1)
(assert normal_0)
(assert (and used_11 (not (or release_0 release_1 release_2 release_3 release_4 release_5 release_6 release_7 release_8 release_9 release_10))))
(check-sat)
(pop 1)
; CHECK reachable_skipOrigin sat
(push 1)
(assert (and skipOrigin (not skipHead) (not skipOpen) (not skipSecond) (not skipEqual) (not skipTag) (not skipFreshRelease) (not skipFreshAdmission) (not discardPending) (not earlyPad) (not repeatRelease) (not rollback)))
(assert (not (and next_0 next_1 next_2 next_3 next_4 next_5 next_6 next_7 next_8 next_9 next_10 next_11)))
(check-sat)
(pop 1)
; CHECK reachable_skipHead sat
(push 1)
(assert (and (not skipOrigin) skipHead (not skipOpen) (not skipSecond) (not skipEqual) (not skipTag) (not skipFreshRelease) (not skipFreshAdmission) (not discardPending) (not earlyPad) (not repeatRelease) (not rollback)))
(assert (not (and next_0 next_1 next_2 next_3 next_4 next_5 next_6 next_7 next_8 next_9 next_10 next_11)))
(check-sat)
(pop 1)
; CHECK reachable_skipOpen sat
(push 1)
(assert (and (not skipOrigin) (not skipHead) skipOpen (not skipSecond) (not skipEqual) (not skipTag) (not skipFreshRelease) (not skipFreshAdmission) (not discardPending) (not earlyPad) (not repeatRelease) (not rollback)))
(assert (not (and next_0 next_1 next_2 next_3 next_4 next_5 next_6 next_7 next_8 next_9 next_10 next_11)))
(check-sat)
(pop 1)
; CHECK reachable_skipSecond sat
(push 1)
(assert (and (not skipOrigin) (not skipHead) (not skipOpen) skipSecond (not skipEqual) (not skipTag) (not skipFreshRelease) (not skipFreshAdmission) (not discardPending) (not earlyPad) (not repeatRelease) (not rollback)))
(assert (not (and next_0 next_1 next_2 next_3 next_4 next_5 next_6 next_7 next_8 next_9 next_10 next_11)))
(check-sat)
(pop 1)
; CHECK reachable_skipEqual sat
(push 1)
(assert (and (not skipOrigin) (not skipHead) (not skipOpen) (not skipSecond) skipEqual (not skipTag) (not skipFreshRelease) (not skipFreshAdmission) (not discardPending) (not earlyPad) (not repeatRelease) (not rollback)))
(assert (not (and next_0 next_1 next_2 next_3 next_4 next_5 next_6 next_7 next_8 next_9 next_10 next_11)))
(check-sat)
(pop 1)
; CHECK reachable_skipTag sat
(push 1)
(assert (and (not skipOrigin) (not skipHead) (not skipOpen) (not skipSecond) (not skipEqual) skipTag (not skipFreshRelease) (not skipFreshAdmission) (not discardPending) (not earlyPad) (not repeatRelease) (not rollback)))
(assert (not (and next_0 next_1 next_2 next_3 next_4 next_5 next_6 next_7 next_8 next_9 next_10 next_11)))
(check-sat)
(pop 1)
; CHECK reachable_skipFreshRelease sat
(push 1)
(assert (and (not skipOrigin) (not skipHead) (not skipOpen) (not skipSecond) (not skipEqual) (not skipTag) skipFreshRelease (not skipFreshAdmission) (not discardPending) (not earlyPad) (not repeatRelease) (not rollback)))
(assert (not (and next_0 next_1 next_2 next_3 next_4 next_5 next_6 next_7 next_8 next_9 next_10 next_11)))
(check-sat)
(pop 1)
; CHECK reachable_skipFreshAdmission sat
(push 1)
(assert (and (not skipOrigin) (not skipHead) (not skipOpen) (not skipSecond) (not skipEqual) (not skipTag) (not skipFreshRelease) skipFreshAdmission (not discardPending) (not earlyPad) (not repeatRelease) (not rollback)))
(assert (not (and next_0 next_1 next_2 next_3 next_4 next_5 next_6 next_7 next_8 next_9 next_10 next_11)))
(check-sat)
(pop 1)
; CHECK reachable_discardPending sat
(push 1)
(assert (and (not skipOrigin) (not skipHead) (not skipOpen) (not skipSecond) (not skipEqual) (not skipTag) (not skipFreshRelease) (not skipFreshAdmission) discardPending (not earlyPad) (not repeatRelease) (not rollback)))
(assert (not (and next_0 next_1 next_2 next_3 next_4 next_5 next_6 next_7 next_8 next_9 next_10 next_11)))
(check-sat)
(pop 1)
; CHECK reachable_earlyPad sat
(push 1)
(assert (and (not skipOrigin) (not skipHead) (not skipOpen) (not skipSecond) (not skipEqual) (not skipTag) (not skipFreshRelease) (not skipFreshAdmission) (not discardPending) earlyPad (not repeatRelease) (not rollback)))
(assert (not (and next_0 next_1 next_2 next_3 next_4 next_5 next_6 next_7 next_8 next_9 next_10 next_11)))
(check-sat)
(pop 1)
; CHECK reachable_repeatRelease sat
(push 1)
(assert (and (not skipOrigin) (not skipHead) (not skipOpen) (not skipSecond) (not skipEqual) (not skipTag) (not skipFreshRelease) (not skipFreshAdmission) (not discardPending) (not earlyPad) repeatRelease (not rollback)))
(assert (not (and next_0 next_1 next_2 next_3 next_4 next_5 next_6 next_7 next_8 next_9 next_10 next_11)))
(check-sat)
(pop 1)
; CHECK reachable_rollback sat
(push 1)
(assert (and (not skipOrigin) (not skipHead) (not skipOpen) (not skipSecond) (not skipEqual) (not skipTag) (not skipFreshRelease) (not skipFreshAdmission) (not discardPending) (not earlyPad) (not repeatRelease) rollback))
(assert (not (and next_0 next_1 next_2 next_3 next_4 next_5 next_6 next_7 next_8 next_9 next_10 next_11)))
(check-sat)
(pop 1)
