# F4七十七输入与费用/观察锁

## Material Passport

DCL-R6-FO-InputBound；FO-InputBound/review-1；2026-11-17，Asia/Shanghai。STATIC_DATA＋SOURCE_BOUND_ANALYSIS。92份实际JSON已物化；模型、夹具、参考、变异函数调用0，新生成器/adapter/meter/collector/supervisor/journal机制代码0，WSL0。

**77/77 PASS_STATIC。** 13固定夹具与64个G64按冻结编号一一物化。h0/1/2、m0…20、压缩开关和10个mutant关联保存在清单中，未写入额外game业务字段。

|recipe|真实文件|bytes|SHA-256|
|---|---|---|---|
|COST1|[COST1.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/COST1.json)|3362|4937e61aefcd8522991fee5c2487d8011850795158b56b5078d392810b33488c|
|CE5_FULL|[CE5_FULL.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/CE5_FULL.json)|1530|4ce991bee823e115c8a5af093b3d8700f71d44c7e17b22c086433dff2e40fc19|
|COMP_SAME_X|[COMP_SAME_X.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/COMP_SAME_X.json)|1022|d7aa0be86141462228f5d0065e2a63cf4cf09df83dd0d498e354dabf7ec58d16|
|EMPTY_POST_INVALID|[EMPTY_POST_INVALID.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/EMPTY_POST_INVALID.json)|1079|09c32e48e66ddd274c8172b3d43d976dd4eacba446a84a1e591116d7a40e768c|
|PARTIAL_POST_INVALID|[PARTIAL_POST_INVALID.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/PARTIAL_POST_INVALID.json)|1311|82b5a1882e9f4e62e7bc76f300bf21eab700bc47cd06198877c245413cf2a41a|
|OPEN_UNKNOWN|[OPEN_UNKNOWN.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/OPEN_UNKNOWN.json)|475|a9e31deb8fe20842c9ff318ded1908d5be1838689c21ed6470d1f3aacbe8157e|
|NONUNIFORM|[NONUNIFORM.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/NONUNIFORM.json)|2371|bf99a93af30e511dc196f4f644d30204cd673acf0a0d363f4fba2410abf97089|
|REAL_QUERY_COST|[REAL_QUERY_COST.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/REAL_QUERY_COST.json)|1467|be1bb7234bd51a3d6e05b9d5fe0c0f661c31de3611b2a5f6aa681a11851b5e95|
|ZERO_INTERNAL|[ZERO_INTERNAL.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/ZERO_INTERNAL.json)|1265|b017091bf0475db9ebefe2eb9f72c6641d6663a491522040bcc9b0f68f08441c|
|PREFIX_BAD|[PREFIX_BAD.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/PREFIX_BAD.json)|1361|93659c47f6a5d40122b4f655a49b55afcb52ca91ebe61617588339c8c8b1bb30|
|VISIBLE_COST|[VISIBLE_COST.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/VISIBLE_COST.json)|3367|8e83d9844065d9bed9090ab9275ea94678be08f0bc275b06ae4b09c19e92831f|
|QUOTA_MODE|[QUOTA_MODE.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/QUOTA_MODE.json)|1920|85a000e9a0472c7eaaed4192fb170087637643a9655f9097699d8172a1694e90|
|MISSING_OBSERVATION|[MISSING_OBSERVATION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/MISSING_OBSERVATION.json)|1401|43439de5acc7b979cfbe9f57bc0b9aa57921875056eacbeb970435507cb2faf9|
|G64_00|[G64_00.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_00.json)|3359|a880f33a9be5fb68b8364467bc09cefe6f5527c595869e70085077c840bb5767|
|G64_01|[G64_01.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_01.json)|3357|4f1c4e6809bbd7745b2fcaaf495a1bfa3a5e9cf4a66d69099aa31e8d04424753|
|G64_02|[G64_02.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_02.json)|3361|9529716eb3f1e541fb2eddad918d17446563d31152f8bff06baf49b24b3cf933|
|G64_03|[G64_03.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_03.json)|3359|a1219a0edb0ab302ada44d2eb86ad34b616e247eb1cefc5f40b35215843c82ac|
|G64_04|[G64_04.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_04.json)|3360|fa6bada8899ff830de8c98712d706d59db15491e4addeedfa55ef2ee3574c0df|
|G64_05|[G64_05.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_05.json)|3358|7fd2ad35f74b05c76125994438e659d92eba74770754f42fdbe92b8ad543c623|
|G64_06|[G64_06.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_06.json)|3362|f74ac8ff1ad584ec6f4f8167780b502c7b205db516deea2001e73e385189e047|
|G64_07|[G64_07.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_07.json)|3360|8e55ffb3c641ce6b3bee1141bcfc15e00f8e5efb994dd32016a66d9a10f950d1|
|G64_08|[G64_08.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_08.json)|3360|abc7f105535c85948133d09caa248412129f7ad4909070d60cc23494fb8a0112|
|G64_09|[G64_09.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_09.json)|3358|ebdff777d7f945dc4eee3813a6ebc6b3155469a231729f2808ec5acbec0d2394|
|G64_10|[G64_10.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_10.json)|3362|fb58e2fbdba5190ff4630822c8bc0800afe84f3d308d470a8354896c61b22af2|
|G64_11|[G64_11.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_11.json)|3360|282e4a71d4cd94691351c04051b2b10b07119832d5825d7afc7754eddf07bf14|
|G64_12|[G64_12.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_12.json)|3361|1dfce4ebb2592768133d401418105f095205de69df8476b6fbc2477b2adb8ec6|
|G64_13|[G64_13.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_13.json)|3359|a388b615d839f371800597aa80d3b6855b506c82c4faa5fb209bb8797c586b35|
|G64_14|[G64_14.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_14.json)|3363|9e254fd31d3548debbd04ee5f717d268a6034a53f31d5af86293e6a9b5145a68|
|G64_15|[G64_15.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_15.json)|3361|e264b345622039c60f2bafbe91a4d7a1d6b15af8d931cfd80c565ace0009a61a|
|G64_16|[G64_16.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_16.json)|3360|161a0fa0f77070288a545d9d295aae994ced6be08234dd30ba5b3a3885c5c2ec|
|G64_17|[G64_17.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_17.json)|3359|dbd674c755022b3cf26f6dc4c6b2968317444cc391274aa39f4ebf10a03496bf|
|G64_18|[G64_18.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_18.json)|3362|fa26f576bd00a8265bcd85ee17d319b069063b030db0686811fea7269d888d97|
|G64_19|[G64_19.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_19.json)|3361|3bbbc5fc60735131b47da4e7603a71887fd3435445a8a75d58275c2db62519ca|
|G64_20|[G64_20.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_20.json)|3361|0aa05d0c750c8d7ee82c00fa048ae7d045a4862faa5d96b6e40af560622eb57d|
|G64_21|[G64_21.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_21.json)|3360|dcdf1385a590f1aa00f0643361a5d5546c02c88fefc2968332b5faa5c0e12852|
|G64_22|[G64_22.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_22.json)|3363|d212970c7f37079cdbd2197c88e9f5fd3a7be1928448e40218744c2d5cecdba7|
|G64_23|[G64_23.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_23.json)|3362|27a662efa27430192c278e032c21dca53601ecb92c6fc3b78079992016ae25ed|
|G64_24|[G64_24.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_24.json)|3361|51a9a8570b441e24dcbcde234f81c63985a821d19042bbe029ad03482e9d6b9e|
|G64_25|[G64_25.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_25.json)|3360|16dbcc2d87d511d4bb76afd31d8c4e67ed0eac75d8a6dabb27d898bd1c425a0a|
|G64_26|[G64_26.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_26.json)|3363|09f3f2c540aeb6d7a9a86ef83043afa72dc9b7f2d31cdc258089ee66b0fa58fc|
|G64_27|[G64_27.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_27.json)|3362|ec2cc8c0de3704819af6c256019dbc2aad77cadaa698d9c1f0a602d4cb81a711|
|G64_28|[G64_28.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_28.json)|3362|e99d1a0e878e5df0228308bf1406d802d2a03e06440b3ca2c3b900abacf327e2|
|G64_29|[G64_29.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_29.json)|3361|f333babfae0d6cba75b3eb29b933515edd46fed9e53ba5f980c8eb67c819e756|
|G64_30|[G64_30.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_30.json)|3364|2f87596e2fcc352f3342e2a6b1fbf0411f0a1dbdfade24f968e83ce2be57f814|
|G64_31|[G64_31.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_31.json)|3363|3b65a294cd5012fd3a7096ff0fbe301da607859813e8d4b065d6dae55122a1ad|
|G64_32|[G64_32.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_32.json)|3360|73788fc52bbec7a92e852b30f213ee23c9b4e9dc1703528b1fc40f1b803817c8|
|G64_33|[G64_33.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_33.json)|3359|1e436bbefe1d33608d51bc3d4fec34b6c4b8e65e161a50b469065eda62aa0138|
|G64_34|[G64_34.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_34.json)|3362|8d5b91fadcc50a741a58a24f4922d53e641be4a98ecfc5e604ca100c82f51283|
|G64_35|[G64_35.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_35.json)|3361|c1c49788717bb5e89d8f0421e669e55f907989eb9b460673bb1e7c5104b71919|
|G64_36|[G64_36.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_36.json)|3361|cbf5c17c7138fa51dd023c88e25f3a72ae9be530af8def67fdd8e91d79ff2775|
|G64_37|[G64_37.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_37.json)|3360|ee226d16bfadaa3c0053f05eba6a070abea3892a0ffb14f2af57fae6673c8050|
|G64_38|[G64_38.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_38.json)|3363|51a9db8b09aa546a3140c056fab38227769a2ded4151a5f2775b0694bd90775e|
|G64_39|[G64_39.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_39.json)|3362|7e5df917de1966ab1af4b9cef7dbb6cff6496659373c43d37911605d94ccd445|
|G64_40|[G64_40.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_40.json)|3361|3b5cbca936e2d4c305f1dc6df2202a4bc3b97b95c05777c1eb46a4f169b9f71e|
|G64_41|[G64_41.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_41.json)|3360|ebe81a6a58fffb401a839378ab029467912ddcde7eeb91c4dfb27129761ce1c6|
|G64_42|[G64_42.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_42.json)|3363|f0ac003b77062b47940e27384795c1820d73bba6d752cdbed7b1a6b7f68385f7|
|G64_43|[G64_43.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_43.json)|3362|997cdde6a349db1fba200aa875ac8add54338f227e5c79b15128c22e2cfd61c9|
|G64_44|[G64_44.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_44.json)|3362|8675ad114c1b7da991688d466b3eacda9f92259b76464b87f5ba313e47afe329|
|G64_45|[G64_45.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_45.json)|3361|1043d33fa4097664a2c8e62c15d27fb7c7c91ea4b33b14faeb551e10dce0447b|
|G64_46|[G64_46.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_46.json)|3364|95dd8531b2773eb2418208a229bcf06130cf53878b051081483384902f56d44d|
|G64_47|[G64_47.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_47.json)|3363|2f59fb7f6727d6adb7e51febdefa43167cfc16ed01a2413c59cc43539a50ea8d|
|G64_48|[G64_48.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_48.json)|3361|af175e4a38c8c5da0311f8c42f4d52eb2ec03b38dbe463c820eaeab6690cdc4f|
|G64_49|[G64_49.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_49.json)|3361|355097ba6af1759306117da950539791c37f64126d93f0cf1e5a317ca0d0bfd9|
|G64_50|[G64_50.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_50.json)|3363|30e21dcdee6e8fc6ab516aa153d41e4c920ace1b9b84a9a5d0189787a7d89a3b|
|G64_51|[G64_51.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_51.json)|3363|036a89737916931cd4ebabd0b0484ad97d7e48ccfc9c655ea2213f00ddeaf718|
|G64_52|[G64_52.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_52.json)|3362|ed31cc76c6f0afb8020875934b20a0754a20eebfda0f76305cdedd5ae2ff1d89|
|G64_53|[G64_53.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_53.json)|3362|61b5a65d86aab67177987edf3923035333147697f0e61aefb1f9778d3ef9d0bb|
|G64_54|[G64_54.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_54.json)|3364|73a6fb11a387d9ecc6df2d0e1c48ea201d0dff383249e8b1a7e77cbec830aae1|
|G64_55|[G64_55.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_55.json)|3364|76317bec70335da095b2ed0b937de5f0ce47201903cb172bb27631b218ffe994|
|G64_56|[G64_56.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_56.json)|3362|2f8ba11b9f057ab7d2e610079fe03489deae03bec0b762367eb80e59402c62d4|
|G64_57|[G64_57.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_57.json)|3362|25c8a2c19386e6d9138b27997ac2df3b7272d2290812b2bd9d40c9f713f784f6|
|G64_58|[G64_58.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_58.json)|3364|eab6b64c1e04cd61a134a467f9d70b59308255d3fef1e53a5f855e1642a9e29e|
|G64_59|[G64_59.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_59.json)|3364|0f3cc59a2f74013322eb749ea3138313f6e43f588154f0f65053a61ea4c07ba0|
|G64_60|[G64_60.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_60.json)|3363|d032dd846b7d4594c7d31e22911f162261154be666e4a7049c99ee0ccec2a0a2|
|G64_61|[G64_61.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_61.json)|3363|172bd03c8f1b8fd04b6173f838029c31d55d135581928ed36e4dfc95afc239de|
|G64_62|[G64_62.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_62.json)|3365|d977463d7b2fd3f6ffefee31493556efd044f8a141f7ff28189c86ab13fdc42c|
|G64_63|[G64_63.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/G64_63.json)|3365|dcbd36015663e5ecf4424ae0a6ace56f7b16da83ab5c7797f579042c3b1acb7b|


COST1仍为两世界费用(10,0)与(0,10)、直接c15；输入保存真实微步，正DP源码仍z+fee，stagewise_max只为指定mutant。CE5_FULL初始z为5/0、后费0/10；G64四费用0/10、替代5/15、visible布尔的64组合及其low/high/same观察均与descriptor对应。

特别核对PREFIX_BAD中false→true微步、VISIBLE_COST初始c移除与u0/u1替代动作、QUOTA_MODE许可差异和MISSING_OBSERVATION两个观察分支；未“修复”负例。[INPUT_INDEPENDENT_CHECK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/evidence/INPUT_INDEPENDENT_CHECK.json)

DP与TRACE-REF源码保持业务实现独立。生成/求解/参考解释调用均0，h>2没有被纳入参考完备性范围。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
