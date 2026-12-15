# G2-R61 CC01 表决记录

研究者于 2026-11-18（Asia/Shanghai）明确选择 **APPROVE**。用户原话为「APPROVE：明确批准上述 CC01 冻结合同」。唯一审批事件为 R61-CC01-APPROVE-001。

批准对象为 Profile R60-A-S128000-C4096-M4096-v1，SHA-256 为 8a9b24926932669336e5a12f6c2e6886784842904646aaf4f7a72bc4ef5f4895。原文片段 SHA-256 为 876201c79acc140c3ab06e28ec81eb511a3124e6100e82779d118f7584955a07。未来相应合格尝试采用 S≤128000、C≤4096、M 合计≤4096 字节的资格子域。旧读取接口每份最多 2 MiB 的合同仍可审计。原始字节、完整 Hex 和原有证据义务保持。

Inline-A 内容上界和规划份额分别为 260096 和 262144 字节。A 保守共存上界和规划包络分别为 652288 和 655360 字节。B—H 的 1441792 字节为候选份额，完整容量待证。全局 2 MiB 总预算继续适用。

当前登记为合同批准。代码实施、运行生效和执行权限均为 false，八类额度均为 null。CC02 归档仍需独立资格。本轮源码修改、Native、Job、Child、测试、采样和 ETW 计数均为零。

唯一后续申请为冻结驱动中 admit、validate_limits、controller、main 四函数的最小修复与静态验收，范围含至多一个纯头部容量计算 Helper。申请等待独立授权。[四函数实施合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r61/R61_CC01_FOUR_FUNCTION_IMPLEMENTATION_CONTRACT.json)

## 审批时展示的冻结原文

R60 的原始对象保留当时的待批准字段。研究者表决登记于 R61 决定记录。

```json
{
      "id": "CC01",
      "active": true,
      "type": "INPUT_DOMAIN_CHANGE_APPROVAL_REQUIRED",
      "requested_approval": "仅批准versioned资格输入profile和A逻辑份额；不批准新Codec/新归档主体、八类执行额度、源码修改或运行。",
      "profile": {
        "profile_id": "R60-A-S128000-C4096-M4096-v1",
        "raw_pair_max_bytes": 128000,
        "context_C_max_bytes": 4096,
        "archive_manifest_and_refs_max_bytes": 4096,
        "inline_A_upper": 260096,
        "proposed_inline_A_slice": 262144,
        "retained_including_original_inputs_upper": 520192,
        "one_extra_full_archive_temp_copy_upper": 132096,
        "worst_logical_coexistence_upper": 652288,
        "new_cumulative_writes_upper": 524288,
        "proposed_A_package_envelope": 655360,
        "other_Producer_reserve_proposal": 1441792
      },
      "current_profile_is_approved": false,
      "exact_scope_after_approval": "仅受此profile的单次资格子域；原genericReader2MiB能力不改写成全域losslesscapacity通过",
      "excluded_from_candidate_certificate": [
        "p+a>128000, includingunchangedsemanticJSONwithlargewhitespace/BOM/inputencodingbytes",
        "empty-hex fullcontextC>4096, includinglongimage/versioncontext",
        "fullarchive/reference metadataM>4096; nofieldtruncationallowed"
      ],
      "raw_coverage_rule": "withinprofile allbytesarepreservedincludinginvalidJSON/invalidPolicy inputs, whenqualifiedrawcapturecommits; out-of-profileinputs remainoutsidecandidatecertificate and mustnotbeclaimed fullyrecovered",
      "budget_rule": "Apackage655360 iscandidate logicalcontent reservation inside2097152. Other1441792mustcoverB-H underseparateproof. Existingandnewraw/storage/temp objects not treatedasfree.",
      "unchanged": [
        "p/a are exactoriginalbytes",
        "original_policy_hex/original_approval_hex fullfieldsemantics",
        "allotherP37/identity/nonce/source/policy/unknownfields",
        "2MiB/32MiB/10000/20-25-30/90-115-120",
        "all8approvedlimitsnull andnoexecutiongrant"
      ],
      "profile_core": {
        "profile_id": "R60-A-S128000-C4096-M4096-v1",
        "producer_schema": "SOURCE_AND_PLATFORM_LOCK-full-inline-hex-v1",
        "raw_length_measure": "exact bytes includingBOM/trailingwhitespace",
        "raw_pair_max_bytes": 128000,
        "empty_hex_context_max_bytes": 4096,
        "full_archive_manifest_refs_max_bytes": 4096,
        "inline_A_slice_proposal": 262144,
        "A_package_envelope_proposal": 655360,
        "global_evidence_bytes_unchanged": 2097152,
        "extra_archive_temp_copy_max": 1,
        "normalization_or_truncation_allowed": false,
        "qualification_scope": "explicitly approved subdomain only; current genericread-domain remainsunchanged untilapproval",
        "metadata_scope": "aggregate all per-attempt archive-authority/manifest/ref/commit/handoff content, not4096 perrecord",
        "temporary_copy_scope": "atmostoneadditionalfullarchive-data-plus-aggregate-metadata contentcopy; eachcopycharged"
      },
      "profile_core_SHA256": "8a9b24926932669336e5a12f6c2e6886784842904646aaf4f7a72bc4ef5f4895",
      "metadata_scope": "aggregate all per-attempt archive-authority/manifest/ref/commit/handoff content, not4096 perrecord"
    }
```
