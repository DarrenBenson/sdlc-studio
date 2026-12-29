# Author Self-Checks

> Append-only. The author's own claim inventory and mutation pass per unit, recorded by
> `critic.py self-check record` before a reviewer is briefed. The digest is over the
> content of the unit's Affects files, less the review tooling's own writes, when the row
> was written, followed by the commit it was taken at. A row is current when its digest
> matches that content now, or that content with the commits another unit made since the
> row's commit set aside, file by file or hunk by hunk, the second walked from the commit
> HEAD shares with the row's, so a cherry-pick keeps its record; a commit is another unit's
> when its subject names a unit id and none is this unit's. `critic.py brief` reads any
> other row as stale.

| Unit | Author | Date | Claims | Mutants | Digest |
| --- | --- | --- | --- | --- | --- |
| US1088 | builder-US1088 (agent), orchestrator for the --root fix | 2026-10-22 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | eb8be939da1f2dbb |
| US1089 | builder-US1089 | 2026-10-22 | TRUE 22, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 9bd147390c4ef20f |
| US1088 | builder-US1088, re-recorded on main: US1089's critic.py commit moved the digest | 2026-10-22 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | 76639d3ebb87efb1 |
| US1089 | builder-US1089, re-recorded on main: US1090's AGENTS.md commit moved the digest | 2026-10-22 | TRUE 22, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 35a254c6a60ff071 |
| US1090 | builder-US1090 | 2026-10-22 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 2 | 3947227e944c536c |
| US1088 | builder-US1088, repair round 1 (ad17ce6a) | 2026-10-22 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 22, survived 0 | 382a9df3e67d3dc6 |
| BG1111 | builder-BG1111 | 2026-10-22 | TRUE 25, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 4 | 0fd445b5b4167d9a |
| BG1000 | orchestrator (BG1000's author), evidence by a delegated self-check agent; repairs 0d32fb0d and 12325e02 | 2026-10-22 | TRUE 41, FALSE 0, UNVERIFIABLE 5 | killed 10, survived 6 | 9a51e34e38bf6851 |
| US1087 | orchestrator (US1087's author), evidence by a delegated self-check agent; repair 0f7acbbd | 2026-10-22 | TRUE 34, FALSE 0, UNVERIFIABLE 2 | killed 12, survived 0 | d5ed0acb0d037d85 |
| BG1000 | orchestrator (BG1000's author); repair round 1 a5550c96 by a delegated agent | 2026-10-22 | TRUE 48, FALSE 0, UNVERIFIABLE 4 | killed 26, survived 0 | 477566a4020f102c |
| US1087 | orchestrator (US1087's author); repair round 1 11e0d5cf by a delegated agent | 2026-10-22 | TRUE 46, FALSE 0, UNVERIFIABLE 2 | killed 16, survived 0 | 43937025bd00a202 |
| US1091 | builder-US1091 | 2026-10-22 | TRUE 34, FALSE 0, UNVERIFIABLE 1 | killed 22, survived 1 | 516b1d029bcaade6 |
| BG1117 | builder-BG1117; doc fixes and rebase by the orchestrator | 2026-10-22 | TRUE 29, FALSE 0, UNVERIFIABLE 0 | killed 21, survived 1 | 1225d492e6dc28b0 at 0849a8c025b5 |
| BG1113 | builder-BG1113 | 2026-10-22 | TRUE 15, FALSE 0, UNVERIFIABLE 3 | killed 5, survived 1 | 931b94b68fae6c90 at 3caabff0c2ce |
| US1097 | builder-US1097; fixture marking and rebase by the orchestrator | 2026-10-22 | TRUE 27, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 1 | 6d0931d6f49faed7 at 16f8544b896b |
| US1094 | builder-US1094 | 2026-10-22 | TRUE 31, FALSE 0, UNVERIFIABLE 0 | killed 23, survived 0 | f378a7b5c7c28c07 at be243a2fe212 |
| US1096 | builder-US1096 | 2026-10-22 | TRUE 36, FALSE 0, UNVERIFIABLE 0 | killed 19, survived 0 | 5321cd3302dd9dc0 at be243a2fe212 |
| BG1117 | builder-BG1117; repair round 1 681e5ec4, rebased onto US1094 by the orchestrator | 2026-10-22 | TRUE 35, FALSE 0, UNVERIFIABLE 0 | killed 28, survived 1 | 90577d29769c028e at 681e5ec4b361 |
| US1091 | builder-US1091; repair round 1 bd362d90, rebased by the orchestrator | 2026-10-22 | TRUE 51, FALSE 0, UNVERIFIABLE 1 | killed 41, survived 0 | 49434ba4d8c25d72 at 92c3fcab206f |
| BG1095 | builder-BG1095 | 2026-10-22 | TRUE 29, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 2 | 214de96c384a4614 at 92c3fcab206f |
| US1093 | builder-US1093 | 2026-10-22 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 19, survived 0 | a90822bde2b86b56 at 92c3fcab206f |
| US1096 | builder-US1096; repair round 1 c3182209, rebased by the orchestrator | 2026-10-26 | TRUE 39, FALSE 0, UNVERIFIABLE 0 | killed 28, survived 1 | 97888e63ac136570 at d65ef2709fa5 |
| BG1078 | builder-BG1078 | 2026-10-26 | TRUE 24, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 1 | 21d10aa2bce18555 at d65ef2709fa5 |
| US1097 | builder of US1091's repair; US1097 repair round 1 979c2d83, rebased by the orchestrator | 2026-10-26 | TRUE 36, FALSE 0, UNVERIFIABLE 0 | killed 32, survived 0 | 3b6ac5b59c69498c at 979c2d835a7e |
| BG1127 | builder of US1091's repair; landed by the orchestrator | 2026-10-26 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 457d084209d57134 at 07fe889d4a57 |
| BG0962 | builder-BG0962 | 2026-10-26 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | f9227114d0097134 at 07fe889d4a57 |
| US1092 | builder-US1092; rebased by the orchestrator | 2026-10-26 | TRUE 24, FALSE 0, UNVERIFIABLE 0 | killed 22, survived 0 | 9c771fae1ce72e72 at 877c377187f4 |
| US1095 | builder-US1095; the two Affects additions by the orchestrator | 2026-10-26 | TRUE 30, FALSE 0, UNVERIFIABLE 0 | killed 26, survived 0 | 3975a9d8bd665aff at cada3e159b67 |
| US1086 | Claude Opus 5.5 | 2026-10-31 | TRUE 48, FALSE 0, UNVERIFIABLE 0 | killed 29, survived 5 | 405fd68d7fbd69ed at 772509ec2911 |
| US1076 | Claude Opus 5.5 | 2026-10-31 | TRUE 63, FALSE 0, UNVERIFIABLE 5 | killed 22, survived 5 | 0e2b37b96c4794b6 at cf46669d26f6 |
| US1098 | Claude Opus 5.5 (builder) | 2026-10-31 | TRUE 26, FALSE 0, UNVERIFIABLE 0 | killed 19, survived 0 | 4ef310cdf7a7ad61 at bdccb0e2454f |
| US1098 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 29, FALSE 0, UNVERIFIABLE 0 | killed 38, survived 0 | 286e7bbc9d6acf53 at c2e5db91af45 |
| BG0963 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 33, FALSE 0, UNVERIFIABLE 1 | killed 22, survived 0 | acd33a073f872080 at 3fea19d6beb2 |
| BG1140 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 25, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | def9311befcae70e at 4e76c61f5a3d |
| BG1139 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 31, FALSE 0, UNVERIFIABLE 0 | killed 21, survived 1 | e032735bf8c5650a at f5d6f743349a |
| US1105 | Claude Sonnet 5.5 (builder) | 2026-11-01 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 03e607cd12c59ee7 at 64fc91441c20 |
| US1105 | Claude Sonnet 5.5 (builder) | 2026-11-01 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 35c584a847065bc3 at 9033e56686bc |
| US1106 | Claude Sonnet 5.5 (builder) | 2026-11-01 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 122ee6dcf4d11a2b at 3dc5342aad4d |
| BG0963 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 46, FALSE 0, UNVERIFIABLE 0 | killed 32, survived 2 | 8817d48dd22f1b5f at d645ef6ac0c1 |
| US1106 | Claude Sonnet 5.5 (builder) | 2026-11-01 | TRUE 24, FALSE 0, UNVERIFIABLE 2 | none - no test declared | 2bc2070b854b7d97 at ba9b1c91eeb3 |
| US1107 | Claude Sonnet 5.5 (builder) | 2026-11-01 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 48ff2501f25fd212 at fd1fd2150ece |
| US1107 | Claude Opus 5.5 (orchestrator, repair round 1) | 2026-11-01 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 9dde8cd62f3e1b9d at 37ca7ead4d65 |
| US1080 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 33, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | fec3f80a7cc2ec04 at a845af8b095d |
| BG1109 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 3573302c2bccdc53 at 3e2b0383360f |
| US1108 | Claude Sonnet 5.5 (builder) | 2026-11-01 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | none - no test declared | bdbb3fc9107d395a at 3f0a768f4eae |
| US1108 | Claude Opus 5.5 (orchestrator, repair round 1) | 2026-11-01 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | none - no test declared | f46fdb6d4b49bbb6 at 0c6503fbb5df |
| US1109 | Claude Sonnet 5.5 (builder) | 2026-11-01 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | none - no test declared | fe746e6821772c4a at ce4d25252665 |
| US1081 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 45, FALSE 0, UNVERIFIABLE 0 | killed 26, survived 0 | 3750365af15b644f at 5fac0d2b38c9 |
| US1109 | Claude Opus 5.5 (orchestrator, repair round 1) | 2026-11-01 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | none - no test declared | d438c24434413f5c at 5fac0d2b38c9 |
| BG1137 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 7 | f42010bd559b75c1 at 59df073fd7f2 |
| BG1138 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 24, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 43d448c106d33972 at 00891ced8c29 |
| US1099 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | eea4fb223b9bf60d at 4ddefceb7d98 |
| US1083 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 37, FALSE 0, UNVERIFIABLE 1 | killed 25, survived 0 | c0be1dfbba0d0db6 at c24be54bf7a4 |
| US1082 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 32, FALSE 0, UNVERIFIABLE 0 | killed 21, survived 0 | 3fd34174a902ac3d at 75c53a6d3339 |
| US1099 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 24, FALSE 0, UNVERIFIABLE 0 | killed 31, survived 1 | 2a9e6b7064f2cb4f at b652390507a3 |
| BG1135 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 25, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | db01751b1a8829e4 at a49a38150383 |
| US1103 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 33, FALSE 0, UNVERIFIABLE 1 | killed 21, survived 0 | 437e546c24f9e39f at 90f0f86371a8 |
| BG1065 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 31, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | 581454a3b20c9cdb at 69ccd9202e5c |
| US1104 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 47, FALSE 0, UNVERIFIABLE 0 | killed 25, survived 0 | d1f332ac3ebacddb at 8f380767dc53 |
| US1100 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 24, survived 0 | 8d25241f7cd9eef1 at cd61ddab04c1 |
| BG1065 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 44, FALSE 0, UNVERIFIABLE 0 | killed 24, survived 2 | 9d52eb5ded05b0f4 at c50422a793dc |
| US1101 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 25, FALSE 0, UNVERIFIABLE 0 | killed 34, survived 0 | 7e289b9132168453 at 0f26c3e85eb6 |
| US1102 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 25, FALSE 0, UNVERIFIABLE 0 | killed 30, survived 0 | 223aee4d4356af4a at d4028a31c57c |
| US1102 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 30, FALSE 0, UNVERIFIABLE 0 | killed 26, survived 0 | 54bcc390439c6752 at cf4d02bca7e3 |
| BG1166 | Claude Opus 5.5 (builder) | 2026-11-01 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | b39622267ef8bdd8 at 6a7404b5c5c9 |
| US1110 | Claude Opus 5.5 (builder) | 2026-11-02 | TRUE 49, FALSE 0, UNVERIFIABLE 0 | killed 24, survived 0 | de4d8750a1291789 at 8da27ca2d635 |
| US1110 | Claude Opus 5.5 (builder) | 2026-11-02 | TRUE 27, FALSE 0, UNVERIFIABLE 2 | killed 41, survived 0 | 659d5a17bd92d655 at c9e1a9c394b7 |
| US1111 | Claude Opus 5.5 (builder) | 2026-11-02 | TRUE 40, FALSE 0, UNVERIFIABLE 0 | killed 28, survived 1 | 222a0cd7521848e2 at 8267f2755376 |
| BG1176 | Claude Opus 5.5 (builder) | 2026-11-02 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 992dedf274075c5e at 729890cc4ff2 |
| BG1167 | Claude Opus 5.5 (builder) | 2026-11-02 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | c522bda328fc4bea at 6c6ba3553ca7 |
| BG1167 | Claude Opus 5.5 (builder) | 2026-11-03 | TRUE 32, FALSE 0, UNVERIFIABLE 0 | killed 21, survived 5 | bec0e83144a8a9d0 at 1696cce8e03f |
| US1112 | Claude Opus 5.5 (builder) | 2026-11-03 | TRUE 31, FALSE 0, UNVERIFIABLE 3 | killed 17, survived 0 | 849d7753cb622071 at a3e63eeaa754 |
| US1113 | Claude Opus 5.5 (builder) | 2026-11-03 | TRUE 41, FALSE 0, UNVERIFIABLE 1 | killed 26, survived 2 | 33d04697ac39ccc9 at eeeba8615fec |
| US1112 | Claude Opus 5.5 (builder) | 2026-11-03 | TRUE 42, FALSE 0, UNVERIFIABLE 3 | killed 33, survived 3 | 445c00a77e23e62f at 2107c701ac64 |
| US1113 | Claude Opus 5.5 (builder) | 2026-11-03 | TRUE 54, FALSE 0, UNVERIFIABLE 6 | killed 51, survived 4 | 0d598a9ec491f180 at b7a11ce291cd |
| US1114 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 45, FALSE 0, UNVERIFIABLE 0 | killed 30, survived 3 | 530196ba32876b72 at 9af09ea6ab5a |
| US1115 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 25, FALSE 0, UNVERIFIABLE 1 | killed 13, survived 0 | b8281176cb81255e at 8c1c1cd8bb15 |
| US1116 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | d632ae19fa19523c at 8c1c1cd8bb15 |
| US0986 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 45, FALSE 0, UNVERIFIABLE 0 | killed 49, survived 2 | 96368b5d8dca6c87 at b8b7f4176086 |
| BG0958 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 3 | c0ac7763690c5898 at adff99e2162e |
| BG1116 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 13, FALSE 0, UNVERIFIABLE 1 | killed 9, survived 0 | f89f5073ef5a0eaa at adff99e2162e |
| BG1090 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 13, FALSE 0, UNVERIFIABLE 1 | killed 6, survived 1 | 96e7952b33c86f86 at adff99e2162e |
| US0989 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 35, FALSE 0, UNVERIFIABLE 3 | killed 21, survived 6 | db510e7b257574b6 at d4e1ca5381de |
| US0991 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 31, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 2 | 4f954584274a61f2 at b27472d7c9f1 |
| US0986 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 43, FALSE 0, UNVERIFIABLE 0 | killed 56, survived 3 | 9c56fd0c8d676f96 at 68335aff0ce9 |
| BG1116 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 14, FALSE 0, UNVERIFIABLE 1 | killed 15, survived 0 | 54de61172cd14760 at 4544d4eb4b32 |
| US0990 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 31, FALSE 0, UNVERIFIABLE 6 | killed 19, survived 2 | f6017ad0e1c4e7cb at 22662d8650ee |
| BG1197 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 33, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 1 | 49bb157dc374290d at 0d866324834f |
| US0990 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 45, FALSE 0, UNVERIFIABLE 5 | killed 26, survived 5 | 8dd595196124133e at 3d06e00c90ca |
| BG1122 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 34, FALSE 0, UNVERIFIABLE 1 | killed 20, survived 2 | ee2efcde2579e376 at 7b18b011915c |
| BG1147 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 2 | 01bde3361fb93579 at c983c2113787 |
| BG1163 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 29, FALSE 0, UNVERIFIABLE 0 | killed 19, survived 0 | 45ec5d63a5166d5c at c983c2113787 |
| BG1183 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 48, FALSE 0, UNVERIFIABLE 1 | killed 40, survived 0 | cac88fca9ca759ad at 39243dc40ce4 |
| BG1163 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 22, survived 0 | 4eb67685dbcb85fb at cc7589844d84 |
| BG1210 | Claude Opus 5.5 (orchestrator) | 2026-11-04 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 96586c531f63bc2e at 87c527de7251 |
| BG1212 | Claude Opus 5.5 (orchestrator) | 2026-11-04 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | b7e8859f605a6e85 at eb35a6fab6d3 |
| BG1187 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 29, FALSE 0, UNVERIFIABLE 2 | killed 15, survived 5 | 8538b4f6bee7e010 at 457ac6c74b2c |
| BG1183 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 53, FALSE 0, UNVERIFIABLE 2 | killed 42, survived 1 | 779fabbc70da2936 at 8e7742dee67c |
| BG1216 | Claude Opus 5.5 (orchestrator) | 2026-11-04 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | none - no test declared | f3974e5cde4555f9 at 8e7742dee67c |
| BG1160 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 3 | 35a7351f36ee82cb at f8d7d3f7dccf |
| BG1114 | Claude Opus 5.5 (builder) | 2026-11-04 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 2 | 71cf48ac1b70be96 at f8d7d3f7dccf |
| BG1221 | Claude Opus 5.5 (orchestrator) | 2026-11-04 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 0, survived 1 | 7ca458ab386293af at 6c3209cb1e9e |
| BG1213 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 4 | fcdb53a6526ed689 at 94f4f54c53e9 |
| BG1223 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 1 | 133128b7b3daf4c1 at 2bd9fa138c56 |
| BG1220 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 11, FALSE 0, UNVERIFIABLE 1 | killed 12, survived 0 | 767fad3ee6a70994 at 92d11b7703ba |
| US1121 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 23, FALSE 0, UNVERIFIABLE 2 | killed 22, survived 1 | ee838f22cbac884f at 3dc17414ce27 |
| US1117 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | 993fc3178e45b936 at c0b16912b4cd |
| BG1227 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 17d1f60b06324038 at 475b02938da0 |
| BG1217 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 3 | a6f15a9c7d40c24a at ea1d9572e97e |
| BG1190 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 12, FALSE 0, UNVERIFIABLE 1 | killed 12, survived 0 | 9933fcdcf6fc2690 at ea1d9572e97e |
| US1121 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 23, FALSE 0, UNVERIFIABLE 2 | killed 28, survived 1 | 1a37e732bef148a5 at 931f849c30af |
| US1117 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 39638bcaacc1da12 at 931f849c30af |
| US1118 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 24, FALSE 0, UNVERIFIABLE 1 | killed 27, survived 0 | f49414a40f98007e at 931f849c30af |
| US1120 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 15, FALSE 0, UNVERIFIABLE 1 | killed 15, survived 0 | 8db32a95848bf55e at 931f849c30af |
| BG1224 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 14, FALSE 0, UNVERIFIABLE 1 | killed 19, survived 0 | 9aed16456a8febe1 at 931f849c30af |
| BG1226 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 08e145c6477ca1b8 at 28778f2778e9 |
| BG1190 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 16, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 0 | 114b191ff55a57d2 at e451cd7c588e |
| US1119 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 13, FALSE 0, UNVERIFIABLE 1 | killed 16, survived 0 | 67b206c6ee497a35 at c824c438a511 |
| US1120 | Claude Opus 5.5 (orchestrator repair) | 2026-11-05 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 11bc765198d86f81 at c824c438a511 |
| BG1224 | Claude Opus 5.5 (orchestrator repair) | 2026-11-05 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 8c5a24bbc33597f6 at c824c438a511 |
| BG1226 | Claude Opus 5.5 (orchestrator repair) | 2026-11-05 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 85ee628d0a528d25 at c824c438a511 |
| US1119 | Claude Opus 5.5 (orchestrator repair) | 2026-11-05 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 7284fd9456cf374b at 329fad161849 |
| BG1236 | Claude Opus 5.5 (builder) | 2026-11-05 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 24c9f630a0b765a0 at 17ee4997094e |
| BG1236 | Claude Opus 5.5 (orchestrator repair) | 2026-11-05 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 6a8ab6ad0fd6d476 at 67f3cfa4edb6 |
| US1122 | builder-US1122 | 2026-11-06 | TRUE 26, FALSE 0, UNVERIFIABLE 0 | killed 22, survived 2 | e392ab2665da0b88 at 3b5fcba949cc |
| US1124 | builder-w1b | 2026-11-06 | TRUE 16, FALSE 0, UNVERIFIABLE 1 | killed 13, survived 3 | 5d82f3de8fb24f3d at 9356d1fc4b4f |
| US1125 | builder-w1b | 2026-11-06 | TRUE 27, FALSE 0, UNVERIFIABLE 3 | killed 21, survived 3 | 236f266bca6c5a07 at 9356d1fc4b4f |
| US0987 | builder-w1b | 2026-11-06 | TRUE 27, FALSE 0, UNVERIFIABLE 1 | killed 19, survived 3 | 01b0d5cdbc8e2b0d at 9356d1fc4b4f |
| US1127 | builder-w2a | 2026-11-06 | TRUE 31, FALSE 0, UNVERIFIABLE 3 | killed 16, survived 1 | aab7ea91b15c3546 at 2871659b7d71 |
| US0988 | builder-w2a | 2026-11-06 | TRUE 25, FALSE 0, UNVERIFIABLE 2 | killed 23, survived 4 | 3d801d220653458e at 2871659b7d71 |
| US1128 | builder-US1128 | 2026-11-06 | TRUE 33, FALSE 0, UNVERIFIABLE 2 | killed 17, survived 1 | ed0320b1fbc4a26c at 992b6e5de003 |
| US1126 | builder-w2b | 2026-11-06 | TRUE 33, FALSE 0, UNVERIFIABLE 4 | killed 23, survived 0 | 762e94599d26e4ec at 2c8d0c40dc25 |
| US1124 | builder-w2b | 2026-11-06 | TRUE 26, FALSE 0, UNVERIFIABLE 1 | killed 17, survived 5 | bab824cd245ea822 at 2c8d0c40dc25 |
| US0988 | builder-US0988-repair | 2026-11-06 | TRUE 35, FALSE 0, UNVERIFIABLE 3 | killed 30, survived 5 | 55e614b9cbba741f at 7272875aae8f |
| US1128 | builder-US1128-repair | 2026-11-06 | TRUE 53, FALSE 0, UNVERIFIABLE 7 | killed 33, survived 2 | 33fbb69817626393 at b75acbcb980e |
| US1123 | builder-US1123 | 2026-11-06 | TRUE 42, FALSE 0, UNVERIFIABLE 3 | killed 14, survived 2 | 8ef20f2d429a3b16 at 61e9afe3491d |
| US1126 | builder-US1126-repair | 2026-11-06 | TRUE 50, FALSE 0, UNVERIFIABLE 5 | killed 31, survived 0 | 3cb9edcec5b6e3c9 at 4950f9681d01 |
| US1123 | builder-US1123-repair2 | 2026-11-06 | TRUE 50, FALSE 0, UNVERIFIABLE 4 | killed 25, survived 2 | 112f80bc0b75d85c at a9b13121e943 |
| BG1238 | builder-BG1238 | 2026-11-06 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 1 | c89295e3c6d96019 at a5df01de5a3f |
| BG1238 | orchestrator-BG1238-repair | 2026-11-06 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 1 | f68770a7b1c4700e at 822afd5b1f47 |
| BG1255 | orchestrator-BG1255 | 2026-11-06 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 8a9272e4ada47100 at 4abb10c02f97 |
| BG1240 | builder-r8w1a | 2026-11-06 | TRUE 21, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 2 | bcc6c8d8160a72b9 at c985273fbb2b |
| US1131 | builder-r8w1a | 2026-11-06 | TRUE 24, FALSE 0, UNVERIFIABLE 4 | killed 17, survived 3 | 0cf532cf05573ccf at c985273fbb2b |
| BG1246 | builder-r8w1a | 2026-11-06 | TRUE 22, FALSE 0, UNVERIFIABLE 2 | killed 11, survived 4 | 1e824beec9d71f4a at c985273fbb2b |
| BG1244 | builder-r8w1a | 2026-11-06 | TRUE 23, FALSE 0, UNVERIFIABLE 4 | killed 26, survived 3 | d5a3a1db42ddb793 at c985273fbb2b |
| BG1242 | builder-r8w1b | 2026-11-06 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 7c4af4be94b91214 at df67539ad024 |
| US1130 | builder-r8w1b | 2026-11-06 | TRUE 15, FALSE 0, UNVERIFIABLE 2 | killed 19, survived 0 | 1b1e26e3790c0cfb at df67539ad024 |
| BG1257 | builder-r8w1b | 2026-11-06 | TRUE 1, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | fb70ea77ba9563b1 at df67539ad024 |
| BG1245 | builder-r8w1b | 2026-11-06 | TRUE 26, FALSE 0, UNVERIFIABLE 4 | killed 19, survived 2 | bfe25faee2751b0a at df67539ad024 |
| US1129 | builder-US1129 | 2026-11-06 | TRUE 22, FALSE 0, UNVERIFIABLE 3 | killed 17, survived 0 | 762494d61a2e3771 at c0bfc07931a0 |
| BG1252 | builder-r8w2 | 2026-11-06 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 1 | d9302e3b42edf628 at 71120f122366 |
| BG1254 | builder-r8w2 | 2026-11-06 | TRUE 27, FALSE 0, UNVERIFIABLE 1 | killed 14, survived 1 | 418325307624ea46 at 71120f122366 |
| US1135 | builder-r8w2 | 2026-11-06 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 2 | 59fe52a8e2ab9a09 at 71120f122366 |
| US1133 | builder-r8w2 | 2026-11-06 | TRUE 15, FALSE 0, UNVERIFIABLE 1 | killed 9, survived 0 | 4f8948453fc3d5f4 at 71120f122366 |
| US1130 | builder-r8w2 | 2026-11-06 | TRUE 16, FALSE 0, UNVERIFIABLE 2 | killed 19, survived 0 | 6a5e17e20216ec03 at 71120f122366 |
| US1132 | builder-r8w2b | 2026-11-06 | TRUE 14, FALSE 0, UNVERIFIABLE 2 | killed 16, survived 0 | 6b2868c6f3b58ff4 at 88f180ac916a |
| US1129 | builder-r8w2b | 2026-11-06 | TRUE 24, FALSE 0, UNVERIFIABLE 3 | killed 17, survived 0 | 4ad6bde0b23b1e69 at 88f180ac916a |
| BG1258 | orchestrator-BG1258 | 2026-11-06 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 89cce5c961c00c2e at 880e164a333e |
| US1132 | builder-US1132-repair | 2026-11-06 | TRUE 28, FALSE 0, UNVERIFIABLE 2 | killed 22, survived 0 | 7c8a8f0698e3bb4d at 3e8c5c775e59 |
| US1133 | builder-US1133-repair | 2026-11-06 | TRUE 21, FALSE 0, UNVERIFIABLE 1 | killed 18, survived 1 | ad03186bacb5a977 at 0506bdb81d7a |
| BG1259 | orchestrator-BG1259 | 2026-11-06 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 0, survived 1 | 790dad60967cbf84 at e0a060bcea91 |
| BG1259 | builder-BG1259-repair | 2026-11-06 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 1 | 65024c934ecc7267 at a06cd64b861a |
| BG1273 | orchestrator-BG1273 | 2026-11-06 | TRUE 1, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 6b32bf3925b31a3f at 7a6bbb987d04 |
| BG1274 | builder-BG1274 | 2026-11-06 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | a08c77653d09b5d3 at ffe55071fc17 |
| BG1274 | orchestrator-BG1274-repair | 2026-11-06 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 078900b732cda17f at f0a276aaf814 |
| BG1278 | orchestrator-BG1278 | 2026-11-06 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | e2b57430a322b8fd at eb647a98bd76 |
| BG1248 | builder-BG1248 | 2026-11-08 | TRUE 27, FALSE 0, UNVERIFIABLE 13 | killed 14, survived 2 | 28a17c7f265d627f at 1db97ef24deb |
| BG1249 | builder-BG1249 | 2026-11-08 | TRUE 27, FALSE 0, UNVERIFIABLE 9 | killed 14, survived 3 | fba33af7a1cf493c at 5733b936e6e3 |
| BG1289 | builder-BG1289 | 2026-11-08 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | a3d99110bf832f78 at 6d1b61eac72e |
| BG1288 | builder-BG1288 | 2026-11-08 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 92900c24d150e886 at 4c236fe4d597 |
| BG1280 | builder-BG1288 | 2026-11-08 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 2 | ec7a94c3409e2749 at 4c236fe4d597 |
| US1137 | builder-US1137 | 2026-11-08 | TRUE 25, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 0 | 6b62630f433dae3f at 5f757e0f3564 |
| US1136 | builder-US1136 | 2026-11-08 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 59cff9809128e967 at a459fd6dc652 |
| BG1288 | builder-BG1288-r2 | 2026-11-08 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 1 | b170b281b2e5f1ad at e51dad926285 |
| BG1290 | builder-BG1290 | 2026-11-08 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 1fedf79f0c896871 at b00deeaa8a4e |
| US1136 | builder-US1136-r2 | 2026-11-08 | TRUE 15, FALSE 0, UNVERIFIABLE 1 | killed 7, survived 0 | f4e1e33c22e633dd at 686a7b737046 |
| BG1290 | builder-BG1290-r2 | 2026-11-08 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 63d930f71b5bfb92 at 291547afbc6e |
| US1138 | builder-US1138 | 2026-11-08 | TRUE 18, FALSE 0, UNVERIFIABLE 1 | killed 27, survived 0 | 8bcddd0e159763f3 at d6351a44899c |
| US1138 | builder-US1138-r2 | 2026-11-08 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | 88658d140bc27107 at 7961ea8bea04 |
| US1139 | builder-US1139 | 2026-11-08 | TRUE 17, FALSE 0, UNVERIFIABLE 1 | killed 16, survived 0 | 3e04d451b1cd4f39 at a724f9538c24 |
| US1139 | builder-US1139-r2 | 2026-11-08 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | e1fbf0a45e50291d at f95e02aa2987 |
| US1143 | agent-a9995a17c2ff54714 | 2026-11-09 | TRUE 19, FALSE 0, UNVERIFIABLE 2 | killed 19, survived 1 | 344ef60065b37805 at 7dc73da0164e |
| US0986 | agent-a8b13541d292d694d | 2026-11-09 | TRUE 24, FALSE 0, UNVERIFIABLE 0 | killed 22, survived 0 | 8b79a59224b09107 at 833a9e0c55b4 |
| BG1205 | agent-a8b13541d292d694d | 2026-11-09 | TRUE 24, FALSE 0, UNVERIFIABLE 0 | killed 22, survived 0 | 8b79a59224b09107 at 833a9e0c55b4 |
| US1140 | agent-a2e3b7391cbc88b52 | 2026-11-09 | TRUE 39, FALSE 0, UNVERIFIABLE 0 | killed 27, survived 3 | 2b5f5671ba39dcb0 at c8f961061766 |
| BG1302 | agent-a16ddfb962a271222 | 2026-11-09 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 2 | e1b6fd33a9ecd6da at ab054eb1a003 |
| BG1303 | agent-a16ddfb962a271222 | 2026-11-09 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 2 | 48478cc637d08af8 at ab054eb1a003 |
| US1146 | agent-a87db08ba19908b9d | 2026-11-09 | TRUE 33, FALSE 0, UNVERIFIABLE 0 | killed 34, survived 4 | 33a4f9bd0c9f2022 at 4975eb19428d |
| US1143 | agent-a86886b1310758718 | 2026-11-09 | TRUE 24, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | fa32add835c7f392 at 3b6df6951479 |
| BG1312 | agent-a5e961724fb473d0a | 2026-11-09 | TRUE 31, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 2 | 6d2e6200b541ddbf at 15020d9c9119 |
| US1130 | agent-ab3ddf10b0c79df6d | 2026-11-09 | TRUE 28, FALSE 0, UNVERIFIABLE 0 | killed 26, survived 1 | 225af9ee42045a68 at 75325b85b131 |
| US1141 | agent-a5b509ecd103c0a2c | 2026-11-09 | TRUE 24, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | a884ce0ea470151f at 35344523e730 |
| US1144 | agent-ab9b2e779b44d00bc | 2026-11-09 | TRUE 27, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | 06147cdf5612633b at 19d129a86f8c |
| US1147 | agent-ac99e8de368a8b328 | 2026-11-09 | TRUE 25, FALSE 0, UNVERIFIABLE 1 | killed 38, survived 0 | 6036b8e3b7a39306 at a5156b7e9125 |
| US1147 | agent-aa633b3a4c9348cba | 2026-11-09 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 93ec3ad227e47689 at c4d53913f29b |
| US1133 | agent-ad983c7594ffa6c79 | 2026-11-09 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 1242999014db0d5c at dba831b568d2 |
| BG1264 | agent-ad983c7594ffa6c79 | 2026-11-09 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 5595668f58241fa5 at dba831b568d2 |
| BG1318 | agent-a76bffbbdd6061ddf | 2026-11-09 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 1 | e05448ec4398437f at 897b4c63961d |
| US1148 | agent-a738b8cbad3aadd31 | 2026-11-09 | TRUE 34, FALSE 0, UNVERIFIABLE 0 | killed 25, survived 1 | 93758d0d99048635 at 77edb6283f91 |
| BG1320 | agent-a097bf8ee0820df94 | 2026-11-09 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 1 | 5aede75d6381bd68 at c464def52234 |
| US1145 | agent-ae2e44a5ca45735aa | 2026-11-09 | TRUE 19, FALSE 0, UNVERIFIABLE 3 | killed 17, survived 0 | c94333015ca99fae at f4e3a8c5f275 |
| US1142 | agent-a99b480f496e31d57 | 2026-11-09 | TRUE 24, FALSE 0, UNVERIFIABLE 2 | killed 24, survived 0 | 415441519aea71e1 at 22b0974b3a26 |
| BG1329 | agent-ac5a0636b6a711b56 | 2026-11-09 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 1 | 2088d2c67b3bebf0 at 96ac366240a2 |
| BG1010 | agent-abe7ba792a2fe05a1 | 2026-11-12 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 3 | 08f5551a7a3a5d41 at 4f2d4b45b6fd |
| BG1030 | agent-a34e09e23d8fe1a8d | 2026-11-12 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 2 | 77d6dd13e7e30a2e at 39c82080c7bb |
| BG1010 | agent-af5edc354aaae3f9e | 2026-11-12 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 1 | c0ab3d597cef212c at b8dd0085d07f |
| US1149 | agent-acd26dfce191874a5 | 2026-11-12 | TRUE 17, FALSE 0, UNVERIFIABLE 3 | killed 21, survived 0 | 850e0c43ea838a97 at 1b073493b745 |
| US1011 | agent-a645b7de00d9143c2 | 2026-11-12 | TRUE 19, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 2 | 5417ca1e133705e4 at b5b12fd2d1e3 |
| US0997 | agent-a34fbb483d24fe4f7 | 2026-11-12 | TRUE 27, FALSE 0, UNVERIFIABLE 1 | killed 6, survived 0 | e4072389fca7a7a7 at faf4aa846953 |
| US1149 | agent-a02a7e706c7047225 | 2026-11-12 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 7a2fd874bb3a7f8b at dc1b31fadad7 |
| US1012 | agent-a74a825ff80c5119c | 2026-11-12 | TRUE 28, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | 9042b1d6fe3ae927 at ed451273201f |
| US0998 | agent-ada3896a7bd23a761 | 2026-11-12 | TRUE 24, FALSE 0, UNVERIFIABLE 1 | killed 12, survived 2 | 89aeaa68f4160f94 at 509850a10038 |
| US1013 | agent-a368899f978d7061a | 2026-11-12 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 24, survived 2 | 7dffba504fa20df3 at f60b9512ab27 |
| BG1334 | agent-a45df90bb6be1c910 | 2026-11-12 | TRUE 14, FALSE 0, UNVERIFIABLE 1 | killed 9, survived 0 | d03bb5e7949feb32 at a7e4719f53fb |
| US1000 | agent-a285f7da7fb32a4fb | 2026-11-12 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 1 | 966e14cddc2ab8c1 at d57ec9844bf5 |
| US1016 | agent-ad4164fbfdcc8e1a7 | 2026-11-12 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 1 | bd3f7350e9f661d1 at cf56d0116981 |
| US1001 | agent-a4a223abb716c121c | 2026-11-12 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 022266a71a13a340 at a0c64e4aede2 |
| US1014 | agent-ac7e43b4d18629b12 | 2026-11-12 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 1 | c75c61b7b1025b57 at 7d1cf5a00cca |
| US1000 | agent-a853fc9204801d1ea | 2026-11-12 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | e6d6b5461bad9a0a at d3f6e3f3c292 |
| US1015 | agent-a8c808ffeaf53ebd3 | 2026-11-12 | TRUE 27, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | 95a05d88fdb55384 at a2ad5d66643e |
| US1134 | agent-afd8f015112a7dd00 | 2026-11-12 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 1 | c126d4cdd50c70f4 at 3d6f4210ef42 |
| BG1300 | a0b533adf0e8595de | 2026-11-12 | TRUE 21, FALSE 0, UNVERIFIABLE 2 | killed 9, survived 1 | d68f6e85daaf08d4 at a9596961f6fe |
| BG1374 | agent-aa149fa9f68473a24 | 2026-11-12 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | b9f0671540873722 at a41ed8029d98 |
| BG1190 | agent-aaaeed3bda6813b60 | 2026-11-12 | TRUE 28, FALSE 0, UNVERIFIABLE 3 | killed 16, survived 2 | 77499584b90fdde5 at 0c9a21c8cef6 |
| BG1228 | agent-aaaeed3bda6813b60 | 2026-11-12 | TRUE 28, FALSE 0, UNVERIFIABLE 3 | killed 16, survived 2 | 77499584b90fdde5 at 0c9a21c8cef6 |
| BG1112 | agent-aaaeed3bda6813b60 | 2026-11-12 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 1 | e89dac4c0ebda4f0 at 0c9a21c8cef6 |
| BG1333 | agent-addaf4981ee134d39 | 2026-11-12 | TRUE 19, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 2 | 8f5c3adae0e0d4a5 at 2c9f5ff5c51f |
| BG1371 | agent-addaf4981ee134d39 | 2026-11-12 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 1 | f1c77d8a296e023b at 2c9f5ff5c51f |
| BG0965 | agent-addaf4981ee134d39 | 2026-11-12 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 2 | 4b9f855f1927d450 at 2c9f5ff5c51f |
| BG1340 | agent-a961d39dae50553a4 | 2026-11-12 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | e1fa48901664e635 at c81e3ec6e549 |
| BG1341 | agent-a961d39dae50553a4 | 2026-11-12 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 8ebf38c0f6fae460 at c81e3ec6e549 |
| BG0990 | agent-a961d39dae50553a4 | 2026-11-12 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | d21edfaa472f8031 at c81e3ec6e549 |
| BG1343 | agent-a961d39dae50553a4 | 2026-11-12 | TRUE 7, FALSE 0, UNVERIFIABLE 2 | killed 5, survived 0 | 263e32792806c0a6 at c81e3ec6e549 |
| BG1279 | agent-adf490d3cbadd4efb | 2026-11-12 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 52798d8962de0e20 at fc48ced8435e |
| BG1331 | agent-adf490d3cbadd4efb | 2026-11-12 | TRUE 11, FALSE 0, UNVERIFIABLE 3 | killed 12, survived 0 | 2956cc163a95fb39 at fc48ced8435e |
| BG1305 | agent-adf490d3cbadd4efb | 2026-11-12 | TRUE 7, FALSE 0, UNVERIFIABLE 2 | killed 6, survived 0 | 16a3d012c8c3d579 at fc48ced8435e |
| BG1336 | agent-a668b032939040db2 | 2026-11-12 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | ea2cb7a32f7883fa at 35b9a7886289 |
| BG1337 | agent-a668b032939040db2 | 2026-11-12 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 9f3b7818ac0c032b at 35b9a7886289 |
| BG1330 | agent-a668b032939040db2 | 2026-11-12 | TRUE 15, FALSE 0, UNVERIFIABLE 1 | killed 18, survived 1 | c2e386c92148af41 at 35b9a7886289 |
| BG1005 | agent-a9fa24d46c9d84862 | 2026-11-13 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 93794866a399c3cf at b1befc660041 |
| BG1009 | agent-a9fa24d46c9d84862 | 2026-11-13 | TRUE 10, FALSE 0, UNVERIFIABLE 1 | killed 9, survived 0 | 418583901643afe5 at b1befc660041 |
| BG0991 | agent-a9fa24d46c9d84862 | 2026-11-13 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | a4554680f02228f0 at b1befc660041 |
| BG1262 | agent-a74f98449efe5cabd | 2026-11-13 | TRUE 17, FALSE 0, UNVERIFIABLE 1 | killed 8, survived 0 | 705a48a350ce1518 at 15e3f9989bf2 |
| BG1261 | agent-a74f98449efe5cabd | 2026-11-13 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | f1dc35b52aaa9a42 at 15e3f9989bf2 |
| BG1279 | agent-ab262b595414727bb | 2026-11-13 | TRUE 6, FALSE 0, UNVERIFIABLE 1 | killed 3, survived 1 | 7aadc7707ccf4d49 at 5b0db1f851f6 |
| BG1331 | agent-ab262b595414727bb | 2026-11-13 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 2 | bfc9a1f668c02dbb at 5b0db1f851f6 |
| BG1339 | agent-a34d2d7b8d5153007 | 2026-11-13 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 1 | d45f68f22ab68880 at d1332bebcc27 |
| BG1344 | agent-a34d2d7b8d5153007 | 2026-11-13 | TRUE 7, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 1 | 22c3f07ad1fab610 at d1332bebcc27 |
| BG1372 | agent-a93ebdfdb0401bab2 | 2026-11-13 | TRUE 11, FALSE 0, UNVERIFIABLE 1 | none - no test declared | 82a1af1eb43c4b3f at 0851f78fba98 |
| BG1009 | agent-a99ce8678309e0a6f | 2026-11-13 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 3 | e9c04f06bb726794 at 62ef7fad4358 |
| BG1005 | agent-a99ce8678309e0a6f | 2026-11-13 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 2 | 39f93d41e2d7f6cc at 62ef7fad4358 |
| BG1420 | agent-adce72e294283f566 | 2026-11-13 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 2 | f8f9109cea096609 at 92c84b1008b8 |
| BG1420 | agent-ae14dd817e5f2d813 | 2026-11-13 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | e843b5f99bf5bd30 at 1caffe6db79e |
| BG1391 | agent-a19d55895069cc955 | 2026-11-14 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 6aa9570f6179c8be at c41f87aca305 |
| BG1393 | agent-a19d55895069cc955 | 2026-11-14 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 1 | 9c85bc923508dfbd at c41f87aca305 |
| US0992 | agent-ac886cc0a898c1f84 | 2026-11-14 | TRUE 20, FALSE 0, UNVERIFIABLE 1 | killed 20, survived 1 | 18bb2f3878e3e106 at 0993241e731f |
| BG1425 | agent-a229c275ee83f4d31 | 2026-11-15 | TRUE 22, FALSE 0, UNVERIFIABLE 1 | killed 19, survived 0 | 7669998386caa2b9 at 5a09e949877f |
| BG1397 | agent-aa781dcb6895f9b7d | 2026-11-15 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 1 | 04c0ddb7abb78239 at 93db614da828 |
| BG1394 | agent-aa781dcb6895f9b7d | 2026-11-15 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 1 | eae3b7777e6b313d at 93db614da828 |
| US1152 | agent-ae06ac928725de915 | 2026-11-15 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 2 | 4f83c7e932424092 at fbacb19b53c4 |
| US0992 | agent-a46bdba1c484ea7f7 | 2026-11-15 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 1 | f34c691450cc19e2 at 9440273fd2e6 |
| US1155 | agent-a6eab1e6fb86c7926 | 2026-11-15 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | a7f026bff17253c3 at 654f65324b2d |
| US1156 | agent-a6eab1e6fb86c7926 | 2026-11-15 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | c649686795bb9653 at 654f65324b2d |
| BG1019 | agent-a0d83e28ea0110a12 | 2026-11-15 | TRUE 21, FALSE 0, UNVERIFIABLE 1 | killed 10, survived 0 | a319900a213e7462 at da2cbec864d5 |
| BG1268 | agent-a79477da0f30548b4 | 2026-11-15 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 1 | 119d244084992d85 at 8cebc5ae43c1 |
| US0993 | agent-a21379cd20e1a3398 | 2026-11-15 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 1 | 5d745608faa4930f at bc0ada9b4c27 |
| US0996 | agent-a21379cd20e1a3398 | 2026-11-15 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 3 | ffa14fa80bea3591 at bc0ada9b4c27 |
| US1155 | agent-a96e7a387904d87c8 | 2026-11-15 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 06438fdd83d3792f at bd4604ab6615 |
| US1156 | agent-a96e7a387904d87c8 | 2026-11-15 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 1 | f2b87897f15dc86c at bd4604ab6615 |
| US0994 | agent-a9af9dd8ad4131f9d | 2026-11-15 | TRUE 19, FALSE 0, UNVERIFIABLE 1 | killed 10, survived 0 | c84cf414e2373656 at 02516faf5ce5 |
| US0995 | agent-a9af9dd8ad4131f9d | 2026-11-15 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 1 | 7b5b72478e402ada at 02516faf5ce5 |
| US0999 | agent-a2bf98fa70dee7e3b | 2026-11-15 | TRUE 13, FALSE 0, UNVERIFIABLE 1 | killed 13, survived 0 | f8e4a8169c7a9c25 at 38f8a800b6bc |
| BG1439 | agent-af8d52d9d612f11e5 | 2026-11-15 | TRUE 22, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 053f30b222d3f3fd at ad308a735031 |
| US0995 | agent-a82f190b246e7d558 | 2026-11-15 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 0aed2005c92c0b12 at 22921fa811ae |
| US1150 | agent-a6db323e515448007 | 2026-11-15 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | d6dd643e29b33ec9 at 3e0fb411f0e9 |
| US1151 | agent-a6db323e515448007 | 2026-11-15 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | d3437c4472cffe0d at 3e0fb411f0e9 |
| BG1442 | agent-aafa72bb967c418b8 | 2026-11-15 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | e5dab239993bfdfe at f155c529e6b4 |
| BG1441 | agent-aafa72bb967c418b8 | 2026-11-15 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 25db1c0be7651275 at f155c529e6b4 |
| US1153 | agent-ab3e7f9d07c70280f | 2026-11-15 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 18ad4de370b03352 at 24fb01008edd |
| US1154 | agent-ab3e7f9d07c70280f | 2026-11-15 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 34cc2efe3f18445b at 24fb01008edd |
| US1154 | agent-afc49710ee7fa674a | 2026-11-15 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 1 | c08a3a562953ed1f at e657560b35ce |
| BG1437 | agent-aafafd38780b86f62 | 2026-11-15 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 1 | 69403fa10e4bfde4 at 2fac2fdfd37d |
| BG1445 | agent-aafafd38780b86f62 | 2026-11-15 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 2 | 3f30d6687736829e at 2fac2fdfd37d |
| US1157 | agent-a01cf57063a7495e1 | 2026-11-15 | TRUE 13, FALSE 0, UNVERIFIABLE 2 | killed 15, survived 0 | 1d552334651069fb at ef4d25e2c0ae |
| US1158 | agent-a01cf57063a7495e1 | 2026-11-15 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 2 | 660c05cf5dc7e659 at ef4d25e2c0ae |
| US1061 | agent-a7fec24ddc3b52893 | 2026-11-15 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 1 | bd3d8351ef4b6112 at 01e3aa92b85e |
| US1062 | agent-a7fec24ddc3b52893 | 2026-11-15 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 1 | a96d4827f9d6f4f0 at 01e3aa92b85e |
| US1159 | agent-a07112df881a20581 | 2026-11-15 | TRUE 17, FALSE 0, UNVERIFIABLE 2 | killed 14, survived 0 | a02a9145bde738c1 at a805cec77643 |
| US1058 | agent-a8d7bb2339263220d | 2026-11-15 | TRUE 26, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | 03ead1b0e545ec80 at 2766fda51a6f |
| US1059 | agent-a8d7bb2339263220d | 2026-11-15 | TRUE 14, FALSE 0, UNVERIFIABLE 1 | killed 10, survived 1 | d60750cfd3ed20c8 at 2766fda51a6f |
| US1064 | agent-ad6b0b9722170a11f | 2026-11-15 | TRUE 25, FALSE 0, UNVERIFIABLE 1 | killed 22, survived 2 | 3dab770acd67ad78 at 3ee13b96c40c |
| US1058 | agent-afbd3d2a94a3f7d31 | 2026-11-15 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 2 | a2848b8de53c1042 at 75ba6de1177f |
| US1067 | agent-ab1d471939efa7584 | 2026-11-15 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 2fbbfc9c18625a58 at 2fc73a9954f8 |
| US1068 | agent-ab1d471939efa7584 | 2026-11-15 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 1 | 72bf03e282a50f85 at 2fc73a9954f8 |
| US1064 | agent-acb2995c1e1263575 | 2026-11-15 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | d0eca8dae5c0d2b9 at e8e66f8db104 |
| US1065 | agent-abfd6bdd803be5a0c | 2026-11-15 | TRUE 19, FALSE 0, UNVERIFIABLE 1 | killed 10, survived 1 | dee74ebffb71cc41 at fb36836ac8e3 |
| US1066 | agent-abfd6bdd803be5a0c | 2026-11-15 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 2 | a944520273cf6682 at fb36836ac8e3 |
| BG1459 | agent-abfd6bdd803be5a0c | 2026-11-15 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 2be7761112222bae at fb36836ac8e3 |
| BG1460 | agent-a4808b05ebc12143e | 2026-11-15 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 3 | adaf8e3c644c33ef at 61be40f32179 |
| US1067 | agent-a295af853eb4456e9 | 2026-11-15 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 1 | 924ef78137d95397 at 9ebfb69288a1 |
| US1068 | agent-a295af853eb4456e9 | 2026-11-15 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 278354ee0d016b9c at 9ebfb69288a1 |
| US1065 | agent-adaf7b272447a856c | 2026-11-15 | TRUE 11, FALSE 0, UNVERIFIABLE 1 | killed 7, survived 1 | 7d5cda78c9b0be1c at 8207a961bf65 |
| BG1468 | agent-adaf7b272447a856c | 2026-11-15 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 6ab0e4e9cb5b2f58 at 8207a961bf65 |
| BG1469 | agent-adaf7b272447a856c | 2026-11-15 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | c6e451c9860bb1cd at 8207a961bf65 |
| BG1471 | agent-adaf7b272447a856c | 2026-11-15 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 2 | 6623127d8fb9e957 at 8207a961bf65 |
| BG1471 | agent-a9f0da518ea618ee8 | 2026-11-15 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | bf463cc4f1b3d322 at 7675c0e8f633 |
| BG1396 | agent-a8f2ff5f422f5b5a0 | 2026-11-15 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 2 | aef1f634a7505d6a at f446773f55fd |
| BG1395 | agent-a8f2ff5f422f5b5a0 | 2026-11-15 | TRUE 10, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 2 | 65fae08a5aa95671 at f446773f55fd |
| BG1474 | agent-a5d16abf808e48075 | 2026-11-15 | TRUE 11, FALSE 0, UNVERIFIABLE 1 | killed 8, survived 2 | 664fc5b717d320b9 at d6ced7681e1b |
| US1162 | agent-ab62d4c7b75ac6a25 | 2026-11-15 | TRUE 13, FALSE 0, UNVERIFIABLE 1 | killed 12, survived 1 | ccdabdeeb2a5f10f at 42252df76c39 |
| US1163 | agent-ab62d4c7b75ac6a25 | 2026-11-15 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 94739cbee7fe7518 at 42252df76c39 |
| US1165 | agent-a3931a1ac224b5f44 | 2026-11-15 | TRUE 16, FALSE 0, UNVERIFIABLE 1 | killed 15, survived 1 | 8ffb4abfd6aa9b91 at d8a805f872d5 |
| BG1260 | agent-a3931a1ac224b5f44 | 2026-11-15 | TRUE 7, FALSE 0, UNVERIFIABLE 1 | killed 10, survived 0 | 511f6bdd14c9d677 at d8a805f872d5 |
| US1160 | agent-aaae06d487ff24e50 | 2026-11-15 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 1 | bcca1d2437e7e319 at 1773ef2ae524 |
| US1161 | agent-aaae06d487ff24e50 | 2026-11-15 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 1 | 3a52f5d13f2de591 at 1773ef2ae524 |
| US1160 | agent-a5d45d358c8372b91 | 2026-11-15 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 5721adffeb4e57c2 at 9bda89a1f921 |
| BG1478 | agent-a69c2039f627b67fe | 2026-11-15 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 5fa03323bc39f733 at 92e59e38c197 |
| BG1480 | agent-a69c2039f627b67fe | 2026-11-15 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 089b17e73ba9525a at 92e59e38c197 |
| BG1479 | agent-a69c2039f627b67fe | 2026-11-15 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | f22378bb0f8f147a at 92e59e38c197 |
| BG1484 | agent-a69c2039f627b67fe | 2026-11-15 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 14b4c748626220cf at 92e59e38c197 |
| US1166 | agent-a22849a350e755137 | 2026-11-15 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 0 | 84366f6d9a4a9483 at d2ea7fd61e44 |
| BG0998 | agent-a22849a350e755137 | 2026-11-15 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 2 | 32bac924c49ce7c1 at d2ea7fd61e44 |
| BG1177 | agent-aa35a6faeaf0dfeae | 2026-11-15 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 1 | 7ab86bc6920a62ff at fdc17fbc4c51 |
| US1164 | agent-aa35a6faeaf0dfeae | 2026-11-15 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 25, survived 1 | e91b76a218056452 at fdc17fbc4c51 |
| US1169 | agent-a5c26d9bf7b31b07e | 2026-11-15 | TRUE 14, FALSE 0, UNVERIFIABLE 1 | killed 20, survived 0 | 5c387379c9f130da at 5f476db7c3a8 |
| BG0947 | agent-a5c26d9bf7b31b07e | 2026-11-15 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 3e803ee8c423eefd at 5f476db7c3a8 |
| US1169 | agent-a7e557204f6fdf70b | 2026-11-16 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | c06417da6f7c1db4 at 75d275c0429e |
| BG1489 | agent-a2158982cc47dbbcb | 2026-11-16 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 04d83bdde8c08f26 at 2cfd66c73d90 |
| US1167 | agent-a0ba5f486e4f11944 | 2026-11-16 | TRUE 17, FALSE 0, UNVERIFIABLE 1 | killed 14, survived 0 | 1ceb15977a5ca108 at c012bc8e8ee8 |
| US1167 | agent-a172c18c7dccb0e5b | 2026-11-16 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 591e070472af206b at e001d1d7af17 |
| BG1494 | agent-a3a1e33594f18b294 | 2026-11-16 | TRUE 7, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 0 | 38ce600299535532 at b80bb0af4d1e |
| BG1487 | agent-a3a1e33594f18b294 | 2026-11-16 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 082024015e9c5039 at b80bb0af4d1e |
| BG1493 | agent-ae0eddb7a4a155326 | 2026-11-16 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | e5f225e5e5ea6e11 at e82e4cb8c651 |
| US1170 | agent-a757c829da0be638c | 2026-11-16 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | f686b2a54f565fea at 88b1fc6f247d |
| US1172 | agent-a363ce8a4aebd626b | 2026-11-16 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 79f01b31e68f8a9c at 549a6ba79ba0 |
| US1171 | agent-ae16b5e59e84e497e | 2026-11-16 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 1151ee0ec70ea5d8 at 9673d999c7ce |
| US1173 | agent-aec412120a0fd965c | 2026-11-16 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | e5002cdef448753b at 9fa295586fad |
| BG1501 | agent-aec412120a0fd965c | 2026-11-16 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 1 | 786db3eba2bd65a6 at 9fa295586fad |
| BG1501 | agent-a232a9a807062f8c2 | 2026-11-16 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 397cdc13ccdec5df at 2e4aa305b54a |
| US1173 | agent-a232a9a807062f8c2 | 2026-11-16 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | c30bfce43c412957 at 2e4aa305b54a |
| BG1498 | agent-a7c71263f42498c21 | 2026-11-16 | TRUE 21, FALSE 0, UNVERIFIABLE 1 | killed 9, survived 0 | 5782819cc8b9699d at 06574db5916b |
| BG1503 | agent-a0ab399d25656cd7f | 2026-11-16 | TRUE 23, FALSE 0, UNVERIFIABLE 2 | killed 10, survived 3 | abf3f88fc349f849 at 2e5c6027c18e |
| BG1506 | orchestrator | 2026-11-16 | TRUE 5, FALSE 0, UNVERIFIABLE 1 | killed 2, survived 1 | 4f623464cfa51479 at aa73db00f7ad |
| US1314 | agent-a0ba62cbe75da8de9 | 2026-11-17 | TRUE 31, FALSE 0, UNVERIFIABLE 2 | killed 14, survived 2 | 4d009ef8c1290047 at 795192279f6f |
| BG1524 | agent-aae6fc6aae5704cc8 | 2026-11-17 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 1 | a6f16a697fb3f666 at cb445223ec26 |
| US1292 | agent-aae6fc6aae5704cc8 | 2026-11-17 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | c496978979111c88 at cb445223ec26 |
| BG1523 | agent-a09a464012414bd6c | 2026-11-18 | TRUE 21, FALSE 0, UNVERIFIABLE 2 | killed 10, survived 1 | ba62919cd5898627 at b10e40aebc95 |
| BG1519 | agent-ae79e79ffece33151 | 2026-11-18 | TRUE 24, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 2 | 80788497f9fd8660 at 85b797868dd8 |
| BG1521 | agent-ae79e79ffece33151 | 2026-11-18 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 2 | 4d04b13c03132759 at 85b797868dd8 |
| BG1522 | agent-ae79e79ffece33151 | 2026-11-18 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 9dfaf2f2af424a9b at 85b797868dd8 |
| BG1507 | agent-a28646348c63599cf | 2026-11-18 | TRUE 19, FALSE 0, UNVERIFIABLE 1 | killed 13, survived 1 | 88fda4bfc80d8445 at defb29b0c9ef |
| BG1520 | agent-a28646348c63599cf | 2026-11-18 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 350e006fa0aaab9a at defb29b0c9ef |
| US1290 | agent-a28646348c63599cf | 2026-11-18 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 625822d552db0e17 at defb29b0c9ef |
| US1291 | agent-a28646348c63599cf | 2026-11-18 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | cc0e2b98483ff7d2 at defb29b0c9ef |
| BG1518 | agent-ab106154513e30497 | 2026-11-18 | TRUE 22, FALSE 0, UNVERIFIABLE 1 | killed 20, survived 0 | 58047e2a543716b2 at 566cb149b7a4 |
| US1293 | agent-a9092a87259ca0d56 | 2026-11-18 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 21, survived 1 | bf5175c7d3c452b9 at 10690f8a385d |
| BG1519 | agent-acaf624f0b3a41145 | 2026-11-18 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 02bfc6bd8c1c9284 at 3777e27e1c1b |
| US1290 | agent-a5bcccb1676e852ea | 2026-11-18 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 65449da79301431e at af624011cc7d |
| BG1507 | agent-a5bcccb1676e852ea | 2026-11-18 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 0d9d34a615f1f1e6 at af624011cc7d |
| BG1520 | agent-a5bcccb1676e852ea | 2026-11-18 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | ba3ada594edfc560 at af624011cc7d |
| US1293 | agent-a1883eb80cca44314 | 2026-11-18 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 1 | ca934d22a9d0fdc4 at ad6e730e8c70 |
| BG1579 | agent-ae9d2789730bc5c77 | 2026-11-18 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 0441b9094c94fefd at d45984d26ca5 |
| BG1580 | agent-ae9d2789730bc5c77 | 2026-11-18 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 1 | 1a3390a782ace836 at d45984d26ca5 |
| US1313 | agent-af36c11ffbc879c26 | 2026-11-18 | TRUE 22, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 4 | 8257364d70e2fb0e at 4ed7d225516c |
| BG1586 | agent-a9d7ae4ddac135dd5 | 2026-11-18 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 3 | 89a316a6904427d8 at 9925e144c49e |
| US1321 | Dani Okafor (engineering) | 2026-11-18 | TRUE 26, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 1 | c3c0a276808202f6 at 42fc6eb5dd31 |
| US1316 | agent-a7cf0178c200b9e9b | 2026-11-18 | TRUE 29, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 1 | c705af597cb91a5f at fd0f3357d2e4 |
| US1317 | agent-adf464901f9fa8e86 | 2026-11-18 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | killed 45, survived 1 | 78998838835940d3 at fbdb7b10ea2a |
| US1321 | agent-a8e45ac39c9be34f6 | 2026-11-18 | TRUE 33, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 1 | 3795437481d75113 at f1454a8436c4 |
| US1316 | agent-a77dab0c350fa2fb0 | 2026-11-18 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 21, survived 3 | e556b21a63595994 at 3efaa33a27b5 |
| US1318 | agent-a93e747b84dcf86c1 | 2026-11-18 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 21, survived 1 | a032f2aa09b18f32 at fbcd29836829 |
| US1315 | agent-ada1ca22b1cf79021 | 2026-11-18 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 355bc3a9c5981bfa at 3b7af36260df |
| US1319 | agent-ada1ca22b1cf79021 | 2026-11-18 | TRUE 12, FALSE 0, UNVERIFIABLE 1 | killed 14, survived 0 | b3f3ef45674cba75 at 3b7af36260df |
| US1320 | agent-ada1ca22b1cf79021 | 2026-11-18 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | a168833d2dcf7a7d at 3b7af36260df |
| US1320 | agent-a9b3b498ad672b0eb | 2026-11-18 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | killed 27, survived 0 | 3cf5de6688a6f52a at bcf94ac3f1fc |
| BG1599 | agent-a97495638d9589aea | 2026-11-18 | TRUE 24, FALSE 0, UNVERIFIABLE 1 | killed 17, survived 0 | 0b44fd8ea691652e at ae7d826f3f40 |
| US1236 | Dani Okafor (engineering) | 2026-11-19 | TRUE 16, FALSE 0, UNVERIFIABLE 1 | killed 16, survived 2 | 2f54643a461c4cfe at ff6ceac9ed47 |
| US1237 | Dani Okafor (engineering) | 2026-11-19 | TRUE 11, FALSE 0, UNVERIFIABLE 2 | killed 12, survived 0 | 0b221e8f29c6732a at ff6ceac9ed47 |
| US1238 | Dani Okafor (engineering) | 2026-11-19 | TRUE 33, FALSE 0, UNVERIFIABLE 1 | killed 19, survived 0 | c3ccaee2c783ccbd at ff6ceac9ed47 |
| US1200 | Dani Okafor (engineering) | 2026-11-19 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 1 | 12ae345a05fba384 at 401cc46459b1 |
| BG1605 | Dani Okafor (engineering) | 2026-11-19 | TRUE 12, FALSE 0, UNVERIFIABLE 1 | killed 7, survived 1 | c42692bc2d55aecb at 77980b8a365e |
| BG1607 | Dani Okafor (engineering) | 2026-11-19 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | b584bea4b33e8021 at 77980b8a365e |
| US1195 | Dani Okafor (engineering) | 2026-11-19 | TRUE 13, FALSE 0, UNVERIFIABLE 1 | killed 12, survived 0 | 6e398b362db59280 at 77980b8a365e |
| US1192 | Dani Okafor (engineering) | 2026-11-19 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 031ca32e833b9db5 at e61656dac065 |
| US1193 | Dani Okafor (engineering) | 2026-11-19 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 1 | a144d279d397a627 at e61656dac065 |
| US1238 | Dani Okafor (engineering) | 2026-11-19 | TRUE 26, FALSE 0, UNVERIFIABLE 1 | killed 9, survived 4 | 9e72f93a9ae1ebce at 89adc9d56fac |
| US1196 | Dani Okafor (engineering) | 2026-11-19 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | f6d817e8e22eadfd at ca56672c0369 |
| US1197 | Dani Okafor (engineering) | 2026-11-19 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 760bafe8003fe58f at ca56672c0369 |
| US1198 | Dani Okafor (engineering) | 2026-11-19 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 871212997bd0bc59 at ca56672c0369 |
| US1192 | Dani Okafor (engineering) | 2026-11-19 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 3 | b402d1f95fcc7825 at ca56672c0369 |
| US1201 | Dani Okafor (engineering) | 2026-11-19 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | cebdae42721f33dd at 83262e4ec591 |
| US1202 | Dani Okafor (engineering) | 2026-11-19 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 49768f9431910e9d at 83262e4ec591 |
| BG1622 | Dani Okafor (engineering) | 2026-11-19 | TRUE 16, FALSE 0, UNVERIFIABLE 2 | killed 6, survived 2 | d6be251e018f1c40 at 83262e4ec591 |
| US1196 | Dani Okafor (engineering) | 2026-11-19 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | bbca909403497e20 at 181dcb1c47ac |
| US1197 | Dani Okafor (engineering) | 2026-11-19 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 3d31f4c0d201fe8d at 181dcb1c47ac |
| US1198 | Dani Okafor (engineering) | 2026-11-19 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 5bab1af9c4fbe8f0 at 181dcb1c47ac |
| US1201 | Dani Okafor (engineering) | 2026-11-19 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | dc05af0a05b280fe at b77dd50e5bfb |
| US1202 | Dani Okafor (engineering) | 2026-11-19 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 76d6a477c47a1c06 at b77dd50e5bfb |
| BG1525 | Dani Okafor (engineering) | 2026-11-19 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | f1b7454fae8eac7a at 6d3cd7e6d36c |
| BG1526 | Dani Okafor (engineering) | 2026-11-19 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 316324acd87812b8 at 6d3cd7e6d36c |
| BG1516 | Dani Okafor (engineering) | 2026-11-19 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 180eab19ca6decfb at 6d3cd7e6d36c |
| BG1517 | Dani Okafor (engineering) | 2026-11-19 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 9043881656e2780b at 6d3cd7e6d36c |
| BG1529 | Dani Okafor (engineering) | 2026-11-19 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | f39ade0aae07b9cc at 6d3cd7e6d36c |
| BG1530 | Dani Okafor (engineering) | 2026-11-19 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | d050101ba085ab10 at 6d3cd7e6d36c |
| BG1531 | Dani Okafor (engineering) | 2026-11-19 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 3cb35192241c49d3 at 6d3cd7e6d36c |
| BG1533 | Dani Okafor (engineering) | 2026-11-19 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 5aca4c149ef08720 at 6d3cd7e6d36c |
| BG1527 | Dani Okafor (engineering) | 2026-11-19 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 30174c6f419afe31 at 6d3cd7e6d36c |
| BG1528 | Dani Okafor (engineering) | 2026-11-19 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 09d1d5b7a02eb96b at 6d3cd7e6d36c |
| BG1162 | Dani Okafor (engineering) | 2026-11-19 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 8af757ddd94c27c1 at 6d3cd7e6d36c |
| BG1168 | Dani Okafor (engineering) | 2026-11-19 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 1 | c224eef3366e1642 at 6d3cd7e6d36c |
| BG1180 | Dani Okafor (engineering) | 2026-11-19 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | e567f39a7a407ad3 at 6d3cd7e6d36c |
| BG1553 | Dani Okafor (engineering) | 2026-11-19 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | e97dd97e101a1d9d at 6d3cd7e6d36c |
| BG1554 | Dani Okafor (engineering) | 2026-11-19 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 4c0482179099a58d at 6d3cd7e6d36c |
| BG1555 | Dani Okafor (engineering) | 2026-11-19 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | cfc62fe85694215a at 6d3cd7e6d36c |
| BG1543 | Dani Okafor (engineering) | 2026-11-19 | TRUE 17, FALSE 0, UNVERIFIABLE 1 | killed 14, survived 0 | 7f08579f46dd93b0 at 2c4dfa8ae9e9 |
| BG1546 | Dani Okafor (engineering) | 2026-11-19 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 8e393e9d68b398be at 2c4dfa8ae9e9 |
| BG1547 | Dani Okafor (engineering) | 2026-11-19 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 7fa8f78e179e7fc0 at 2c4dfa8ae9e9 |
| US1296 | Dani Okafor (engineering) | 2026-11-19 | TRUE 14, FALSE 0, UNVERIFIABLE 3 | killed 12, survived 0 | 6cdd49e509e6cef7 at 2c4dfa8ae9e9 |
| BG1631 | Dani Okafor (engineering) | 2026-11-19 | TRUE 8, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 1 | 8284971beee08eab at 2c4dfa8ae9e9 |
| BG1632 | Dani Okafor (engineering) | 2026-11-19 | TRUE 9, FALSE 0, UNVERIFIABLE 1 | killed 5, survived 1 | 993e0482c657c4f5 at 2c4dfa8ae9e9 |
| US1297 | Dani Okafor (engineering) | 2026-11-19 | TRUE 46, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 1 | 81de81b7630aa24a at 2c4dfa8ae9e9 |
| US1298 | Dani Okafor (engineering) | 2026-11-19 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 23cc55568d40cf79 at 2c4dfa8ae9e9 |
| BG1633 | Dani Okafor (engineering) | 2026-11-19 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 1 | e0b94b50a064982f at 2c4dfa8ae9e9 |
| BG1525 | Dani Okafor (engineering) | 2026-11-20 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 6c271795c56fab93 at 44d85d3511ce |
| BG1180 | Dani Okafor (engineering) | 2026-11-20 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 0851a2141da86530 at 44d85d3511ce |
| BG1553 | Dani Okafor (engineering) | 2026-11-20 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | a9ab29a5d606fdf4 at 44d85d3511ce |
| BG1543 | Dani Okafor (engineering) | 2026-11-20 | TRUE 15, FALSE 0, UNVERIFIABLE 2 | killed 9, survived 2 | defaafa572a74c4f at bda739d427f8 |
| BG1634 | Dani Okafor (engineering) | 2026-11-20 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 1 | 4241948cc86f336b at bda739d427f8 |
| BG1516 | Dani Okafor (engineering) | 2026-11-20 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 331b81653f8d3c30 at 6aee7a425fe7 |
| BG1517 | Dani Okafor (engineering) | 2026-11-20 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 2b7a9d6fd983dbc3 at 6aee7a425fe7 |
| BG1531 | Dani Okafor (engineering) | 2026-11-20 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | d6eb3e9d76b6c547 at 6aee7a425fe7 |
| BG1096 | Dani Okafor (engineering) | 2026-11-20 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | c7c3cb4f30b7d467 at 6aee7a425fe7 |
| BG1556 | Dani Okafor (engineering) | 2026-11-20 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 7ac734e7d233e500 at 6aee7a425fe7 |
| BG1557 | Dani Okafor (engineering) | 2026-11-20 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | d8a5e3255571290e at 6aee7a425fe7 |
| BG1565 | Dani Okafor (engineering) | 2026-11-20 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | d7c2b5bb4e31c5a2 at 6aee7a425fe7 |
| BG1621 | Dani Okafor (engineering) | 2026-11-20 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 0817acc027c4ae1f at 6aee7a425fe7 |
| US1299 | Dani Okafor (engineering) | 2026-11-20 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 64bb20f412e26afd at 6aee7a425fe7 |
| BG1644 | Dani Okafor (engineering) | 2026-11-20 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 1 | 441a9664f73de599 at 682c34696387 |
| US1299 | Dani Okafor (engineering) | 2026-11-20 | TRUE 15, FALSE 0, UNVERIFIABLE 1 | killed 12, survived 0 | ff4292172598729f at 2aa31057067e |
| BG1647 | Dani Okafor (engineering) | 2026-11-20 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 1 | 619c9c755f3085bf at 4571566966d7 |
| BG1015 | Dani Okafor (engineering) | 2026-11-20 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | e41aab3430c908c5 at 475820d79bbd |
| BG1472 | Dani Okafor (engineering) | 2026-11-20 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | d9b349a0de187c34 at 475820d79bbd |
| BG1536 | Dani Okafor (engineering) | 2026-11-20 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 851a5b5d55d18282 at 475820d79bbd |
| US1039 | Dani Okafor (engineering) | 2026-11-20 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 02ac284d2c34c768 at a011a415bb36 |
| US1046 | Dani Okafor (engineering) | 2026-11-20 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | c07ac0aa33c10e03 at a011a415bb36 |
| BG1535 | Dani Okafor (engineering) | 2026-11-20 | TRUE 5, FALSE 0, UNVERIFIABLE 1 | killed 6, survived 0 | 8a8667e20507b099 at a011a415bb36 |
| BG1002 | Dani Okafor (engineering) | 2026-11-20 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 7336d8faad0ebb68 at a011a415bb36 |
| US1036 | Dani Okafor (engineering) | 2026-11-20 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | 1ebd0548497ba370 at b4bd2392c11c |
| US1052 | Dani Okafor (engineering) | 2026-11-20 | TRUE 20, FALSE 0, UNVERIFIABLE 2 | killed 17, survived 0 | ed1b551ad3866656 at ff97be63c73c |
| BG1655 | Dani Okafor (engineering) | 2026-11-20 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 33194c0a9ece2d5e at ff97be63c73c |
| US1040 | Dani Okafor (engineering) | 2026-11-20 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | 1a28dc73fc21b617 at 96f53a41ff7a |
| US1054 | Dani Okafor (engineering) | 2026-11-20 | TRUE 22, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 1 | b86d6f012df25132 at c6af0e052df1 |
| US1053 | Dani Okafor (engineering) | 2026-11-20 | TRUE 23, FALSE 0, UNVERIFIABLE 1 | killed 19, survived 0 | 1aaf574951b64b09 at 850b1c4d9ba5 |
| BG1655 | Dani Okafor (engineering) | 2026-11-20 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 0e3d600e0794a5d9 at cfb2a4fd028f |
| BG1660 | Dani Okafor (engineering) | 2026-11-20 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 35bb08c56aea9842 at b730b6c7fefa |
| BG1663 | Dani Okafor (engineering) | 2026-11-20 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 5be8757e3fca42c4 at 28b067c9435e |
| US1055 | Dani Okafor (engineering) | 2026-11-20 | TRUE 37, FALSE 0, UNVERIFIABLE 0 | killed 26, survived 0 | 1d85697b740c816e at b30aa99954cb |
| US1055 | Dani Okafor (engineering) | 2026-11-20 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | cbe5a62d7f6f0cc5 at 1f3047e3e65a |
| US1322 | Dani Okafor (engineering) | 2026-11-20 | TRUE 9, FALSE 0, UNVERIFIABLE 1 | killed 14, survived 0 | b60d21a0071716f0 at 63f0e65c51b8 |
| US1056 | Dani Okafor (engineering) | 2026-11-20 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | b2dfb8a45637675b at 63f0e65c51b8 |
| US1057 | Dani Okafor (engineering) | 2026-11-20 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 1 | daf1adf53dc090a1 at 63f0e65c51b8 |
| BG1664 | Dani Okafor (engineering) | 2026-11-20 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 1cdd0af865dce281 at 63f0e65c51b8 |
| US1056 | Dani Okafor (engineering) | 2026-11-20 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 1 | 3dae756577b19995 at 95eb3f92b338 |
| US1057 | Dani Okafor (engineering) | 2026-11-20 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 25, survived 0 | 62c23ef3344f7fe5 at 95eb3f92b338 |
| US1322 | Dani Okafor (engineering) | 2026-11-20 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 8f2f97d89e6c3b53 at 95eb3f92b338 |
| BG0961 | Dani Okafor (engineering) | 2026-11-21 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 62e654e9dacaea66 at a01317169922 |
| BG1023 | Dani Okafor (engineering) | 2026-11-21 | TRUE 16, FALSE 0, UNVERIFIABLE 1 | killed 13, survived 0 | 987045401bf1d626 at a01317169922 |
| BG1534 | Dani Okafor (engineering) | 2026-11-21 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 1 | 5424164a42e931e8 at a01317169922 |
| BG0985 | Dani Okafor (engineering) | 2026-11-21 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | b7e474998f7972e8 at 74436b8b3190 |
| BG1021 | Dani Okafor (engineering) | 2026-11-21 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 881328451ebaf413 at 74436b8b3190 |
| BG1051 | Dani Okafor (engineering) | 2026-11-21 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 965f5b282d569577 at 74436b8b3190 |
| BG1058 | Dani Okafor (engineering) | 2026-11-21 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 2ec2c803d9ac4ad9 at 74436b8b3190 |
| BG1107 | Dani Okafor (engineering) | 2026-11-21 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 9a6e670655f4201b at 74436b8b3190 |
| BG1582 | Dani Okafor (engineering) | 2026-11-21 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 0b78a22adb71a84d at 74436b8b3190 |
| BG1590 | Dani Okafor (engineering) | 2026-11-21 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 2c7deb5ed3bc893d at 74436b8b3190 |
| BG0954 | Dani Okafor (engineering) | 2026-11-21 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 3cf2b370a0dd93bf at 41bdc7b0fe04 |
| BG0956 | Dani Okafor (engineering) | 2026-11-21 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 1 | b9592a588798eb87 at 41bdc7b0fe04 |
| BG1399 | Dani Okafor (engineering) | 2026-11-21 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 9cdec9edc04dc817 at 09cf0766d830 |
| BG1409 | Dani Okafor (engineering) | 2026-11-21 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 1b776c7b68c91878 at 09cf0766d830 |
| BG1413 | Dani Okafor (engineering) | 2026-11-21 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 0a25354548f1ca2f at 09cf0766d830 |
| BG1610 | Dani Okafor (engineering) | 2026-11-21 | TRUE 6, FALSE 0, UNVERIFIABLE 1 | killed 3, survived 0 | 702bedea5d75c9d8 at 09cf0766d830 |
| BG1614 | Dani Okafor (engineering) | 2026-11-21 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 10758bf0acfbf78c at 09cf0766d830 |
| BG1624 | Dani Okafor (engineering) | 2026-11-21 | TRUE 7, FALSE 0, UNVERIFIABLE 1 | killed 5, survived 0 | d2ed73ffc13d74a4 at 09cf0766d830 |
| BG1627 | Dani Okafor (engineering) | 2026-11-21 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | d0dc6cd70d031d5c at 09cf0766d830 |
| BG0961 | Dani Okafor (engineering) | 2026-11-21 | TRUE 16, FALSE 0, UNVERIFIABLE 1 | killed 15, survived 0 | 6eced398b617b329 at 67d57b454cf6 |
| BG1023 | Dani Okafor (engineering) | 2026-11-21 | TRUE 12, FALSE 0, UNVERIFIABLE 2 | killed 11, survived 0 | 1d6ec836a904d608 at 67d57b454cf6 |
| BG1534 | Dani Okafor (engineering) | 2026-11-21 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 30244e87ae217020 at 67d57b454cf6 |
| BG0954 | Dani Okafor (engineering) | 2026-11-21 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | da160f19d3d160b2 at ef61967bb60f |
| BG0956 | Dani Okafor (engineering) | 2026-11-21 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 1 | f7fa3cbf801cd1e9 at ef61967bb60f |
| BG0983 | Dani Okafor (engineering) | 2026-11-21 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | d206a3e1357abfbb at ef30c7b14e4d |
| BG0987 | Dani Okafor (engineering) | 2026-11-21 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 9aca0100be9d6593 at ef30c7b14e4d |
| BG1609 | Dani Okafor (engineering) | 2026-11-21 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | c9539ce682c9706b at ef30c7b14e4d |
| BG0981 | Dani Okafor (engineering) | 2026-11-21 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 3a1e3f1fe4f66ea5 at ef30c7b14e4d |
| BG0961 | Dani Okafor (engineering) | 2026-11-21 | TRUE 8, FALSE 0, UNVERIFIABLE 1 | killed 6, survived 0 | 6da42a3fe78ce4fc at f03ef4b45a93 |
| BG1023 | Dani Okafor (engineering) | 2026-11-21 | TRUE 5, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 0 | 8305183fc9776df8 at f03ef4b45a93 |
| BG1534 | Dani Okafor (engineering) | 2026-11-21 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 1 | a87f497acd498058 at f03ef4b45a93 |
| BG0985 | Dani Okafor (engineering) | 2026-11-21 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 3b6f98b3c9ce79f5 at b8839c73d8b0 |
| BG1107 | Dani Okafor (engineering) | 2026-11-21 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 1dfeeaca46821c55 at b8839c73d8b0 |
| BG1582 | Dani Okafor (engineering) | 2026-11-21 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 8942ffb7cb0e91e3 at b8839c73d8b0 |
| BG1590 | Dani Okafor (engineering) | 2026-11-21 | TRUE 8, FALSE 0, UNVERIFIABLE 1 | killed 6, survived 0 | aefe15be397342ba at b8839c73d8b0 |
| BG1399 | Dani Okafor (engineering) | 2026-11-21 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | d63cedae9777d7fc at 7982a8fd8840 |
| BG1409 | Dani Okafor (engineering) | 2026-11-21 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | efa3b8770d248971 at 7982a8fd8840 |
| BG1610 | Dani Okafor (engineering) | 2026-11-21 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | f249a53bf4de8a2b at 7982a8fd8840 |
| BG1614 | Dani Okafor (engineering) | 2026-11-21 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 4547f2c80bfb3e29 at 7982a8fd8840 |
| BG1624 | Dani Okafor (engineering) | 2026-11-21 | TRUE 5, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 0 | c4376889141df9d2 at 7982a8fd8840 |
| BG1627 | Dani Okafor (engineering) | 2026-11-21 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 5bb647ed262cfb13 at 7982a8fd8840 |
| BG0954 | Dani Okafor (engineering) | 2026-11-21 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 3152b82fed565267 at ed47dfd49318 |
| BG0956 | Dani Okafor (engineering) | 2026-11-21 | TRUE 8, FALSE 0, UNVERIFIABLE 1 | killed 6, survived 1 | dbd9f8286c3c8d9d at ed47dfd49318 |
| BG1470 | Dani Okafor (engineering) | 2026-11-21 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 1 | 39a301b81b443ab3 at ed47dfd49318 |
| BG0983 | Dani Okafor (engineering) | 2026-11-21 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 1 | 3bdf6d7d6498db6b at 97530826c479 |
| BG0987 | Dani Okafor (engineering) | 2026-11-21 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 8135a3f500fdff89 at 97530826c479 |
| BG1609 | Dani Okafor (engineering) | 2026-11-21 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | bcc612c87869f627 at 97530826c479 |
| BG0981 | Dani Okafor (engineering) | 2026-11-21 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 6c06bafb9ca54acc at 97530826c479 |
| BG1107 | Dani Okafor (engineering) | 2026-11-21 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 5029aedebd1a932f at 97530826c479 |
| BG1470 | Dani Okafor (engineering) | 2026-11-21 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 1 | 973614df2d2a2c04 at c70b799ef175 |
| BG1399 | Dani Okafor (engineering) | 2026-11-21 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 65dd087828a89019 at d608c8779053 |
| BG1409 | Dani Okafor (engineering) | 2026-11-21 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 5a819fc3d3395eff at d608c8779053 |
| BG1614 | Dani Okafor (engineering) | 2026-11-21 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 1 | a22fe933b9037e64 at d608c8779053 |
| BG1624 | Dani Okafor (engineering) | 2026-11-21 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 0b52653fc82a8dad at d608c8779053 |
| BG1627 | Dani Okafor (engineering) | 2026-11-21 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 49faef8690fa9703 at d608c8779053 |
| BG1609 | Dani Okafor (engineering) | 2026-11-21 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 55cc78cf022fbece at ef108745050d |
| BG1470 | Dani Okafor (engineering) | 2026-11-21 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 1 | e44c5d14076b49dd at cd58d123954e |
| BG1400 | Dani Okafor (engineering) | 2026-11-21 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | a6cfbf00caee11ed at b1d2369353ed |
| BG1406 | Dani Okafor (engineering) | 2026-11-21 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 794c4c9d480162ff at b1d2369353ed |
| BG1448 | Dani Okafor (engineering) | 2026-11-21 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | f27ee8ddd28eb2ee at b1d2369353ed |
| BG1477 | Dani Okafor (engineering) | 2026-11-21 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 6cee2d80bec35093 at b1d2369353ed |
| BG1491 | Dani Okafor (engineering) | 2026-11-21 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 07ba6431d3a8add9 at b1d2369353ed |
| BG1512 | Dani Okafor (engineering) | 2026-11-21 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 6eb3fac46a7de988 at b1d2369353ed |
| BG1539 | Dani Okafor (engineering) | 2026-11-21 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 7b4e00a12e1cb10c at b1d2369353ed |
| BG1629 | Dani Okafor (engineering) | 2026-11-21 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 1a3dcdb3ace2612b at b1d2369353ed |
| BG1406 | Dani Okafor (engineering) | 2026-11-21 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 1 | fcf7d0e311d0b7f8 at b12e9b3e84d5 |
| BG1448 | Dani Okafor (engineering) | 2026-11-21 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | e0846809b724f062 at b12e9b3e84d5 |
| BG1512 | Dani Okafor (engineering) | 2026-11-21 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | d43a7373781545b1 at b12e9b3e84d5 |
| BG1539 | Dani Okafor (engineering) | 2026-11-21 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | 9753b7f27fbb0000 at b12e9b3e84d5 |
| BG1477 | Dani Okafor (engineering) | 2026-11-21 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 1 | 95b822c0448f1018 at 77bcc66d0e02 |
| BG1629 | Dani Okafor (engineering) | 2026-11-21 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 1 | 68c9ef76cfae3776 at 77bcc66d0e02 |
| BG1400 | Dani Okafor (engineering) | 2026-11-21 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 1 | c87b975103b32698 at 77bcc66d0e02 |
| BG1491 | Dani Okafor (engineering) | 2026-11-21 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 221958b9a4608421 at 77bcc66d0e02 |
| BG1477 | Dani Okafor (engineering) | 2026-11-22 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | d8a53f2f8cd76cd1 at beaf119a5443 |
| BG1534 | Dani Okafor (engineering) | 2026-11-22 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 30, survived 1 | dbbf0a2f4e98cd01 at 663edcd12fc0 |
| BG1578 | Dani Okafor (engineering) | 2026-11-22 | TRUE 14, FALSE 0, UNVERIFIABLE 1 | killed 26, survived 1 | 814007e8aa76a1d6 at 663edcd12fc0 |
| BG0970 | Dani Okafor (engineering) | 2026-11-22 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | 6fd878c1f009b5e8 at b2f83d8b2ece |
| BG0982 | Dani Okafor (engineering) | 2026-11-22 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 1 | 4d68f2be308072b5 at b2f83d8b2ece |
| BG0999 | Dani Okafor (engineering) | 2026-11-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | bf2c8d64ae6863fa at b2f83d8b2ece |
| BG1050 | Dani Okafor (engineering) | 2026-11-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 1 | 582e18b8cf00c9e1 at b2f83d8b2ece |
| BG1108 | Dani Okafor (engineering) | 2026-11-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 6ce1efeee0776f83 at b2f83d8b2ece |
| BG1120 | Dani Okafor (engineering) | 2026-11-22 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 16b578f8906ba2cb at b2f83d8b2ece |
| BG1124 | Dani Okafor (engineering) | 2026-11-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | db2561424f0593c2 at b2f83d8b2ece |
| BG1475 | Dani Okafor (engineering) | 2026-11-22 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 7341319c90e81f00 at 8560c0b0cddf |
| BG1623 | Dani Okafor (engineering) | 2026-11-22 | TRUE 15, FALSE 0, UNVERIFIABLE 1 | killed 18, survived 0 | a6f5c1495e23ae3e at 8560c0b0cddf |
| BG1626 | Dani Okafor (engineering) | 2026-11-22 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 25361458e50557b9 at 8560c0b0cddf |
| BG1059 | Dani Okafor (engineering) | 2026-11-22 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 045f92e719c8149a at 4d46f94e7b20 |
| BG1060 | Dani Okafor (engineering) | 2026-11-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 00a727ab3d47a27d at 4d46f94e7b20 |
| BG1332 | Dani Okafor (engineering) | 2026-11-22 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | c1c3c01d237fe56c at 4d46f94e7b20 |
| BG1436 | Dani Okafor (engineering) | 2026-11-22 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 6c68ba58dae24587 at 4d46f94e7b20 |
| BG1463 | Dani Okafor (engineering) | 2026-11-22 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | e9f2fa4caca73156 at 4d46f94e7b20 |
| BG1465 | Dani Okafor (engineering) | 2026-11-22 | TRUE 4, FALSE 0, UNVERIFIABLE 1 | killed 5, survived 0 | 292abce340219385 at 4d46f94e7b20 |
| BG1482 | Dani Okafor (engineering) | 2026-11-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 21d6ea4b4b94870c at 4d46f94e7b20 |
| BG1483 | Dani Okafor (engineering) | 2026-11-22 | TRUE 9, FALSE 0, UNVERIFIABLE 1 | killed 13, survived 0 | 62b4a032eca62521 at 4d46f94e7b20 |
| BG1534 | Dani Okafor (engineering) | 2026-11-22 | TRUE 22, FALSE 0, UNVERIFIABLE 0 | killed 19, survived 0 | 5d5c33e6b4dcb435 at 97c0b4ca482f |
| BG1578 | Dani Okafor (engineering) | 2026-11-22 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 7a707a08b95bf8f8 at 97c0b4ca482f |
| BG0970 | Dani Okafor (engineering) | 2026-11-22 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 0f8500b38161c5f6 at ac68018d4917 |
| BG0982 | Dani Okafor (engineering) | 2026-11-22 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 8c5071a02dc55a42 at ac68018d4917 |
| BG0999 | Dani Okafor (engineering) | 2026-11-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 47139e370c7cc2f5 at ac68018d4917 |
| BG1108 | Dani Okafor (engineering) | 2026-11-22 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | c9cfb80f7c13dc0e at ac68018d4917 |
| BG1120 | Dani Okafor (engineering) | 2026-11-22 | TRUE 9, FALSE 0, UNVERIFIABLE 1 | killed 10, survived 0 | c685af6e8c5b9130 at ac68018d4917 |
| BG1124 | Dani Okafor (engineering) | 2026-11-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | df6bfe49ac452e0d at ac68018d4917 |
| BG1475 | Dani Okafor (engineering) | 2026-11-22 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 23, survived 0 | d1241d48fc863542 at 0bf381f8459b |
| BG1623 | Dani Okafor (engineering) | 2026-11-22 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 0 | c0dbf3aec867c887 at 0bf381f8459b |
| BG1626 | Dani Okafor (engineering) | 2026-11-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | d29065f683f3010d at 0bf381f8459b |
| BG1534 | Dani Okafor (engineering) | 2026-11-22 | TRUE 22, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 0ae7d1edab9f2f49 at ac5f808c75ac |
| BG1059 | Dani Okafor (engineering) | 2026-11-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | ead0c03c7038ded6 at 1736835cd317 |
| BG1060 | Dani Okafor (engineering) | 2026-11-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 13d23c828693087d at 1736835cd317 |
| BG1332 | Dani Okafor (engineering) | 2026-11-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | 3f48e2a7d9b84e23 at 1736835cd317 |
| BG1436 | Dani Okafor (engineering) | 2026-11-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 86ae4afc771f02f6 at 1736835cd317 |
| BG1463 | Dani Okafor (engineering) | 2026-11-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | a3a32851624941aa at 1736835cd317 |
| BG1465 | Dani Okafor (engineering) | 2026-11-22 | TRUE 6, FALSE 0, UNVERIFIABLE 2 | killed 7, survived 0 | 98f806804c3dfc26 at 1736835cd317 |
| BG1482 | Dani Okafor (engineering) | 2026-11-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 5b90e7484bd9a679 at 1736835cd317 |
| BG1483 | Dani Okafor (engineering) | 2026-11-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | 884516f62f8beb27 at 1736835cd317 |
| BG1475 | Dani Okafor (engineering) | 2026-11-22 | TRUE 24, FALSE 0, UNVERIFIABLE 0 | killed 31, survived 0 | 035e9c245c791708 at 27155e5b4632 |
| BG0999 | Dani Okafor (engineering) | 2026-11-22 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 1662acbf9c51ef53 at 249fecd288b0 |
| BG1108 | Dani Okafor (engineering) | 2026-11-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 1 | cc700bc4f4d2d555 at 249fecd288b0 |
| BG1120 | Dani Okafor (engineering) | 2026-11-22 | TRUE 7, FALSE 0, UNVERIFIABLE 1 | killed 6, survived 0 | 19e78ed1c7d227fa at 249fecd288b0 |
| BG1463 | Dani Okafor (engineering) | 2026-11-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 4789d2c21a6045ed at dfe94480fc55 |
| BG1482 | Dani Okafor (engineering) | 2026-11-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | e8932ab3662c168c at dfe94480fc55 |
| BG1483 | Dani Okafor (engineering) | 2026-11-22 | TRUE 6, FALSE 0, UNVERIFIABLE 1 | killed 3, survived 0 | fed332692634baf5 at dfe94480fc55 |
| BG1012 | Dani Okafor (engineering) | 2026-11-22 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | ddf73240f41c0fce at e80af2d5d875 |
| BG1532 | Dani Okafor (engineering) | 2026-11-22 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 27, survived 0 | cd33814f6c8f8391 at e80af2d5d875 |
| BG1125 | Dani Okafor (engineering) | 2026-11-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | aec17828004022a7 at 30eb84a51fa4 |
| BG1229 | Dani Okafor (engineering) | 2026-11-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 240d1f0bfd9c63de at 30eb84a51fa4 |
| BG1265 | Dani Okafor (engineering) | 2026-11-22 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 8fc7678ebf2e5594 at 30eb84a51fa4 |
| BG1492 | Dani Okafor (engineering) | 2026-11-22 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | a00d3009abdd490e at 30eb84a51fa4 |
| BG1625 | Dani Okafor (engineering) | 2026-11-22 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 0 | 1705db17c42333ce at 30eb84a51fa4 |
| BG1628 | Dani Okafor (engineering) | 2026-11-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 90c12d177540d2f5 at 30eb84a51fa4 |
| BG1700 | Dani Okafor (engineering) | 2026-11-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | b1006553c4e6452e at 30eb84a51fa4 |
| BG1701 | Dani Okafor (engineering) | 2026-11-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 53af4475bd52fb24 at 30eb84a51fa4 |
| BG1702 | Dani Okafor (engineering) | 2026-11-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 2a2cf1fa7cb1429f at 30eb84a51fa4 |
| BG1012 | Dani Okafor (engineering) | 2026-11-22 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 24, survived 1 | 40440c079a1b53cb at 4eec78c2d095 |
| BG1532 | Dani Okafor (engineering) | 2026-11-22 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 49, survived 0 | 28a94a2a38eb32a2 at 4eec78c2d095 |
| BG1125 | Dani Okafor (engineering) | 2026-11-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | afb20d0cf2629a8d at 286a57c63f99 |
| BG1229 | Dani Okafor (engineering) | 2026-11-22 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 6abe733ceecb8172 at 286a57c63f99 |
| BG1265 | Dani Okafor (engineering) | 2026-11-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | b25384ba3c71f1ed at 286a57c63f99 |
| BG1492 | Dani Okafor (engineering) | 2026-11-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | c8eb3379507271a1 at 286a57c63f99 |
| BG1625 | Dani Okafor (engineering) | 2026-11-22 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | cadd1fe2c31495b4 at 286a57c63f99 |
| BG1700 | Dani Okafor (engineering) | 2026-11-22 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | d11b75121d6c93aa at 286a57c63f99 |
| BG1701 | Dani Okafor (engineering) | 2026-11-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | f6abf3215d0ddc85 at 286a57c63f99 |
| BG1702 | Dani Okafor (engineering) | 2026-11-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 302bd0f5ee60ec40 at 286a57c63f99 |
| BG1229 | Dani Okafor (engineering) | 2026-11-22 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 3f35c3568ad12037 at f7f99a2303ec |
| BG1532 | Dani Okafor (engineering) | 2026-11-23 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | killed 74, survived 0 | bc5cf83c4766825f at 250eca4eefe4 |
| BG1492 | Dani Okafor (engineering) | 2026-11-23 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | 632dbffb7b8748fe at c590907d07dc |
| BG1625 | Dani Okafor (engineering) | 2026-11-23 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 32, survived 0 | ec55ac74baa5905e at c590907d07dc |
| BG1532 | Dani Okafor (engineering) | 2026-11-23 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 36dcc89f1623adaa at 7aa9e935b78d |
| BG1714 | Dani Okafor (engineering) | 2026-11-23 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 36dcc89f1623adaa at 7aa9e935b78d |
| BG1625 | Dani Okafor (engineering) | 2026-11-23 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 37, survived 0 | 0a2cb5891164f10b at af8f56aa38a4 |
| BG1717 | Dani Okafor (engineering) | 2026-11-23 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 0a2cb5891164f10b at af8f56aa38a4 |
| BG1475 | Dani Okafor (engineering) | 2026-11-23 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 34a54ddcb33ef1cc at 44b6d7d4fb68 |
| BG1707 | Dani Okafor (engineering) | 2026-11-23 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 22, survived 1 | 34a54ddcb33ef1cc at 44b6d7d4fb68 |
| BG1549 | Dani Okafor (engineering) | 2026-11-23 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 28, survived 0 | 12fde1afd032abf6 at 412120be2d60 |
| BG1550 | Dani Okafor (engineering) | 2026-11-23 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 0 | 230165db3bb75e2f at 412120be2d60 |
| BG0967 | Dani Okafor (engineering) | 2026-11-23 | TRUE 24, FALSE 0, UNVERIFIABLE 0 | killed 32, survived 0 | 9450a626b447bc9b at 2d716316d109 |
| BG0974 | Dani Okafor (engineering) | 2026-11-23 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 9008e33c897881c7 at 2d716316d109 |
| BG1625 | Dani Okafor (engineering) | 2026-11-23 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 37, survived 0 | ae1c99bad510e460 at b53bf6c32d2b |
| BG1717 | Dani Okafor (engineering) | 2026-11-23 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | ae1c99bad510e460 at b53bf6c32d2b |
| BG1625 | Dani Okafor (engineering) | 2026-11-23 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 37, survived 0 | ae1c99bad510e460 at b53bf6c32d2b |
| BG1717 | Dani Okafor (engineering) | 2026-11-23 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | ae1c99bad510e460 at b53bf6c32d2b |
| BG0959 | Dani Okafor (engineering) | 2026-11-23 | TRUE 26, FALSE 0, UNVERIFIABLE 0 | killed 31, survived 0 | 0efbaeafb1195108 at f85e0417412a |
| BG0997 | Dani Okafor (engineering) | 2026-11-23 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | e05931f2cd556278 at f85e0417412a |
| BG0968 | Dani Okafor (engineering) | 2026-11-23 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | d6d0be3ed42029bc at f85e0417412a |
| BG1417 | Dani Okafor (engineering) | 2026-11-23 | TRUE 5, FALSE 0, UNVERIFIABLE 1 | killed 16, survived 0 | c8c367296bc81b7f at f85e0417412a |
| BG1549 | Dani Okafor (engineering) | 2026-11-23 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 71, survived 0 | dacaecbba1829fc5 at 8f9a322a6982 |
| BG1550 | Dani Okafor (engineering) | 2026-11-23 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 43, survived 0 | d335b1dc3fe88212 at 8f9a322a6982 |
| BG1510 | Dani Okafor (engineering) | 2026-11-23 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 38, survived 0 | 2ef788ae4e6b30d2 at 9b81a961fd1f |
| BG1542 | Dani Okafor (engineering) | 2026-11-23 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | 07bc5d459c839c5d at 9b81a961fd1f |
| BG1544 | Dani Okafor (engineering) | 2026-11-23 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | dcf2e2e9f6e5102d at 9b81a961fd1f |
| BG1545 | Dani Okafor (engineering) | 2026-11-23 | TRUE 13, FALSE 0, UNVERIFIABLE 1 | killed 29, survived 0 | c0153b4237388777 at 9b81a961fd1f |
| BG0967 | Dani Okafor (engineering) | 2026-11-23 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 37, survived 1 | e48e7b17f9a77cbf at 268b2933ef75 |
| BG0974 | Dani Okafor (engineering) | 2026-11-23 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 4d40017ff5030445 at 268b2933ef75 |
| BG0995 | Dani Okafor (engineering) | 2026-11-23 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 242ea253baf4c7d0 at e7afcc97bbf0 |
| BG1452 | Dani Okafor (engineering) | 2026-11-23 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 41, survived 1 | dbf9f2440189f2ad at e7afcc97bbf0 |
| BG1551 | Dani Okafor (engineering) | 2026-11-23 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 2 | add5c93b3b6f6eee at e7afcc97bbf0 |
| BG1552 | Dani Okafor (engineering) | 2026-11-23 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 25, survived 0 | 8d022671d2966064 at e7afcc97bbf0 |
| BG1549 | Dani Okafor (engineering) | 2026-11-23 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 56, survived 4 | b222e292d78811d4 at fa95b8a01e1c |
| BG1550 | Dani Okafor (engineering) | 2026-11-23 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 49, survived 9 | 00b62a9940733357 at fa95b8a01e1c |
| BG0959 | Dani Okafor (engineering) | 2026-11-23 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | f90043b74af41398 at a88149b895b9 |
| BG0997 | Dani Okafor (engineering) | 2026-11-23 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 1 | 1b31363ca861ab8f at a88149b895b9 |
| BG1541 | Dani Okafor (engineering) | 2026-11-23 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 23b280a376ca1d4a at c7dfd991bd81 |
| BG1567 | Dani Okafor (engineering) | 2026-11-23 | TRUE 9, FALSE 0, UNVERIFIABLE 1 | killed 9, survived 0 | 3e95e2afb5decb63 at c7dfd991bd81 |
| US1324 | Dani Okafor (engineering) | 2026-11-23 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 21, survived 0 | ef1c49c72283539b at c7dfd991bd81 |
| BG1718 | Dani Okafor (engineering) | 2026-11-23 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 1 | 4408920f5f644b9e at c7dfd991bd81 |
| BG0948 | Dani Okafor (engineering) | 2026-11-23 | TRUE 19, FALSE 0, UNVERIFIABLE 1 | killed 14, survived 0 | 64f7a03cf4a71a20 at 65dc7d626b33 |
| BG1537 | Dani Okafor (engineering) | 2026-11-23 | TRUE 28, FALSE 0, UNVERIFIABLE 0 | killed 25, survived 0 | f971b1bcb625cf94 at 65dc7d626b33 |
| BG1510 | Dani Okafor (engineering) | 2026-11-23 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | c4f626ad0ff4bff1 at 729e4b86ff14 |
| BG1545 | Dani Okafor (engineering) | 2026-11-23 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | e27608dd5a0e1335 at 729e4b86ff14 |
| BG0967 | Dani Okafor (engineering) | 2026-11-23 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 32, survived 0 | 26871363c11f3648 at 774af9c781f4 |
| BG0974 | Dani Okafor (engineering) | 2026-11-23 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | 2e1b17e985851979 at 774af9c781f4 |
| US1326 | Dani Okafor (engineering) | 2026-11-23 | TRUE 26, FALSE 0, UNVERIFIABLE 0 | killed 39, survived 2 | 5c59afd3eba17311 at 79095b4c231a |
| BG1541 | Dani Okafor (engineering) | 2026-11-23 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | 944dd1df9a27a56a at bfaa3ca5a109 |
| US1324 | Dani Okafor (engineering) | 2026-11-23 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 25, survived 0 | 704e3436c855877f at bfaa3ca5a109 |
| BG1718 | Dani Okafor (engineering) | 2026-11-23 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 05163c7365815536 at bfaa3ca5a109 |
| BG1694 | Dani Okafor (engineering) | 2026-11-23 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 3 | eaa97f332b97dc41 at e14e7052a676 |
| BG0948 | Dani Okafor (engineering) | 2026-11-23 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 3df7005c1c282621 at a899c02910c2 |
| BG1537 | Dani Okafor (engineering) | 2026-11-23 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 25, survived 1 | ef2a75a97d743f53 at a899c02910c2 |
| BG1694 | Dani Okafor (engineering) | 2026-11-23 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 25, survived 0 | 481d22411ca89d75 at 06cc6ca0193b |
| BG0995 | Dani Okafor (engineering) | 2026-11-23 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 3220f31c4eb641fe at 7d003c053f49 |
| BG1452 | Dani Okafor (engineering) | 2026-11-23 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 21a0c42dcb339b99 at 7d003c053f49 |
| BG1551 | Dani Okafor (engineering) | 2026-11-23 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | c479dd5d35a7e0fa at 7d003c053f49 |
| BG1552 | Dani Okafor (engineering) | 2026-11-23 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 5fadf8dfb6274420 at 7d003c053f49 |
| BG0997 | Dani Okafor (engineering) | 2026-11-23 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 857f973d8d282912 at 7d003c053f49 |
| US1326 | Dani Okafor (engineering) | 2026-11-23 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 0 | 8ffc18b7d220425d at d2e053af633e |
| BG1694 | Dani Okafor (engineering) | 2026-11-23 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | 517741d72276147f at 051535b1deaa |
| US1326 | Dani Okafor (engineering) | 2026-11-23 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 11b2c616896182cb at 514fba18ced2 |
| BG1552 | Dani Okafor (engineering) | 2026-11-23 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | 18c0d7117bf6e79b at 45254b577b65 |
| US1326 | Dani Okafor (engineering) | 2026-11-23 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 1 | 0ae152c728aee74c at 2a6a15919532 |
| BG1730 | Dani Okafor (engineering) | 2026-11-23 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 3960e7d0677b0c9a at 07afbdb59bee |
| BG1730 | Dani Okafor (engineering) | 2026-11-23 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | 595280b5bee42ca6 at f2263d2f977c |
| BG1732 | Dani Okafor (engineering) | 2026-11-23 | TRUE 2, FALSE 0, UNVERIFIABLE 1 | killed 1, survived 1 | f08b57a9b3086738 at a808c4d4343e |
| BG0957 | Dani Okafor (engineering) | 2026-11-23 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 2 | 743821fe2282835e at a808c4d4343e |
| BG1581 | Dani Okafor (engineering) | 2026-11-23 | TRUE 4, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 0 | 033e952748eb4c7d at a808c4d4343e |
| BG1538 | Dani Okafor (engineering) | 2026-11-23 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | none - no test declared | e900a88949190df8 at a253272a8011 |
| BG1540 | Dani Okafor (engineering) | 2026-11-23 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | f1efae01b7dfc16a at a253272a8011 |
| BG0986 | Dani Okafor (engineering) | 2026-11-23 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 95ffbd695f709cdf at a253272a8011 |
| BG1538 | Dani Okafor (engineering) | 2026-11-23 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | none - no test declared | cf0ef0cc24e23b89 at 14106acfce50 |
| BG0957 | Dani Okafor (engineering) | 2026-11-23 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 2 | bc9f50db490fe10f at 7716e9248413 |
| BG1101 | Dani Okafor (engineering) | 2026-11-23 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | d5c8fe6dfa256b14 at 1facbd964877 |
| BG1256 | Dani Okafor (engineering) | 2026-11-23 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 1 | 9123ddeb94178bb7 at 1facbd964877 |
| BG1455 | Dani Okafor (engineering) | 2026-11-23 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 3b1d8cee56975bdc at cce4d3c548ad |
| BG1373 | Dani Okafor (engineering) | 2026-11-23 | TRUE 7, FALSE 0, UNVERIFIABLE 3 | killed 14, survived 0 | ee32efddf1f052f6 at cce4d3c548ad |
| BG1407 | Dani Okafor (engineering) | 2026-11-23 | TRUE 6, FALSE 0, UNVERIFIABLE 1 | killed 8, survived 0 | 63f1273276324bd7 at cce4d3c548ad |
| BG1570 | Dani Okafor (engineering) | 2026-11-23 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | c220d338a50031e5 at cce4d3c548ad |
| US1190 | Dani Okafor (engineering) | 2026-11-23 | TRUE 24, FALSE 0, UNVERIFIABLE 0 | killed 50, survived 0 | 7789aeb8a7bf3b28 at 1b280daa32cb |
| US1191 | Dani Okafor (engineering) | 2026-11-23 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 28, survived 0 | e1fe2d0839f6d250 at 1b280daa32cb |
| BG1569 | Dani Okafor (engineering) | 2026-11-23 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | 74b412d2f9c2b714 at 5d7e6a427309 |
| BG1678 | Dani Okafor (engineering) | 2026-11-23 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 15c4160073ce0408 at 5d7e6a427309 |
| BG1027 | Dani Okafor (engineering) | 2026-11-23 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 24, survived 0 | baec29ea88e631dd at 158d012628b3 |
| BG1272 | Dani Okafor (engineering) | 2026-11-24 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | 131771117082b0b6 at 158d012628b3 |
| BG0967 | Dani Okafor (engineering) | 2026-11-24 | TRUE 29, FALSE 0, UNVERIFIABLE 0 | killed 25, survived 2 | da696c0b191e58c1 at 54fcf7724f9f |
| BG1569 | Dani Okafor (engineering) | 2026-11-24 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 22d3b25a66c951bc at bd051d554e37 |
| US1190 | Dani Okafor (engineering) | 2026-11-24 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | dfa062198c71de78 at e68d0a2ae7fe |
| US1191 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 21, survived 0 | c9b4c4c684cb3e35 at e68d0a2ae7fe |
| BG1373 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | f586727db015f412 at c7ab88e92796 |
| US1191 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 21, survived 0 | c9b4c4c684cb3e35 at 6465897b2124 |
| BG0949 | Dani Okafor (engineering) | 2026-11-24 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 4faa1754a9bbd4d2 at d830f925779e |
| BG1063 | Dani Okafor (engineering) | 2026-11-24 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 485473c3280ab041 at d830f925779e |
| BG1548 | Dani Okafor (engineering) | 2026-11-24 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 6775fdb59a9e10cd at d830f925779e |
| BG1731 | Dani Okafor (engineering) | 2026-11-24 | TRUE 9, FALSE 0, UNVERIFIABLE 1 | killed 10, survived 0 | 5b18ea2115fe6f77 at 6ef5a39bed63 |
| BG1514 | Dani Okafor (engineering) | 2026-11-24 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | 6f13b1dd4f7a0b04 at 6ef5a39bed63 |
| BG1310 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 1 | killed 8, survived 0 | 6d27d315b9affd2e at 6ef5a39bed63 |
| BG1574 | Dani Okafor (engineering) | 2026-11-24 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 31, survived 1 | 5621579c48c2209e at 780bd29359ab |
| BG1511 | Dani Okafor (engineering) | 2026-11-24 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | dfb4681565b31937 at d0d0aceca65e |
| BG1063 | Dani Okafor (engineering) | 2026-11-24 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 08d33623bd337d7d at a35d93e251d8 |
| BG1548 | Dani Okafor (engineering) | 2026-11-24 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | ae284eab9d9b256b at a35d93e251d8 |
| BG1514 | Dani Okafor (engineering) | 2026-11-24 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | aa008b26dc70469e at 76302914c8ad |
| BG1574 | Dani Okafor (engineering) | 2026-11-24 | TRUE 25, FALSE 0, UNVERIFIABLE 0 | killed 25, survived 1 | e9112a2fdeb9b32c at b6581ad8db61 |
| BG1511 | Dani Okafor (engineering) | 2026-11-24 | TRUE 22, FALSE 0, UNVERIFIABLE 0 | killed 35, survived 1 | 1f05d44c96e86eca at 4c5a2c8da3dd |
| BG1548 | Dani Okafor (engineering) | 2026-11-24 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 2 | 723ecb52d5e49792 at 6bcfedcfd72a |
| BG1574 | Dani Okafor (engineering) | 2026-11-24 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 114dae9adc516828 at 6bcfedcfd72a |
| BG1131 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 1 | 52a46b2176d67221 at 3ca0174cc3d4 |
| BG1204 | Dani Okafor (engineering) | 2026-11-24 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 6a44589c31b96758 at 3ca0174cc3d4 |
| BG1473 | Dani Okafor (engineering) | 2026-11-24 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 1 | 307aa47955e35ec1 at 3ca0174cc3d4 |
| BG1361 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 9bc18a4a036430cb at 3ca0174cc3d4 |
| BG1429 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 1 | 13f0d23597a60d80 at 3ca0174cc3d4 |
| BG1598 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 1 | a255824049beff14 at 3ca0174cc3d4 |
| BG1562 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | d94df5d70e7ebaf2 at b34879706b54 |
| BG1564 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 50c9b8cc393b2540 at b34879706b54 |
| BG1219 | Dani Okafor (engineering) | 2026-11-24 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 03872137520850a9 at b34879706b54 |
| BG0996 | Dani Okafor (engineering) | 2026-11-24 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 9b3234c84840bb64 at b34879706b54 |
| BG1323 | Dani Okafor (engineering) | 2026-11-24 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | a98b53dfd6423171 at b34879706b54 |
| BG1736 | Dani Okafor (engineering) | 2026-11-24 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 0ec5959483063111 at b34879706b54 |
| BG1650 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | 42434f992d69a8d9 at b34879706b54 |
| BG1121 | Dani Okafor (engineering) | 2026-11-24 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 05f2a939887beaf2 at f4078d109b20 |
| BG1073 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 845ff6aef03643ae at f4078d109b20 |
| BG1404 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | d2ddbd2b3e2ecdad at f4078d109b20 |
| BG1450 | Dani Okafor (engineering) | 2026-11-24 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | f1ad55151163e757 at f4078d109b20 |
| BG0975 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 7037d201bf216737 at f4078d109b20 |
| BG1069 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 0e8eff9f8fb1c54b at f4078d109b20 |
| BG1591 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 8deb0dc0b979c5c1 at f4078d109b20 |
| BG1606 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | a16d0e3316e3e7f1 at f4078d109b20 |
| BG1698 | Dani Okafor (engineering) | 2026-11-24 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 3161567157b58c12 at f4078d109b20 |
| BG1062 | Dani Okafor (engineering) | 2026-11-24 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 40e12ef0a15d9220 at 376d7b53be65 |
| BG1583 | Dani Okafor (engineering) | 2026-11-24 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 4cadfb7500b3a0c8 at 376d7b53be65 |
| BG1398 | Dani Okafor (engineering) | 2026-11-24 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | d44ea30be6edd4f5 at 376d7b53be65 |
| BG1513 | Dani Okafor (engineering) | 2026-11-24 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 21, survived 0 | a3b5d2b770f4b5f3 at 376d7b53be65 |
| BG1126 | Dani Okafor (engineering) | 2026-11-24 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | ba492588a0cee1c4 at 376d7b53be65 |
| BG1608 | Dani Okafor (engineering) | 2026-11-24 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 88279ee3adb66f4f at 376d7b53be65 |
| BG1673 | Dani Okafor (engineering) | 2026-11-24 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | dab7ae0467f17fd2 at 376d7b53be65 |
| BG1692 | Dani Okafor (engineering) | 2026-11-24 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 3c9f1af7f5f40e0f at 376d7b53be65 |
| BG1658 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | ee1c8eb85c2d4877 at 376d7b53be65 |
| BG1311 | Dani Okafor (engineering) | 2026-11-24 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | 79b18a59b5c23139 at 376d7b53be65 |
| BG1204 | Dani Okafor (engineering) | 2026-11-24 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 4e4fecef9643866e at 0de7cc652b09 |
| BG1473 | Dani Okafor (engineering) | 2026-11-24 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 27bafcfbabeadb7d at 0de7cc652b09 |
| BG1598 | Dani Okafor (engineering) | 2026-11-24 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | aa819309d378c8e5 at 0de7cc652b09 |
| BG1562 | Dani Okafor (engineering) | 2026-11-24 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | e1f36d86427c7a2b at 6634d486946b |
| BG1323 | Dani Okafor (engineering) | 2026-11-24 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 298037c041a3a28c at 6634d486946b |
| BG1736 | Dani Okafor (engineering) | 2026-11-24 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 1b4ef2ec7ea108af at 6634d486946b |
| BG1650 | Dani Okafor (engineering) | 2026-11-24 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 1 | 5f08651508cbd87c at 6634d486946b |
| BG1121 | Dani Okafor (engineering) | 2026-11-24 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | d3b1575681910536 at 8e56af17e9cf |
| BG1073 | Dani Okafor (engineering) | 2026-11-24 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | f6a80c863fb4737e at 8e56af17e9cf |
| BG0975 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | f4eb3c26a1a3e660 at 8e56af17e9cf |
| BG1591 | Dani Okafor (engineering) | 2026-11-24 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 6a4f2b42b8222772 at 8e56af17e9cf |
| BG1606 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 8177fbafbbb9a8b3 at 8e56af17e9cf |
| BG1062 | Dani Okafor (engineering) | 2026-11-24 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 544c532d11c355fb at 15810f4d7dff |
| BG1513 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | c649387023e16e4a at 15810f4d7dff |
| BG1692 | Dani Okafor (engineering) | 2026-11-24 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 3b46889b476ff952 at 15810f4d7dff |
| BG1311 | Dani Okafor (engineering) | 2026-11-24 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 079cfb7b40833aae at 15810f4d7dff |
| BG1204 | Dani Okafor (engineering) | 2026-11-24 | TRUE 7, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 0 | 0c61c4b19c8b7011 at 15810f4d7dff |
| BG1204 | Dani Okafor (engineering) | 2026-11-24 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | 394985224b1bc1f0 at 850400fd0faf |
| BG1204 | Dani Okafor (engineering) | 2026-11-24 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 10fdcc59a487a798 at 745c5d5e8b80 |
| BG1204 | Dani Okafor (engineering) | 2026-11-24 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | 2a1d486b34d9f7b5 at 84925fdebb19 |
| BG0952 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | e4fb62ab7d7a312f at 7c6165d2c235 |
| BG1026 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 62dd9cc1d2035899 at 7c6165d2c235 |
| BG1151 | Dani Okafor (engineering) | 2026-11-24 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | e025707e9039107b at 7c6165d2c235 |
| BG1193 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 2ac0d9a7dfe74728 at 7c6165d2c235 |
| BG1307 | Dani Okafor (engineering) | 2026-11-24 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 9b62828c7d6c9263 at 7c6165d2c235 |
| BG1389 | Dani Okafor (engineering) | 2026-11-24 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 29cd5f01bc6d2638 at 7c6165d2c235 |
| BG1017 | Dani Okafor (engineering) | 2026-11-24 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 1 | 25dc70c7b147b8ca at e1cf8c8645e1 |
| BG1304 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 8417b9907faaed85 at e1cf8c8645e1 |
| BG1427 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 792a3f45ea460a95 at e1cf8c8645e1 |
| BG1476 | Dani Okafor (engineering) | 2026-11-24 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | ee314a771092e2d9 at e1cf8c8645e1 |
| BG1657 | Dani Okafor (engineering) | 2026-11-24 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 1 | 931822603996c36f at e1cf8c8645e1 |
| BG1739 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 657e4f36d99408b3 at e1cf8c8645e1 |
| BG0973 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | a81e2cf749cb284f at e1cf8c8645e1 |
| BG1068 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | a9a10a90e9137d94 at e1cf8c8645e1 |
| BG1152 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 3d84b4ee80e0f16f at e1cf8c8645e1 |
| BG1328 | Dani Okafor (engineering) | 2026-11-24 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | 5e5dcf83e3047dbb at e1cf8c8645e1 |
| BG1719 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 2 | a3523b784e0c6f72 at e1cf8c8645e1 |
| BG1296 | Dani Okafor (engineering) | 2026-11-24 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | d243606e1e004db0 at 45045c034802 |
| BG1616 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | cdafaeb88b35924f at 45045c034802 |
| BG1641 | Dani Okafor (engineering) | 2026-11-24 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 13d9c90222e8dc21 at 45045c034802 |
| BG1649 | Dani Okafor (engineering) | 2026-11-24 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 090b8c261f5545c9 at 45045c034802 |
| BG1677 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 25b9e4e55fffd0cb at 45045c034802 |
| BG1695 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | ab208cfb39ea4e96 at 45045c034802 |
| BG1713 | Dani Okafor (engineering) | 2026-11-24 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 1 | 2c014b4917eec3d2 at 45045c034802 |
| BG1342 | Dani Okafor (engineering) | 2026-11-24 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | d693c380e274281a at de4e256f0922 |
| BG1424 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 3d66c034e7bd71c2 at de4e256f0922 |
| BG1449 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 40959edc5b603332 at de4e256f0922 |
| BG1454 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | fd95f45a10418f52 at de4e256f0922 |
| BG1495 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 141f13e8c7482c48 at de4e256f0922 |
| BG1589 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 8a95a1d25bc32c25 at de4e256f0922 |
| BG1594 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | b69f4060ed5bec74 at de4e256f0922 |
| BG1595 | Dani Okafor (engineering) | 2026-11-24 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | ffec856abffcf99c at de4e256f0922 |
| BG1619 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 2ecfc99a992b645c at de4e256f0922 |
| BG1661 | Dani Okafor (engineering) | 2026-11-24 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 01743e8b41583163 at de4e256f0922 |
| BG1026 | Dani Okafor (engineering) | 2026-11-24 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 38195db93a7537d0 at f619703312f0 |
| BG1151 | Dani Okafor (engineering) | 2026-11-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | b4c53e24206c041c at f619703312f0 |
| BG1389 | Dani Okafor (engineering) | 2026-11-24 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | dea59c6ee7c165f6 at f619703312f0 |
| BG1296 | Dani Okafor (engineering) | 2026-11-25 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 1 | 62b3a2321f2f86ae at 7c294458ab3c |
| BG1616 | Dani Okafor (engineering) | 2026-11-25 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | a8512e1614e2836e at 7c294458ab3c |
| BG1641 | Dani Okafor (engineering) | 2026-11-25 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | d6a9277b4ba6e2e2 at 7c294458ab3c |
| BG1649 | Dani Okafor (engineering) | 2026-11-25 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 63f9cfbcf8cb55f5 at 7c294458ab3c |
| BG1677 | Dani Okafor (engineering) | 2026-11-25 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 14a2bdf368c18eec at 7c294458ab3c |
| BG1695 | Dani Okafor (engineering) | 2026-11-25 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | ddc3e3a189cbd15f at 7c294458ab3c |
| BG1713 | Dani Okafor (engineering) | 2026-11-25 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 1 | 35c88c993a6f6c83 at 7c294458ab3c |
| BG0960 | Dani Okafor (engineering) | 2026-11-25 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 979f4bb3a0144a98 at c1aa3b055e7e |
| BG0969 | Dani Okafor (engineering) | 2026-11-25 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | bd65f7df024502fa at c1aa3b055e7e |
| BG1006 | Dani Okafor (engineering) | 2026-11-25 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | a137f4fea64e242b at c1aa3b055e7e |
| BG1013 | Dani Okafor (engineering) | 2026-11-25 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 57bc2035eeeca1f5 at c1aa3b055e7e |
| BG1103 | Dani Okafor (engineering) | 2026-11-25 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 6b859311ecad482c at c1aa3b055e7e |
| BG1128 | Dani Okafor (engineering) | 2026-11-25 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 6b2a10b4dd952811 at c1aa3b055e7e |
| BG1237 | Dani Okafor (engineering) | 2026-11-25 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 45832a7b85b87c14 at c1aa3b055e7e |
| BG1251 | Dani Okafor (engineering) | 2026-11-25 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 949c39b5a1184eca at c1aa3b055e7e |
| BG1269 | Dani Okafor (engineering) | 2026-11-25 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 33fac40f7efb2239 at c1aa3b055e7e |
| BG1287 | Dani Okafor (engineering) | 2026-11-25 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 47c4d10406584d97 at c1aa3b055e7e |
| BG1292 | Dani Okafor (engineering) | 2026-11-25 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | a17f5aef364e2336 at c1aa3b055e7e |
| BG1335 | Dani Okafor (engineering) | 2026-11-25 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 174abb0c9a1f4414 at c1aa3b055e7e |
| BG1017 | Dani Okafor (engineering) | 2026-11-25 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 1 | 22a9dda8769cd889 at 3c54cf3a2e36 |
| BG1304 | Dani Okafor (engineering) | 2026-11-25 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 8fa08e2c743a1ba2 at 3c54cf3a2e36 |
| BG1427 | Dani Okafor (engineering) | 2026-11-25 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 1 | ebfc1efc70d2cef2 at 3c54cf3a2e36 |
| BG1476 | Dani Okafor (engineering) | 2026-11-25 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | e36ef7ca53355174 at 3c54cf3a2e36 |
| BG1657 | Dani Okafor (engineering) | 2026-11-25 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 1 | 9ec65b9129c4a92f at 3c54cf3a2e36 |
| BG0973 | Dani Okafor (engineering) | 2026-11-25 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | e793eae68b820ac5 at 3c54cf3a2e36 |
| BG1068 | Dani Okafor (engineering) | 2026-11-25 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | fd1fa1eeaf509bde at 3c54cf3a2e36 |
| BG1152 | Dani Okafor (engineering) | 2026-11-25 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | ef7f2cf0870a6e82 at 3c54cf3a2e36 |
| BG1328 | Dani Okafor (engineering) | 2026-11-25 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 19, survived 0 | ed6e014dabc10806 at 3c54cf3a2e36 |
| BG1026 | Dani Okafor (engineering) | 2026-11-25 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 0134d74907708d54 at d776d08d56e2 |
| BG1296 | Dani Okafor (engineering) | 2026-11-25 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | f77fa134cc15ce74 at dcd36fa096cc |
| BG1304 | Dani Okafor (engineering) | 2026-11-25 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | b8280d6bd9322d32 at bbbafaffa02a |
| BG1342 | Dani Okafor (engineering) | 2026-11-25 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | aa797301bb7162b7 at 487cf083c1f0 |
| BG1424 | Dani Okafor (engineering) | 2026-11-25 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 0d9295f75e0b15b4 at 487cf083c1f0 |
| BG1449 | Dani Okafor (engineering) | 2026-11-25 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | fbced0d3fec3393c at 487cf083c1f0 |
| BG1454 | Dani Okafor (engineering) | 2026-11-25 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 2ea46617397374be at 487cf083c1f0 |
| BG1495 | Dani Okafor (engineering) | 2026-11-25 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 0d0df5a79004df97 at 487cf083c1f0 |
| BG1594 | Dani Okafor (engineering) | 2026-11-25 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | c5d2cf45c9cd2efb at 487cf083c1f0 |
| BG1595 | Dani Okafor (engineering) | 2026-11-25 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 183dd03b339655fc at 487cf083c1f0 |
| BG1661 | Dani Okafor (engineering) | 2026-11-25 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | 11ff47c15fee7496 at 487cf083c1f0 |
| BG1649 | Dani Okafor (engineering) | 2026-11-25 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 2 | 69ed831e20c0d759 at e6bacb746461 |
| BG1304 | Dani Okafor (engineering) | 2026-11-25 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 07ed05bb41fc6222 at 4737d1947ea7 |
| BG0960 | Dani Okafor (engineering) | 2026-11-25 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 9a9d043f49c6df85 at 0bcd03956d20 |
| BG1006 | Dani Okafor (engineering) | 2026-11-25 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | c2991de75a71767a at 0bcd03956d20 |
| BG1128 | Dani Okafor (engineering) | 2026-11-25 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 31124d6a52fee740 at 0bcd03956d20 |
| BG1237 | Dani Okafor (engineering) | 2026-11-25 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | fcb6a3d365ce0f33 at 0bcd03956d20 |
| BG1251 | Dani Okafor (engineering) | 2026-11-25 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 348c7dfbc7bea7a3 at 0bcd03956d20 |
| BG1269 | Dani Okafor (engineering) | 2026-11-25 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 74d7c8e5873d3117 at 0bcd03956d20 |
| BG1287 | Dani Okafor (engineering) | 2026-11-25 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | dc400b46764bfb54 at 0bcd03956d20 |
| BG1335 | Dani Okafor (engineering) | 2026-11-25 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | da94bc260269976b at 0bcd03956d20 |
| BG1449 | Dani Okafor (engineering) | 2026-11-25 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | fdf603e3bb14eb1b at ca1de9161fbe |
| BG1661 | Dani Okafor (engineering) | 2026-11-25 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | 633f39bcc90dbd64 at ca1de9161fbe |
| BG1304 | Dani Okafor (engineering) | 2026-11-25 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | 8df6224100686248 at f68b52fe98cf |
| BG1304 | Dani Okafor (engineering) | 2026-11-25 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 23, survived 0 | e6b94d0ab9d8fa83 at 5264ed050599 |
| BG1752 | Dani Okafor (engineering) | 2026-11-25 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | ce9d939c9b460e44 at 772b468d3d6f |
| BG0960 | Dani Okafor (engineering) | 2026-11-25 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | c3578a5c4c72843e at 5c7a9f23e9ee |
| BG1251 | Dani Okafor (engineering) | 2026-11-25 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | e701e4aa1945c41b at 5c7a9f23e9ee |
| BG1269 | Dani Okafor (engineering) | 2026-11-25 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | c3ead2ca659b0500 at 5c7a9f23e9ee |
| BG1335 | Dani Okafor (engineering) | 2026-11-25 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | 6075a925b3715ee9 at 5c7a9f23e9ee |
| BG1282 | Dani Okafor (engineering) | 2026-11-25 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 229c928edbed7e10 at 714c9d9577e6 |
| BG1412 | Dani Okafor (engineering) | 2026-11-25 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 54b0198e0f441d1a at 714c9d9577e6 |
| BG1497 | Dani Okafor (engineering) | 2026-11-25 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 23, survived 0 | cd0c21f3fd7261e2 at 714c9d9577e6 |
| BG1504 | Dani Okafor (engineering) | 2026-11-25 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 97ec738f3654ef81 at 714c9d9577e6 |
| BG1282 | Dani Okafor (engineering) | 2026-11-25 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | ea5d9cf874e634b7 at a1eaafef1f3f |
| BG1497 | Dani Okafor (engineering) | 2026-11-25 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 44, survived 0 | 411f73bb81452482 at a1eaafef1f3f |
| BG1497 | Dani Okafor (engineering) | 2026-11-25 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 44, survived 0 | c583fbd89c87ef31 at 9317a6366888 |
| US1327 | Dani Okafor (engineering) | 2026-11-25 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 39, survived 0 | 8f2ce502bc986657 at dd61f589ecaf |
| US1328 | Dani Okafor (engineering) | 2026-11-25 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 29, survived 1 | f40fd3f19288cc89 at 3e9b821b81f6 |
| US1329 | Dani Okafor (engineering) | 2026-11-25 | TRUE 22, FALSE 0, UNVERIFIABLE 1 | killed 34, survived 0 | 666e74e1c393a1b2 at cdf633b4eefe |
| US1331 | Dani Okafor (engineering) | 2026-11-25 | TRUE 27, FALSE 0, UNVERIFIABLE 0 | killed 32, survived 0 | 286a73ad4b5b76b8 at 4841d946b4c0 |
| US1327 | Dani Okafor (engineering) | 2026-11-25 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 41, survived 0 | 94f41751d92ee640 at 774cdfa481b9 |
| US1329 | Dani Okafor (engineering) | 2026-11-25 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 43, survived 0 | 62fa1f587addf0d2 at 44262d3dc428 |
| US1328 | Dani Okafor (engineering) | 2026-11-25 | TRUE 24, FALSE 0, UNVERIFIABLE 1 | killed 41, survived 1 | 4a29cd605474d916 at 575f6626bf1e |
| US1331 | Dani Okafor (engineering) | 2026-11-25 | TRUE 34, FALSE 0, UNVERIFIABLE 0 | killed 51, survived 1 | b654e21af1926257 at 1f046369a76f |
| US1327 | Dani Okafor (engineering) | 2026-11-25 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 46, survived 0 | 9d0ce891a0396e5c at b19b5464505c |
| US1331 | Dani Okafor (engineering) | 2026-11-25 | TRUE 29, FALSE 0, UNVERIFIABLE 0 | killed 54, survived 2 | 20afe55cc5af8fde at e050ddf6042f |
| US1331 | Dani Okafor (engineering) | 2026-11-25 | TRUE 19, FALSE 0, UNVERIFIABLE 1 | killed 66, survived 1 | ca5e49627cb35d32 at 268badc94b42 |
| BG1762 | Dani Okafor (engineering) | 2026-11-26 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 4d08ac54a331411d at fabb8fb739bc |
| BG1763 | Dani Okafor (engineering) | 2026-11-26 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 37bbb9dadb698944 at af477fc6de08 |
| BG1763 | Dani Okafor (engineering) | 2026-11-26 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | 024369e6d30ef265 at 76d14ad766c1 |
| BG1763 | Dani Okafor (engineering) | 2026-11-26 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 19, survived 0 | b50e172d3e760608 at fc65e25659d0 |
| BG1764 | Dani Okafor (engineering) | 2026-11-26 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 1186e5fa9efcea6f at 3e761a2b49eb |
| US1233 | Dani Okafor (engineering) | 2026-11-26 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 28, survived 0 | d79d689b43ad6df4 at d9f44661fa0e |
| US1339 | Dani Okafor (engineering) | 2026-11-26 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 41, survived 0 | eb2b25bf85ec2e1f at 693c1d88ed80 |
| US1340 | Dani Okafor (engineering) | 2026-11-26 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | feb5958294c14c0c at 693c1d88ed80 |
| BG1765 | Dani Okafor (engineering) | 2026-11-26 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | be93e730786ae3c3 at 8165914b0078 |
| US1332 | Dani Okafor (engineering) | 2026-11-26 | TRUE 22, FALSE 0, UNVERIFIABLE 1 | killed 35, survived 0 | 47fa28aaf1770cd6 at ce551af7f13c |
| US1333 | Dani Okafor (engineering) | 2026-11-26 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 38, survived 0 | b04aeb9ec6bb6fcc at ce551af7f13c |
| BG1764 | Dani Okafor (engineering) | 2026-11-26 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 0 | 016609344256a297 at fae691d55bb2 |
| US1339 | Dani Okafor (engineering) | 2026-11-26 | TRUE 18, FALSE 0, UNVERIFIABLE 1 | killed 53, survived 0 | a162e9bbebdae741 at ead3989803f0 |
| US1340 | Dani Okafor (engineering) | 2026-11-26 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 0 | 5f451f32bad00594 at ead3989803f0 |
| US1233 | Dani Okafor (engineering) | 2026-11-26 | TRUE 21, FALSE 0, UNVERIFIABLE 1 | killed 34, survived 0 | c4df23265ef6763a at 2033d31dd9f1 |
| BG1765 | Dani Okafor (engineering) | 2026-11-26 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 19, survived 0 | 75accc2c3624cdf5 at 679cbec851ae |
| US1334 | Dani Okafor (engineering) | 2026-11-26 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 41, survived 0 | d0b7a82a872d35f0 at 2ec5c5cd4aaf |
| BG1764 | Dani Okafor (engineering) | 2026-11-26 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 24, survived 0 | eabe774a6cc09584 at 90865ade21ef |
| US1339 | Dani Okafor (engineering) | 2026-11-26 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 57, survived 0 | 82f7327fb89523e5 at e0070bd0806a |
| US1233 | Dani Okafor (engineering) | 2026-11-26 | TRUE 25, FALSE 0, UNVERIFIABLE 1 | killed 46, survived 0 | 9ab14a0ef886fd6a at f81903cf84ce |
| US1336 | Dani Okafor (engineering) | 2026-11-26 | TRUE 27, FALSE 0, UNVERIFIABLE 0 | killed 41, survived 2 | 158188349d564609 at e129638c8834 |
| US1337 | Dani Okafor (engineering) | 2026-11-26 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 48, survived 1 | 67df12b1f54ee387 at ce75757b544d |
| US1334 | Dani Okafor (engineering) | 2026-11-26 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 45, survived 0 | 166cfa50304a606d at 21b66aedb48f |
| US1332 | Dani Okafor (engineering) | 2026-11-26 | TRUE 22, FALSE 0, UNVERIFIABLE 1 | killed 47, survived 0 | 372fda3ca58aae01 at 36619ea96227 |
| US1333 | Dani Okafor (engineering) | 2026-11-26 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 43, survived 0 | e8a78bb62159bf9b at 36619ea96227 |
| BG1773 | Dani Okafor (engineering) | 2026-11-26 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | 44e4ec19306216ad at e6e0990ef0e7 |
| US1233 | Dani Okafor (engineering) | 2026-11-26 | TRUE 32, FALSE 0, UNVERIFIABLE 1 | killed 51, survived 0 | fd64eaddb4bc627a at 82019da71a57 |
| US1336 | Dani Okafor (engineering) | 2026-11-26 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | ee1baf1e1d960d94 at e643e99bd1a8 |
| BG1765 | Dani Okafor (engineering) | 2026-11-26 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 22, survived 0 | 17c6234986056231 at 682afd401cfa |
| BG1768 | Dani Okafor (engineering) | 2026-11-26 | TRUE 16, FALSE 0, UNVERIFIABLE 1 | killed 29, survived 1 | 73c8c1a990ea777c at f7cb9a8b1d3b |
| US1338 | Dani Okafor (engineering) | 2026-11-26 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 38, survived 0 | 050d3319a3bf3a4a at 1fffc293b021 |
| BG1773 | Dani Okafor (engineering) | 2026-11-26 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 25, survived 0 | 7bba34624d95afcd at d028caabff24 |
| US1333 | Dani Okafor (engineering) | 2026-11-26 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 33, survived 0 | deb9b3a1897091b7 at d17922d89d77 |
| US1338 | Dani Okafor (engineering) | 2026-11-27 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 37, survived 0 | 2170c983012e24af at 70fd476cdc5d |
| US1344 | Dani Okafor (engineering) | 2026-11-27 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 40, survived 0 | 7be3c9d55bd3e45b at 2a8163411b3f |
| BG1768 | Dani Okafor (engineering) | 2026-11-27 | TRUE 23, FALSE 0, UNVERIFIABLE 1 | killed 51, survived 0 | 1f97c4d637a6eb03 at 4a4f7fc2a765 |
| US1336 | Dani Okafor (engineering) | 2026-11-27 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 23, survived 0 | 29501b6ea3fa04a9 at c8c09d2b0693 |
| US1294 | Dani Okafor (engineering) | 2026-11-27 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 23, survived 0 | cabb92bec969529e at dbf64a7eccc0 |
| US1335 | Dani Okafor (engineering) | 2026-11-27 | TRUE 12, FALSE 0, UNVERIFIABLE 1 | killed 35, survived 0 | fd825c3139df1a50 at edff9e5eb590 |
| US1348 | Dani Okafor (engineering) | 2026-11-27 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 32, survived 0 | 028ad236796efe49 at e9d81a033346 |
| BG1768 | Dani Okafor (engineering) | 2026-11-27 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 51, survived 0 | 570e3688315d30f6 at ba7a16f07fa1 |
| US1234 | Dani Okafor (engineering) | 2026-11-27 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 55, survived 0 | a8859dd6081d6613 at 0f99dbdb230e |
| BG1772 | Dani Okafor (engineering) | 2026-11-27 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 1b476a97b1cb9d8f at dadca12a7e02 |
| US1344 | Dani Okafor (engineering) | 2026-11-27 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 24f9d8d3fdd82dee at 517e83e148c3 |
| US1348 | Dani Okafor (engineering) | 2026-11-27 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 24, survived 0 | 1616fdfe0fd362c2 at ae62136b7070 |
| US1295 | Dani Okafor (engineering) | 2026-11-27 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 23, survived 0 | 3684fa24b52bca29 at 376015221d03 |
| US1345 | Dani Okafor (engineering) | 2026-11-27 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 44, survived 0 | 87857d9edad83a42 at 443817d049bd |
| US1346 | Dani Okafor (engineering) | 2026-11-27 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 27, survived 0 | 768e9452d2abd2fd at 443817d049bd |
| BG1772 | Dani Okafor (engineering) | 2026-11-27 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 8514f58da0f9e437 at 5fc68d712d68 |
| US1344 | Dani Okafor (engineering) | 2026-11-27 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 14d2870408dcc02c at c290d42efcb4 |
| US1235 | Dani Okafor (engineering) | 2026-11-27 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | killed 38, survived 0 | e2f6e5b8d911a772 at ed588377dfa7 |
| US1350 | Dani Okafor (engineering) | 2026-11-27 | TRUE 12, FALSE 0, UNVERIFIABLE 1 | killed 32, survived 0 | 9e0bdf1e31ea49e8 at abfeeca766bc |
| US1349 | Dani Okafor (engineering) | 2026-11-27 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 24, survived 0 | 2589bddb2413b597 at d4b7a132757f |
| US1347 | Dani Okafor (engineering) | 2026-11-27 | TRUE 14, FALSE 0, UNVERIFIABLE 1 | killed 22, survived 0 | f5e7e760f74e1daf at e40ca1fcef31 |
| US1342 | Dani Okafor (engineering) | 2026-11-27 | TRUE 28, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 0 | ba0ac4a27aef8743 at 1c8227be0e8b |
| BG1778 | Dani Okafor (engineering) | 2026-11-27 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 1 | a4fa763622b0746b at a50abec890cc |
| US1342 | Dani Okafor (engineering) | 2026-11-27 | TRUE 31, FALSE 0, UNVERIFIABLE 0 | killed 27, survived 0 | 2f62b3f6dea803ba at 243a7f370364 |
| US1351 | Dani Okafor (engineering) | 2026-11-28 | TRUE 31, FALSE 0, UNVERIFIABLE 0 | killed 43, survived 0 | 50db89cbd58815af at 6ef4cac4ef2a |
| BG1781 | Dani Okafor (engineering) | 2026-11-28 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 19bc53f3929151be at 823c6a02a3b3 |
| BG1782 | Dani Okafor (engineering) | 2026-11-28 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 8e80eab3063b11bd at 823c6a02a3b3 |
| US1352 | Dani Okafor (engineering) | 2026-11-28 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 2a88724b8fff0b7e at dbd7da883eb3 |
| US1353 | Dani Okafor (engineering) | 2026-11-28 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 64, survived 0 | e0619a67c12948ef at 3eec279355ea |
| US1343 | Dani Okafor (engineering) | 2026-11-28 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 26, survived 0 | 6a68f83705ccd49c at 47a177c2cd0c |
| US1352 | Dani Okafor (engineering) | 2026-11-28 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 22, survived 0 | 2208a41a66e7629c at 2c0e0d17c4a2 |
| BG1784 | Dani Okafor (engineering) | 2026-11-28 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | d46b902aa3137927 at 642bdc517410 |
| US1341 | Dani Okafor (engineering) | 2026-11-28 | TRUE 15, FALSE 0, UNVERIFIABLE 1 | killed 38, survived 0 | d5a75c6c019e311b at 154ee1590aa8 |
| US1353 | Dani Okafor (engineering) | 2026-11-28 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 90, survived 0 | ffde7959bee47e70 at 41fed6f031b3 |
| BG1785 | Dani Okafor (engineering) | 2026-11-28 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 72c79058023d7591 at 0e46dcf8a13b |
| BG1780 | Dani Okafor (engineering) | 2026-11-28 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 3a03e6aa3b3708c5 at b2767c2b24af |
| BG1783 | Dani Okafor (engineering) | 2026-11-28 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 4ca5d6dd26307dbc at b2767c2b24af |
| BG1779 | Dani Okafor (engineering) | 2026-11-28 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 10baa2e89619c363 at 3dda3f4a0ad2 |
| US1330 | Dani Okafor (engineering) | 2026-11-28 | TRUE 30, FALSE 0, UNVERIFIABLE 0 | killed 108, survived 0 | 3e148d55964fda16 at f2440fd9b82b |
| BG1788 | Dani Okafor (engineering) | 2026-11-28 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 1a325dc60b86a57f at fcc2cb1f6fa1 |
| BG1789 | Dani Okafor (engineering) | 2026-11-28 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | cc3034dc3978e97a at 2d6637f31c91 |
| BG1789 | Dani Okafor (engineering) | 2026-11-28 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | ad8cc099004ff1b7 at 7c33165ef207 |
| BG1790 | Dani Okafor (engineering) | 2026-11-28 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 27, survived 0 | 5e374517118dfc22 at fae04bd1348a |
| BG1791 | Dani Okafor (engineering) | 2026-11-29 | TRUE 23, FALSE 0, UNVERIFIABLE 2 | killed 10, survived 4 | 9816c7600cc851bd at f87642a7cdf2 |
| BG1791 | Dani Okafor (engineering) | 2026-11-29 | TRUE 17, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 0 | dc0edbb1a036c730 at 2c8d366ce8ce |
| BG1792 | Dani Okafor (engineering) | 2026-11-29 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 1 | 4103ca09dc274c1e at 6cd4430e720e |
| BG1791 | Dani Okafor (engineering) | 2026-11-29 | TRUE 14, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 0 | 4be9b621896209b8 at fcaa30dc0d05 |
| BG1794 | Dani Okafor (engineering) | 2026-11-29 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 467ec8a1ce33b29b at 40203ba2122a |
| BG1795 | Dani Okafor (engineering) | 2026-11-30 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 9d20e1a1dc330e06 at e4a05ac107c7 |
| BG1795 | Dani Okafor (engineering) | 2026-11-30 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | 7f0a5237fc397478 at 17827a7e1c88 |
| US1354 | Dani Okafor (engineering) | 2026-11-30 | TRUE 30, FALSE 0, UNVERIFIABLE 2 | killed 35, survived 0 | 3e1351e85c837fca at 2691ce126a7e |
| BG1797 | Dani Okafor (engineering) | 2026-11-30 | TRUE 19, FALSE 0, UNVERIFIABLE 2 | killed 16, survived 0 | 5e6567c6569f82b7 at 86411c3a756e |
| BG1796 | Dani Okafor (engineering) | 2026-11-30 | TRUE 26, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | f816a017454d5d78 at 3bb79d35910f |
| US1356 | Dani Okafor (engineering) | 2026-11-30 | TRUE 24, FALSE 0, UNVERIFIABLE 13 | killed 13, survived 0 | cc3a8b0251168906 at fb8cdcad8719 |
| US1361 | Dani Okafor (engineering) | 2026-11-30 | TRUE 28, FALSE 0, UNVERIFIABLE 5 | killed 16, survived 0 | 2acd744b0454213a at b6966ff36c68 |
| US1359 | Dani Okafor (engineering) | 2026-11-30 | TRUE 25, FALSE 0, UNVERIFIABLE 1 | killed 27, survived 0 | 863ba898adf0a6f8 at b3fde120097f |
| US1355 | Dani Okafor (engineering) | 2026-11-30 | TRUE 38, FALSE 0, UNVERIFIABLE 3 | killed 29, survived 0 | 8cdfd5867c6b67e7 at b79a93a7337f |
| US1357 | Dani Okafor (engineering) | 2026-11-30 | TRUE 34, FALSE 0, UNVERIFIABLE 1 | killed 33, survived 0 | ec8f3036a0d93b2a at 3a83624fb963 |
| US1359 | Dani Okafor (engineering) | 2026-11-30 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 36, survived 1 | b8843ca7148ed6d6 at 9ad3565d4760 |
| US1362 | Dani Okafor (engineering) | 2026-11-30 | TRUE 22, FALSE 0, UNVERIFIABLE 1 | killed 17, survived 0 | cae01ed238fef3bc at 94a9226cb24c |
| BG1796 | Dani Okafor (engineering) | 2026-11-30 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 26, survived 0 | ecdc59a2bf3c0544 at 9568ea4421ba |
| BG1797 | Dani Okafor (engineering) | 2026-11-30 | TRUE 18, FALSE 0, UNVERIFIABLE 1 | killed 12, survived 0 | 2c65217cef1c6f26 at edaf06dd52f9 |
| BG1786 | Dani Okafor (engineering) | 2026-11-30 | TRUE 12, FALSE 0, UNVERIFIABLE 1 | killed 14, survived 0 | 61abaf0f0e2d3197 at 38063eff37f4 |
| US1362 | Dani Okafor (engineering) | 2026-11-30 | TRUE 17, FALSE 0, UNVERIFIABLE 1 | killed 25, survived 0 | 3a3fb91e6e1e3e2c at 8d7caf8bbee0 |
| US1358 | Dani Okafor (engineering) | 2026-12-01 | TRUE 23, FALSE 0, UNVERIFIABLE 1 | killed 10, survived 0 | ca90db52ae9c28e2 at 102db97f40ca |
| US1364 | Dani Okafor (engineering) | 2026-12-01 | TRUE 30, FALSE 0, UNVERIFIABLE 0 | killed 22, survived 0 | 52e946b1bce500ae at c39b72f99a13 |
| US1364 | Dani Okafor (engineering) | 2026-12-01 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 25, survived 0 | 41c0bde1fa329a36 at c800e08c2af4 |
| US1355 | Dani Okafor (engineering) | 2026-12-01 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 554e8fd25ecb04d5 at 53d135f889b7 |
| US1357 | Dani Okafor (engineering) | 2026-12-01 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 999f34d0ccdf4dbf at 53d135f889b7 |
| BG1798 | Dani Okafor (engineering) | 2026-12-01 | TRUE 11, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 0 | 8da40b53f44a728c at 0ef2b3bb18e9 |
| US1363 | Dani Okafor (engineering) | 2026-12-01 | TRUE 24, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 239b8b6a7d585ff2 at f1dd355d7180 |
| US1365 | Dani Okafor (engineering) | 2026-12-01 | TRUE 22, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 1c57b14b45876da2 at 04ab9ffd777f |
| BG1800 | Dani Okafor (engineering) | 2026-12-01 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | d41433bf54e814a3 at 6f539dd72dd7 |
| US1360 | Dani Okafor (engineering) | 2026-12-01 | TRUE 26, FALSE 0, UNVERIFIABLE 3 | killed 11, survived 0 | 345a8d6b3a0cc380 at e854569caf1e |
| US1360 | Dani Okafor (engineering) | 2026-12-01 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | 73e1b432686da98b at 8264e4734b94 |
| US1279 | Dani Okafor (engineering) | 2026-12-01 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | none - no test declared | f67aa4121a647d0f at e253bc4aaa44 |
| US1283 | Dani Okafor (engineering) | 2026-12-02 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 0d64cabb9dbadef2 at d971cc12309e |
| US1283 | Dani Okafor (engineering) | 2026-12-02 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 47f250264ff7fb39 at bcc1714f915d |
| US1368 | Dani Okafor (engineering) | 2026-12-02 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | e72bf4c0cf167581 at 219374ffdb22 |
| US1371 | Dani Okafor (engineering) | 2026-12-02 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 8d53ba72a2e8a66b at b73995900156 |
| BG1801 | Dani Okafor (engineering) | 2026-12-02 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | b6a897deb2453a7c at 36b9868e8417 |
| US1370 | Dani Okafor (engineering) | 2026-12-02 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | bc3a7a3e11b0b3fa at 5fe48726dab1 |
| US1369 | Dani Okafor (engineering) | 2026-12-02 | TRUE 9, FALSE 0, UNVERIFIABLE 1 | killed 14, survived 0 | 18ee3c10b8ce126b at a897082ddd13 |
| US1370 | Dani Okafor (engineering) | 2026-12-02 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 11ddc07fad30f082 at 6e43222b0c90 |
| BG1804 | Dani Okafor (engineering) | 2026-12-02 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | none - no test declared | bd52d100a0cb068c at ee900bfe019f |
| US1366 | Dani Okafor (engineering) | 2026-12-02 | TRUE 8, FALSE 0, UNVERIFIABLE 1 | killed 8, survived 0 | 57aa18bc535fa5b5 at cd2f9d4ac5ab |
| US1367 | Dani Okafor (engineering) | 2026-12-02 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | a874c6f037c7ef6b at 204be455ff01 |
| US1374 | Dani Okafor (engineering) | 2026-12-02 | TRUE 8, FALSE 0, UNVERIFIABLE 1 | killed 7, survived 0 | 80fb3a4d39525941 at d3a7aa7577b8 |
| BG1802 | Dani Okafor (engineering) | 2026-12-02 | TRUE 5, FALSE 0, UNVERIFIABLE 1 | killed 3, survived 0 | ef8d126a73c61af5 at 123619d640eb |
| BG1803 | Dani Okafor (engineering) | 2026-12-02 | TRUE 5, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 1 | e2298dc2204a6755 at fdf40c1a49db |
| US1372 | Dani Okafor (engineering) | 2026-12-02 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | f5c4948e3d295e98 at 79473a72ab68 |
| US1374 | Dani Okafor (engineering) | 2026-12-02 | TRUE 4, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 0 | 7f9f3083dc0eded4 at e6cfb1443ece |
| BG1803 | Dani Okafor (engineering) | 2026-12-02 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | ee40baeb89bd7418 at c51d8400249a |
| BG1802 | Dani Okafor (engineering) | 2026-12-02 | TRUE 4, FALSE 0, UNVERIFIABLE 1 | killed 3, survived 1 | 8ddd1fca34ea7414 at 60d560e5bd95 |
| BG1802 | Dani Okafor (engineering) | 2026-12-02 | TRUE 4, FALSE 0, UNVERIFIABLE 1 | killed 3, survived 1 | 88d75b7eeb32e672 at f74d135e39a3 |
| US1373 | Dani Okafor (engineering) | 2026-12-02 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 57645d11c8701cd2 at 632f30900b11 |
| US1372 | Dani Okafor (engineering) | 2026-12-02 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 031dd02808f8a613 at 15bc9417c870 |
| US1373 | Dani Okafor (engineering) | 2026-12-03 | TRUE 9, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 0 | 3fdf964cfbb1a6e1 at 7e359303284e |
| US1375 | Dani Okafor (engineering) | 2026-12-03 | TRUE 19, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 0 | 9036d346f56ee6a6 at f3fe68ccb515 |
| BG1805 | Dani Okafor (engineering) | 2026-12-03 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 79b318e3889a80e9 at 7a2f2fb73c80 |
| BG1807 | Dani Okafor (engineering) | 2026-12-03 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | f4055be3d20265ae at 7a2f2fb73c80 |
| BG1808 | Dani Okafor (engineering) | 2026-12-03 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | ab164bcd54f12db9 at 7a2f2fb73c80 |
| BG1807 | Dani Okafor (engineering) | 2026-12-03 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 3f54e790654ab049 at 9aceb63dab32 |
| BG1808 | Dani Okafor (engineering) | 2026-12-03 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 8f44999b122954e1 at 9aceb63dab32 |
| BG1808 | Dani Okafor (engineering) | 2026-12-04 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 2cc82c9c920fb696 at 5d6c2a284840 |
| BG1808 | Dani Okafor (engineering) | 2026-12-04 | TRUE 4, FALSE 0, UNVERIFIABLE 1 | killed 1, survived 0 | 1389cce202029a84 at 98b2b1a67da2 |
| BG1809 | Dani Okafor (engineering) | 2026-12-05 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 1bbf400616d37ebb at 7689990db49d |
| BG1812 | Dani Okafor (engineering) | 2026-12-05 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 44355132255ba3e8 at 347af3b4e057 |
| BG1813 | Dani Okafor (engineering) | 2026-12-05 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | f027a32ce9fd104f at 4ea76ac2b19d |
| BG1814 | Dani Okafor (engineering) | 2026-12-05 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | e6e0c0e65065dce8 at eba01e5784d6 |
| US1432 | Dani Okafor (engineering) | 2026-12-07 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 5c1e918f313d0ab2 at 84f433d82a15 |
| BG1818 | Dani Okafor (engineering) | 2026-12-07 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | b499638c6a8afe32 at 7847d94ed4c0 |
| BG1815 | Dani Okafor (engineering) | 2026-12-07 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 5a27ba1b68e9b95f at 9183840c0379 |
| US1428 | Dani Okafor (engineering) | 2026-12-07 | TRUE 11, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 0 | ee6deb7afda5a524 at 890fbe9177ff |
| BG1820 | Dani Okafor (engineering) | 2026-12-07 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 6963de11d56f9d61 at 8c6faa931991 |
| US1264 | Dani Okafor (engineering) | 2026-12-07 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 3a3555bfbdf92b14 at 088f9db20c03 |
| US1263 | Dani Okafor (engineering) | 2026-12-07 | TRUE 10, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 0 | b562237ce848ad51 at a319720a1efe |
| US1425 | Dani Okafor (engineering) | 2026-12-07 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 2a3c771834fc92e8 at d84286ba7af3 |
| US1422 | Dani Okafor (engineering) | 2026-12-07 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 3bae11dc785a17e6 at b4b339a2da66 |
| BG1831 | Dani Okafor (engineering) | 2026-12-07 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | d996c56e7f87075f at 45a2d1deef5c |
| US1425 | Dani Okafor (engineering) | 2026-12-07 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 18f99d6ec1370e74 at 05476ab22503 |
| BG1822 | Dani Okafor (engineering) | 2026-12-07 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 94121455bf138061 at 5ff2fab1f2f9 |
| US1433 | Dani Okafor (engineering) | 2026-12-07 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 18d6df149fbee58f at 6f3199dbe5e0 |
| BG1817 | Dani Okafor (engineering) | 2026-12-07 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 329ee6ff3942e6e6 at 7a47f4fec211 |
| BG1832 | Dani Okafor (engineering) | 2026-12-07 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 356d592531be900f at 4ad1a04c2c19 |
| US1426 | Dani Okafor (engineering) | 2026-12-07 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 6305e9a2e392d29d at f78b9c371ab0 |
| BG1817 | Dani Okafor (engineering) | 2026-12-07 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 64d9d0331753bc0d at f5f2a7f67496 |
| US1426 | Dani Okafor (engineering) | 2026-12-07 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 999890d8e72cb849 at 8d3a1efbb7a3 |
| BG1832 | Dani Okafor (engineering) | 2026-12-07 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 6c83d5eb6d4cf10e at 742e4cdd7f98 |
| US1430 | Dani Okafor (engineering) | 2026-12-07 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 6236a39c9cae8bd3 at 170f30d39665 |
| BG1826 | Dani Okafor (engineering) | 2026-12-07 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 1 | 57b8645d2609ebb9 at 082010556be2 |
| US1423 | Dani Okafor (engineering) | 2026-12-07 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | ce52b5d2894262ba at 85eca08796b7 |
| US1430 | Dani Okafor (engineering) | 2026-12-08 | TRUE 6, FALSE 0, UNVERIFIABLE 1 | killed 12, survived 0 | 65959a3bf691f80c at cb12eee247b3 |
| US1424 | Dani Okafor (engineering) | 2026-12-08 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | d3bd4eac01804b8f at a967fae1069c |
| US1431 | Dani Okafor (engineering) | 2026-12-08 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 7c9594d68dca3939 at beef7b88e707 |
| BG1828 | Dani Okafor (engineering) | 2026-12-08 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | fef3ec2a866dd9cf at 7dbc270fa87b |
| BG1819 | Dani Okafor (engineering) | 2026-12-08 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 8de949a44d202707 at 3d8f936eb04f |
| US1431 | Dani Okafor (engineering) | 2026-12-08 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 61e94ea73527fe9e at 78aaf760b9d3 |
| BG1825 | Dani Okafor (engineering) | 2026-12-08 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | e2eafdfe403a20a5 at f8d01e13dabb |
| BG1828 | Dani Okafor (engineering) | 2026-12-08 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 6519ef956f034087 at 27e905c48580 |
| BG1819 | Dani Okafor (engineering) | 2026-12-08 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | a5a15a7d093ba96d at b12371c69e73 |
| US1427 | Dani Okafor (engineering) | 2026-12-08 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | 688224b9e54374b8 at 687e93f47e1d |
| BG1821 | Dani Okafor (engineering) | 2026-12-08 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 2116fb5a6c91dcb8 at e597c512b571 |
| US1428 | Dani Okafor (engineering) | 2026-12-08 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 6fdc10e43121374f at 9f7e4cfa2c89 |
| BG1823 | Dani Okafor (engineering) | 2026-12-08 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 18d239cafd7cf15c at 55d74a41d9a1 |
| BG1824 | Dani Okafor (engineering) | 2026-12-08 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | c91bd8af2a5b3602 at 70f89662234a |
| BG1821 | Dani Okafor (engineering) | 2026-12-08 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | c64cdce43027da95 at c77c890d4857 |
| US1436 | Dani Okafor (engineering) | 2026-12-08 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | f91b4adb28f4a438 at d309635c9994 |
| BG1824 | Dani Okafor (engineering) | 2026-12-08 | TRUE 4, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 0 | 452e2aba9c5d2d35 at 8d7013765abf |
| US1433 | Dani Okafor (engineering) | 2026-12-08 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 0378cf6623774dd6 at db6de70cedaa |
| US1436 | Dani Okafor (engineering) | 2026-12-08 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | c4ce554f14320590 at 98a0ad3ba56e |
| US1434 | Dani Okafor (engineering) | 2026-12-08 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 7a37680e20e3081b at c5ae378a3906 |
| US1429 | Dani Okafor (engineering) | 2026-12-08 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 1ad176db6f91e2bc at 16eefe9baf88 |
| BG1816 | Dani Okafor (engineering) | 2026-12-08 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | c5493200cf7baef9 at 13f0f385deae |
| BG1830 | Dani Okafor (engineering) | 2026-12-08 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 9e950465b1ca5ca9 at 09f9906b1807 |
| BG1827 | Dani Okafor (engineering) | 2026-12-08 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | d4d0466064f56a58 at 0c687bbe66cc |
| US1435 | Dani Okafor (engineering) | 2026-12-08 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | f72078ad76b94763 at 41a3935b678d |
| BG1830 | Dani Okafor (engineering) | 2026-12-08 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 9f7c4b9dc2c4c0e5 at 1d544106bf1a |
| BG1816 | Dani Okafor (engineering) | 2026-12-08 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | f1b2236e07ae250f at 0fb74b85e383 |
| US1429 | Dani Okafor (engineering) | 2026-12-08 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | 6876d5f97db063da at c66fa65e00d0 |
| BG1827 | Dani Okafor (engineering) | 2026-12-08 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 93c1d9cedcab0fb4 at 03b1a82ea8f0 |
| BG1829 | Dani Okafor (engineering) | 2026-12-08 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | bb9538fb6ef2925b at 234f2fb25980 |
| US1435 | Dani Okafor (engineering) | 2026-12-08 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 4d091d21e48274d5 at 93a7e872594c |
| BG1829 | Dani Okafor (engineering) | 2026-12-08 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 15f1c7fd0f860754 at c49e32cf9be0 |
| BG1844 | agent-bg1844 | 2026-12-08 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 9ccc3a17bd40bfc4 at 3679a3eaead8 |
| BG1837 | agent-bg1837 | 2026-12-08 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 7da3446cccafa125 at d1f7b0fd6dff |
| BG1838 | agent-bg1838 | 2026-12-08 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 7b5c4d3ed20e386d at cb494dee6805 |
| BG1837 | agent-bg1837r | 2026-12-09 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 244ca31612faef95 at bfc66c89e306 |
| BG1843 | agent-bg1843 | 2026-12-09 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 28ab43e78ba11edc at 9fdac273fb6f |
| BG1845 | Dani Okafor (engineering) | 2026-12-09 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 8d2d49d2db444bb0 at c57efd00f374 |
| BG1843 | agent-bg1843r | 2026-12-09 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 1577fe6397841b26 at 315e241cf38f |
| BG1847 | agent-bg1847 | 2026-12-09 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 72bf714cb21731f6 at 5435b9bba4b2 |
| BG1853 | agent-bg1853 | 2026-12-09 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | f6899d503504614c at dcf2e6f52ea6 |
| BG1848 | agent-bg1848 | 2026-12-09 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 8f6f4b0505b95d38 at c1e22c317ec9 |
| BG1848 | agent-bg1848r | 2026-12-09 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 3e4c41c0c9f9cd77 at 03c451b32442 |
| BG0964 | agent-bg0964 | 2026-12-09 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | none - no test declared | eaaa5f6e53725946 at df5c2db15e5e |
| BG1740 | agent-bg1740 | 2026-12-09 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | none - no test declared | abe180fb357a75f5 at 58c8f384e2b6 |
| BG1669 | agent-bg1669 | 2026-12-09 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 419d64e881b128d0 at 261efe5ae062 |
| BG1064 | agent-bg1064 | 2026-12-09 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | f989a075ccd7f228 at 67f26d27e347 |
| BG1572 | Dani Okafor (engineering) | 2026-12-09 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | a58ff39909f21d59 at ecebef256b2e |
| BG1670 | agent-bg1670 | 2026-12-09 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | e05c26298e006efa at 661b2401d5fb |
| BG1849 | agent-bg1849 | 2026-12-09 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 0a5bd6a3c1d7e84e at 9cf4791ffb8b |
| BG1841 | agent-bg1841 | 2026-12-09 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | dff92823f506b71d at a25086f5a239 |
| BG1836 | agent-bg1836 | 2026-12-09 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 6e5fa2ca0463c921 at 35cab816f14f |
| BG1146 | agent-bg1146 | 2026-12-09 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | d7cb201bd236ac9f at 7f2ae7958554 |
| BG1200 | agent-bg1200 | 2026-12-09 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 68f37c3e884c304f at 1abe77664539 |
| BG1846 | agent-bg1846 | 2026-12-09 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 4da8804a5101ae9e at cfbfc84d6ee6 |
| BG1849 | agent-bg1849r | 2026-12-09 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 91e7a8092c79669b at 1bdeee671fe2 |
| BG1670 | agent-bg1670r | 2026-12-09 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | ca941654b2d758d9 at 30070e05c50a |
| BG1018 | agent-bg1018 | 2026-12-09 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 5f83cd4379fe4ed0 at 2b02cc0c8ea8 |
| BG1849 | agent-bg1849s | 2026-12-09 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 3a6a77a9811951a4 at 7e33765eafb4 |
| BG1856 | agent-bg1856 | 2026-12-09 | TRUE 1, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 470ff953112a639f at 003840474ebf |
| BG1858 | agent-bg1858 | 2026-12-09 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | df05e60a1fcc570e at 76ba778608dc |
| BG1861 | agent-bg1861 | 2026-12-09 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | a19d0ff7dce58126 at d288c8fdc5a2 |
| BG1859 | agent-bg1859 | 2026-12-09 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 160e3c763f41df7b at 294b42c54ea7 |
| BG1857 | agent-bg1857 | 2026-12-09 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 804ce032646e809e at dcd6693db492 |
| BG1862 | agent-bg1862 | 2026-12-09 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 2096485e28147b59 at 31669925c2ff |
| BG1864 | agent-bg1864 | 2026-12-09 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | e418a1e62d5653f1 at 7d6fa5d25626 |
| BG1865 | agent-bg1865 | 2026-12-09 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 87e54b41d6bead86 at d4916e28c81c |
| BG1863 | agent-bg1863 | 2026-12-09 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | b5c2563a165e6370 at 909a960b3328 |
| BG1865 | agent-bg1865r | 2026-12-09 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 5facb49d7878bdbe at 43955309a7f8 |
| US1437 | agent-us1437 | 2026-12-09 | TRUE 13, FALSE 0, UNVERIFIABLE 1 | killed 12, survived 0 | 62901d787b0a627d at 5888b2b1be66 |
| BG1855 | agent-bg1855 | 2026-12-09 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 6188494b62ad299d at 0af09ee0471b |
| BG1866 | agent-bg1866 | 2026-12-09 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 99dd85fbdd89a20c at e69a40f96942 |
| BG1867 | agent-bg1867 | 2026-12-09 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 2f946c196aa77514 at 7fa64af53d4c |
| BG1868 | agent-bg1868 | 2026-12-09 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 9cdcbc00374c8e10 at f735ea723af7 |
| US1437 | agent-us1437r | 2026-12-09 | TRUE 16, FALSE 0, UNVERIFIABLE 1 | killed 14, survived 0 | d8a94b1dca3b3eac at 3240c533df6d |
| BG1870 | agent-bg1870 | 2026-12-09 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 8aeece4458afaf20 at c25c4fba407d |
| BG1870 | agent-bg1870r | 2026-12-09 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 2af6ca4c81be5228 at 3f611bdf23e5 |
| BG1874 | Dani Okafor (engineering) | 2026-12-10 | TRUE 3, FALSE 0, UNVERIFIABLE 1 | none - no test declared | f823834bd0c0fcbe at 4a22c06b8a49 |
| BG1876 | Dani Okafor (engineering) | 2026-12-10 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 743fd80f777924f6 at 1c5c0e2bf54e |
| BG1873 | Dani Okafor (engineering) | 2026-12-10 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 1 | d0f043e530da70b6 at 2c9b91e5eabf |
| BG1799 | Dani Okafor (engineering) | 2026-12-10 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | b77dbee913db9c26 at 765bb08fed05 |
| BG1875 | Dani Okafor (engineering) | 2026-12-10 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 04a975d28f0c0a3e at f35316065765 |
| BG1874 | Dani Okafor (engineering) | 2026-12-10 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 8d7f5aa7acf29ca4 at 04a7919a5cb1 |
| BG1877 | engineering | 2026-12-10 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | bb9de68485299dad at 04a7919a5cb1 |
| BG1872 | Dani Okafor (engineering) | 2026-12-10 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | abc2ef03ca7af664 at fd3848ea0e17 |
| BG1799 | Dani Okafor (engineering) | 2026-12-10 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 756b7b23b23c4757 at 2e8154515772 |
| BG1833 | Dani Okafor (engineering) | 2026-12-10 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 7e2b33a7d9b626d8 at 168ae218f690 |
| BG0977 | Dani Okafor (engineering) | 2026-12-10 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | cc511e975d232d96 at 1f5412facf5a |
| BG0966 | Dani Okafor (engineering) | 2026-12-10 | TRUE 6, FALSE 0, UNVERIFIABLE 1 | killed 13, survived 0 | d8626b42260b353a at e14cce7f8454 |
| BG0984 | Dani Okafor (engineering) | 2026-12-10 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 1 | a106b86d2d867b99 at 2b2f4bad2098 |
| BG1283 | Dani Okafor (engineering) | 2026-12-10 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | a33ca6c9a2e4d36c at 1bcdf78d137e |
| BG0946 | Dani Okafor (engineering) | 2026-12-10 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 733b33088ba99c80 at cc8fdf132a31 |
| BG1011 | Dani Okafor (engineering) | 2026-12-10 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 9b9f958a86186a9c at 75c6268b2df7 |
| BG1079 | Dani Okafor (engineering) | 2026-12-10 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | bd714e79e213372e at 9b60a5a490f3 |
| BG0984 | Dani Okafor (engineering) | 2026-12-10 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 1aa35df716b1e8bb at 826ca9085004 |
| BG1283 | Dani Okafor (engineering) | 2026-12-10 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | b6b790b81f1c721d at b97184fb04a6 |
| BG1276 | Dani Okafor (engineering) | 2026-12-10 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | b3176e77f58a81c1 at 18c25b413ccb |
| BG0953 | Dani Okafor (engineering) | 2026-12-10 | TRUE 4, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 0 | f0e2b8f2cf22450b at f70f94660e90 |
| BG1566 | Dani Okafor (engineering) | 2026-12-10 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | b435e777eb98908c at 30a801c282bb |
| BG1079 | Dani Okafor (engineering) | 2026-12-10 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 29e1e9890eb79f9f at 327c8e1b8faa |
| BG1793 | Dani Okafor (engineering) | 2026-12-10 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 1ad7823d813687f4 at bd193e78f674 |
| BG1008 | Dani Okafor (engineering) | 2026-12-10 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | a2d672db0b944af5 at 31440e56de5d |
| BG1277 | Dani Okafor (engineering) | 2026-12-10 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 2c1e9b3a272446d4 at 0730427aca7b |
| BG1319 | Dani Okafor (engineering) | 2026-12-10 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 028b6722cacea996 at 4cb343449d84 |
| BG1435 | Dani Okafor (engineering) | 2026-12-10 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | b366f2ee4051b85f at a41913e8dbd8 |
| BG1466 | Dani Okafor (engineering) | 2026-12-10 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | e56353b7078cc798 at 10635a981da9 |
| BG1024 | Dani Okafor (engineering) | 2026-12-10 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | b0c0da03a4a3d364 at 282fe2d03479 |
| BG1860 | Dani Okafor (engineering) | 2026-12-10 | TRUE 8, FALSE 0, UNVERIFIABLE 1 | killed 6, survived 0 | e2968f7ae0c48f8d at 22535d54234b |
| BG1869 | Dani Okafor (engineering) | 2026-12-10 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 023839bbf5f356e9 at 19ef432442ed |
| BG1467 | Dani Okafor (engineering) | 2026-12-10 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | df861e1e9cad19a7 at 22cd48d1ba00 |
| BG1839 | Dani Okafor (engineering) | 2026-12-10 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 3086e335d2df76f7 at f2b3ab26000e |
| BG1840 | Dani Okafor (engineering) | 2026-12-10 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 6f2e16232ad0fd04 at 6477b30f7b6b |
| BG1842 | Dani Okafor (engineering) | 2026-12-10 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 753909d9846d0234 at b275d38eded2 |
| BG1467 | Dani Okafor (engineering) | 2026-12-10 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | d9c72d03ba4704bb at f7116f4c7307 |
| BG1024 | Dani Okafor (engineering) | 2026-12-10 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 2 | 0f91df3e277b8c3a at 57f65a3c9ce9 |
| BG1277 | Dani Okafor (engineering) | 2026-12-10 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | f5c20f6042161b35 at 20dbfa15c4ff |
| BG1842 | Dani Okafor (engineering) | 2026-12-10 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | a59be5d12f562ac5 at 61d356b6b687 |
| BG1319 | Dani Okafor (engineering) | 2026-12-10 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 34d14c5230d3cbc7 at 8ecb20009dc7 |
| BG1829 | Dani Okafor (engineering) | 2026-12-10 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 6b2a62d28487d0ad at 13353ee7336c |
| BG1835 | Dani Okafor (engineering) | 2026-12-10 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 8341c030b3c869d0 at 13353ee7336c |
| BG1613 | Dani Okafor (engineering) | 2026-12-11 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | f9098b8cbf142419 at 448bb83f102e |
| BG1671 | Dani Okafor (engineering) | 2026-12-11 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 2 | f3b7081356c52f46 at 835fc3b498e9 |
| BG1741 | Dani Okafor (engineering) | 2026-12-11 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 1 | ffab33ebd4008ce9 at 9ad57c108919 |
| BG1642 | Dani Okafor (engineering) | 2026-12-11 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 1 | 9d3d4f3e279f00d9 at ea9f73096d3f |
| BG1679 | Dani Okafor (engineering) | 2026-12-11 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | ce53d5c185a82b7b at 129624cf9321 |
| BG1722 | Dani Okafor (engineering) | 2026-12-11 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 915115f364b8cf6d at d6d951b08b37 |
| BG1615 | Dani Okafor (engineering) | 2026-12-11 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | e108969e17c6eb71 at 0c9bbba1d077 |
| BG1665 | Dani Okafor (engineering) | 2026-12-11 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 5c7247459aca05d7 at f66066239d6a |
| BG1787 | Dani Okafor (engineering) | 2026-12-11 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | a1ddd8a48be621dc at 614c03a3df3a |
| BG1878 | Dani Okafor (engineering) | 2026-12-11 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 44d67e8c7e6f9c9c at aede95227426 |
| BG1755 | Dani Okafor (engineering) | 2026-12-11 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | be256f15f1b25bd6 at c15019bde300 |
| BG1615 | Dani Okafor (engineering) | 2026-12-11 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 622aef23f91da315 at 6026a7cfe01f |
| BG1754 | Dani Okafor (engineering) | 2026-12-11 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 1 | 50c6be54ea9a0ed2 at 216b382646ec |
| BG1882 | Dani Okafor (engineering) | 2026-12-11 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 437252daf9a01c73 at b7cf4ae26613 |
| BG1884 | Dani Okafor (engineering) | 2026-12-11 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | e5a5dea54603c9dc at 21e104344300 |
| BG1883 | Dani Okafor (engineering) | 2026-12-11 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | dc5fbc1729659dce at 258ef373fc71 |
| BG1889 | Dani Okafor (engineering) | 2026-12-11 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | fe14f28e6bb98952 at 81ae61a415d3 |
| BG1893 | Dani Okafor (engineering) | 2026-12-11 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 2341198e03238149 at fbcc297fe656 |
| BG1882 | Dani Okafor (engineering) | 2026-12-11 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 7304f9761b5727e3 at 150842a19b1c |
| BG1886 | Dani Okafor (engineering) | 2026-12-11 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | a55204c7b266cc75 at f785b8efdba2 |
| BG1904 | Dani Okafor (engineering) | 2026-12-11 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | 062d858f1431cff8 at 9451a29adce4 |
| BG1891 | Dani Okafor (engineering) | 2026-12-11 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 25, survived 3 | a37480f94498dc26 at 9723753cb5b4 |
| BG1665 | Dani Okafor (engineering) | 2026-12-11 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 5bde4e19a5494009 at 55a0a0b367a5 |
| BG1898 | Dani Okafor (engineering) | 2026-12-11 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | a933ca1e44c4c507 at fdeabe041e83 |
| BG1879 | Dani Okafor (engineering) | 2026-12-11 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | becec67d81bab09c at 01466d104d83 |
| BG1897 | Dani Okafor (engineering) | 2026-12-11 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 9a76c1fea410953d at de3583b3a820 |
| BG1894 | Dani Okafor (engineering) | 2026-12-11 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 2 | b8759dc6c254bc7f at 743ca3d4f52f |
| BG1881 | Dani Okafor (engineering) | 2026-12-11 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 9298f59a781ebef8 at 4445d0f2aa42 |
| BG1890 | Dani Okafor (engineering) | 2026-12-11 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 808ab82d8197f1b7 at 5ad6daa684f3 |
| BG1756 | Dani Okafor (engineering) | 2026-12-11 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 700a476fe0dc4d52 at 1a6f52ae6bc8 |
| BG1884 | Dani Okafor (engineering) | 2026-12-11 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 89205b17cb4d1369 at a84088a55f6c |
| BG1900 | Dani Okafor (engineering) | 2026-12-11 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 2667cc45df8273e8 at 4f7922d590e5 |
| BG1889 | Dani Okafor (engineering) | 2026-12-11 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 5dcfa89d515ac2c8 at a3b26f049155 |
| BG1738 | Dani Okafor (engineering) | 2026-12-11 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 32c1e6f8c3f47d30 at 0e89628cb4bf |
| BG1883 | Dani Okafor (engineering) | 2026-12-11 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 02eddfe8b2f7c1c7 at 7bc8a37ebe1f |
| BG1896 | Dani Okafor (engineering) | 2026-12-11 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | cdee3777444e6293 at c81fb5fc34cb |
| BG1885 | Dani Okafor (engineering) | 2026-12-11 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 270a3c2c5fff4911 at 76f59705426e |
| BG1895 | Dani Okafor (engineering) | 2026-12-11 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | d6bc6dc9abab2373 at 762594a41a43 |
| US1438 | Dani Okafor (engineering) | 2026-12-11 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 1 | db11aa7e703d244f at d08c85ad5da7 |
| BG1907 | Dani Okafor (engineering) | 2026-12-11 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | none - no test declared | e4c82537d7b4938e at 7dc99bfcbfda |
| BG1891 | Dani Okafor (engineering) | 2026-12-11 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | 75fe147effb78ad6 at 6fcc1b28aa14 |
| BG1880 | Dani Okafor (engineering) | 2026-12-11 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | f9576004dad49615 at 8d6624a5e0b1 |
| BG1887 | Dani Okafor (engineering) | 2026-12-11 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 04331f29baef500b at 36f0b9bebd57 |
| BG1906 | Dani Okafor (engineering) | 2026-12-11 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 47d38d7db1b48db8 at b6396852aee8 |
| BG1908 | Dani Okafor (engineering) | 2026-12-11 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 3452b265eecfddb7 at f6112381a0ab |
| BG1909 | Dani Okafor (engineering) | 2026-12-11 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 3c4f9393837b070c at fc79cead7f71 |
| BG1901 | Dani Okafor (engineering) | 2026-12-11 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 1 | b3f78576a3f9f46b at 575dbb143645 |
| BG1885 | Dani Okafor (engineering) | 2026-12-11 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | f7803a9ac46dc62c at 904b5ceba7cf |
| BG1850 | Dani Okafor (engineering) | 2026-12-11 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | eb73becbc14582f2 at 8ffc33ea6d82 |
| BG1733 | Dani Okafor (engineering) | 2026-12-11 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 11d37c2fd94fe771 at 20f1f23e2b3c |
| BG1880 | Dani Okafor (engineering) | 2026-12-11 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 8b52271a4a3f3e6b at 9db5f325c2bd |
| BG1851 | Dani Okafor (engineering) | 2026-12-11 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | bad208198c760af1 at 9c443c235ea1 |
| BG1902 | Dani Okafor (engineering) | 2026-12-11 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | cc02f57383b701aa at 729615e4f5ed |
| BG1852 | Dani Okafor (engineering) | 2026-12-11 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | f270792af63205a1 at 73f15e64f343 |
| BG1696 | Dani Okafor (engineering) | 2026-12-11 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 6ec0a7ee2de92507 at ef749a5059cf |
| BG1888 | Dani Okafor (engineering) | 2026-12-11 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 7db43a52347b5389 at 43c2abea92f3 |
| BG1911 | Dani Okafor (engineering) | 2026-12-11 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | b3e167ec9767381d at 0eb40f30e2ca |
| BG1854 | Dani Okafor (engineering) | 2026-12-11 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | decaecbd508a1a08 at b67cf39afc4a |
| BG1892 | Dani Okafor (engineering) | 2026-12-11 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 22d065ba3d7fb1e2 at c075f35e76f9 |
| BG1851 | Dani Okafor (engineering) | 2026-12-11 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | e6e05385079e4557 at fde30d9ef96a |
| BG1899 | Dani Okafor (engineering) | 2026-12-11 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 7b896f970ff6c8d8 at fcf04156aa74 |
| BG1906 | Dani Okafor (engineering) | 2026-12-11 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 1 | 303a2511462c8cc2 at 3ac4a1692caa |
| BG1913 | Dani Okafor (engineering) | 2026-12-12 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 11a73aff0f4e72a8 at 1e1dbfe0858d |
| BG1915 | Dani Okafor (engineering) | 2026-12-12 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | e79dd3c5f8996f87 at 2dcf6c972022 |
| BG1925 | Dani Okafor (engineering) | 2026-12-12 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | f2ea65b2bfd12828 at b00dd506791b |
| BG1914 | Dani Okafor (engineering) | 2026-12-12 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 37c907c8467b3ebd at d05a2c7e5c51 |
| BG1916 | agent-bg1916 | 2026-12-12 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | b48cecda25337210 at d05a2c7e5c51 |
| BG1926 | Dani Okafor (engineering) | 2026-12-12 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | a6e3bdfecce75f21 at 4e18934d68d4 |
| BG1753 | Dani Okafor (engineering) | 2026-12-12 | TRUE 26, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 1 | ad87a6d6628d138d at 37440e7626d3 |
| BG1912 | Dani Okafor (engineering) | 2026-12-12 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 93b90642ac545d24 at 5e3fec7dc2c1 |
| BG1919 | Dani Okafor (engineering) | 2026-12-12 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 2a31d30aa091bab3 at b163c580577a |
| BG1921 | Dani Okafor (engineering) | 2026-12-12 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 2ab194c3c4e454fb at 6b205e6f2ebf |
| BG1918 | Dani Okafor (engineering) | 2026-12-12 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | df9b99e86acd6e20 at c803691b1b1c |
| BG1923 | Dani Okafor (engineering) | 2026-12-12 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 1 | 92ab369e7483dbf3 at 251199c1eb9c |
| BG1920 | Dani Okafor (engineering) | 2026-12-12 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 1 | 0c77ce26fa452461 at 5254f7f23831 |
| BG1927 | Dani Okafor (engineering) | 2026-12-12 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | 8e37aadabc707b2f at 1974c76aab3c |
| BG1934 | Dani Okafor (engineering) | 2026-12-12 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 1 | b2a0c2d277c4a544 at 4a38c676962d |
| BG1935 | Dani Okafor (engineering) | 2026-12-12 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | c3ae1923b3449cd4 at 53128f8ace47 |
| BG1929 | Dani Okafor (engineering) | 2026-12-12 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 7595e821a69fdf40 at a359748f06eb |
| BG1936 | Dani Okafor (engineering) | 2026-12-12 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | none - no test declared | d1a7d487cf399700 at 0dee6e8fc904 |
| BG1938 | Dani Okafor (engineering) | 2026-12-12 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 3d1a20404854150f at 098a34c56a67 |
| BG1917 | Dani Okafor (engineering) | 2026-12-12 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 2 | 97f08a06579cb8b1 at 6fe285e5f6d8 |
| BG1939 | Dani Okafor (engineering) | 2026-12-12 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | ec4e219e69bdcae0 at ab09e8abff57 |
| BG1932 | Dani Okafor (engineering) | 2026-12-12 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 2 | d54e189681c889dd at 302237778cc1 |
| BG1922 | Dani Okafor (engineering) | 2026-12-12 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | e67622d35f2318ae at 9534f13e7724 |
| BG1912 | Dani Okafor (engineering) | 2026-12-12 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | ba1e7763065be422 at 1a00f5765850 |
| BG1933 | Dani Okafor (engineering) | 2026-12-12 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 1 | 7bf621076de94280 at e718d14b9d53 |
| BG1931 | Dani Okafor (engineering) | 2026-12-12 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 04306b1c61c04593 at 8acaa0f8509c |
| BG1928 | Dani Okafor (engineering) | 2026-12-12 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 8807d489467bb82b at 485825af06a8 |
| BG1919 | Dani Okafor (engineering) | 2026-12-12 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 2c8dbb16211eaebc at b006f1117ba3 |
| BG1944 | Dani Okafor (engineering) | 2026-12-12 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 2 | a34a46960a9a4061 at 0185a3eeceae |
| BG1946 | Dani Okafor (engineering) | 2026-12-12 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 4d71428b34f9b0b5 at 16787b5e3634 |
| BG1927 | Dani Okafor (engineering) | 2026-12-12 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 29, survived 0 | a5f47448e4a6bd5d at 78f807e7c772 |
| BG1905 | Dani Okafor (engineering) | 2026-12-12 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | a1a2a7b96de43b65 at 4149bdbc4549 |
| BG1885 | Dani Okafor (engineering) | 2026-12-13 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 9301db245d3a1443 at 7af7df93593e |
| BG1937 | Dani Okafor (engineering) | 2026-12-13 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 8abe8e7e702cd638 at 0a2b4500f104 |
| BG1943 | Dani Okafor (engineering) | 2026-12-13 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 7c3f17e11431957d at 948a181e03a5 |
| BG1940 | Dani Okafor (engineering) | 2026-12-13 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 1 | 1a648ab18576f4d9 at 97f802479e16 |
| BG1924 | Dani Okafor (engineering) | 2026-12-13 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 1 | c6f424012f38c790 at 2ee38bcbf897 |
| BG1942 | Dani Okafor (engineering) | 2026-12-13 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 77d33b42ebd6557c at 3bdcb21b1c79 |
| BG1950 | Dani Okafor (engineering) | 2026-12-13 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 1 | 4bc3ec65c76114ac at fd4a96993bac |
| BG1930 | Dani Okafor (engineering) | 2026-12-13 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 06b13ce59ab9ee5d at e292a429acf7 |
| BG1951 | Dani Okafor (engineering) | 2026-12-13 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 1 | 238802fff88a098f at a5e7a11ecb66 |
| BG1941 | Dani Okafor (engineering) | 2026-12-13 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 1 | e32d49bcc93d76ee at 50c0885d2dfc |
| BG1965 | Dani Okafor (engineering) | 2026-12-13 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 1 | 1ff0ef42001ba281 at fcfafaf03fc5 |
| BG1952 | Dani Okafor (engineering) | 2026-12-14 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 1 | f1736f6c4ca07f65 at add1bc8743db |
| BG1960 | Dani Okafor (engineering) | 2026-12-14 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 3b312b43b5a5a86a at 31dbb3883ae4 |
| BG1964 | Dani Okafor (engineering) | 2026-12-14 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 1 | 8d80f5ae5e7005a6 at 207c54275983 |
| BG1956 | Dani Okafor (engineering) | 2026-12-14 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 6921e1b4e19d16f8 at d170e68fc411 |
| BG1954 | Dani Okafor (engineering) | 2026-12-14 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 4ed97063a63bdaa3 at 002f47b35b1a |
| BG1955 | Dani Okafor (engineering) | 2026-12-14 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 1b30e35ba571425a at f7059cd55973 |
| BG1953 | Dani Okafor (engineering) | 2026-12-14 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 593b74acbc6b9f30 at 3c4e0c4c4690 |
| BG1957 | Dani Okafor (engineering) | 2026-12-14 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 3 | bb3177346a13511a at eb4ad33e67c8 |
| BG1964 | Dani Okafor (engineering) | 2026-12-14 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 21, survived 0 | 40d2358380721b74 at c3c4aa189a46 |
| BG1967 | Dani Okafor (engineering) | 2026-12-14 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 944c8c901b93da4e at e30e57227098 |
| BG1958 | Dani Okafor (engineering) | 2026-12-14 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 9aabe843000f09d7 at 55749db87f4c |
| BG1959 | Dani Okafor (engineering) | 2026-12-14 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 9d015235d8c87dd7 at 12586fab8ced |
| BG1966 | Dani Okafor (engineering) | 2026-12-14 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 05c6327c032de492 at 4a0dbe66131b |
| BG1963 | Dani Okafor (engineering) | 2026-12-14 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | a96e2836c400c3e2 at e51f563b9edf |
| BG1959 | Dani Okafor (engineering) | 2026-12-14 | TRUE 25, FALSE 0, UNVERIFIABLE 0 | killed 22, survived 0 | 7271e2ee5e674a6e at c21bbdd8e2a9 |
| BG1961 | Dani Okafor (engineering) | 2026-12-14 | TRUE 26, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 2 | 7e60eef1a6a1bef2 at 14ab51c2e362 |
| BG1962 | Dani Okafor (engineering) | 2026-12-14 | TRUE 25, FALSE 0, UNVERIFIABLE 0 | killed 28, survived 1 | ff84d85f47c6bd1e at ad7f1ccc83c0 |
| BG1973 | Dani Okafor (engineering) | 2026-12-14 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 2 | ce02dca317837a59 at 6ffa854ea7ef |
| BG1969 | Dani Okafor (engineering) | 2026-12-14 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 663c10d17fbce251 at 39cee5a6a4e0 |
| BG1970 | Dani Okafor (engineering) | 2026-12-14 | TRUE 23, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 129381e5402c6070 at 236f4e1a16dc |
| BG1969 | Dani Okafor (engineering) | 2026-12-14 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 0ec3b3a241c69e36 at 0d75775540e7 |
| BG1969 | Dani Okafor (engineering) | 2026-12-14 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 1 | 7f9f3bf4bc44abd7 at 763ba1ad244f |
| BG1970 | Dani Okafor (engineering) | 2026-12-14 | TRUE 21, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 595733359eeb6473 at c70a22075038 |
| US1439 | Dani Okafor (engineering) | 2026-12-14 | TRUE 32, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 77c99380bcf376fb at aa52af68546e |
| BG1981 | Dani Okafor (engineering) | 2026-12-14 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | none - no test declared | cc2fbf9f2e99d7ed at 4def93a4b1b2 |
| US1440 | Dani Okafor (engineering) | 2026-12-14 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | cf4723e273e315e5 at 39ad003043ff |
| US1444 | Dani Okafor (engineering) | 2026-12-14 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | f92c324735e53d69 at 8876de97735c |
| US1440 | Dani Okafor (engineering) | 2026-12-14 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 27, survived 0 | 3e530512aafa9343 at 1cda3bcf13ae |
| BG2002 | Dani Okafor (engineering) | 2026-12-14 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | none - no test declared | e92a274ec6b7e4e1 at 12b59ed5f158 |
| US1443 | Dani Okafor (engineering) | 2026-12-14 | TRUE 13, FALSE 0, UNVERIFIABLE 1 | killed 24, survived 0 | bd826b6e239a8c52 at 2181fcbd0a66 |
| US1446 | Dani Okafor (engineering) | 2026-12-14 | TRUE 22, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | a397382cb481e538 at b4e9824e403c |
| US1443 | Dani Okafor (engineering) | 2026-12-14 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 37, survived 0 | 5b6602e584542eef at e53a58c1bfdc |
| US1446 | Dani Okafor (engineering) | 2026-12-14 | TRUE 20, FALSE 0, UNVERIFIABLE 1 | killed 14, survived 0 | ded037129a2eb289 at e5e469dc601c |
| US1442 | Dani Okafor (engineering) | 2026-12-14 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 1 | 2fc3b8949432e10a at cab1b63f8660 |
| BG2003 | Dani Okafor (engineering) | 2026-12-14 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 10616684ecfd2be9 at 09f1f4dbffc6 |
| US1441 | Dani Okafor (engineering) | 2026-12-15 | TRUE 15, FALSE 0, UNVERIFIABLE 1 | killed 17, survived 0 | 072e60dc0bab9abb at dc9082a04a81 |
| US1442 | Dani Okafor (engineering) | 2026-12-15 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 1 | b500fd809dc15014 at d265a243a340 |
| US1445 | Dani Okafor (engineering) | 2026-12-15 | TRUE 12, FALSE 0, UNVERIFIABLE 1 | killed 13, survived 0 | 08c750ce06e9d5aa at c62db14d269d |
| BG2010 | Dani Okafor (engineering) | 2026-12-15 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 8eae7bf2dbc1772f at 49fd3cbec8ef |
| BG2010 | Dani Okafor (engineering) | 2026-12-15 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 1 | 86e98dfc8077bb51 at 38be39d6fe0c |
| BG2012 | agent-a0eb0f781cbde334c | 2026-12-15 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 712ce7226d986936 at 67569a9d988f |
| BG2013 | agent-a0eb0f781cbde334c | 2026-12-15 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 1803249c1fdf246e at 67569a9d988f |
| BG2014 | agent-a0eb0f781cbde334c | 2026-12-15 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 1436d626c5c9def1 at 67569a9d988f |
| BG2015 | Dani Okafor (engineering) | 2026-12-15 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | none - no test declared | d21238589e0ebd9f at be79d9ddee72 |
| BG2017 | Dani Okafor (engineering) | 2026-12-15 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | none - no test declared | b5a401dbd9f382ad at 5cbbe2fdda1d |
| BG2021 | Dani Okafor (engineering) | 2026-12-15 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | none - no test declared | d157e0e5bdd6da49 at 3fb23f42a1c9 |
| BG2019 | Dani Okafor (engineering) | 2026-12-15 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 98f06a73636b316d at a441d3fb97dc |
| BG2018 | Dani Okafor (engineering) | 2026-12-15 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 29998196eddc8c84 at b6a2b2756fa3 |
| US1447 | Dani Okafor (engineering) | 2026-12-15 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 0f69e20677a65065 at 77a10a3b6f4d |
| BG2034 | Dani Okafor (engineering) | 2026-12-15 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 1 | e572adcfca9abc40 at 506f02b261e0 |
| BG2035 | Dani Okafor (engineering) | 2026-12-15 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 1 | 78d0f590f89b9180 at f7dbd77eab5b |
| BG2035 | Dani Okafor (engineering) | 2026-12-15 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 1 | 3037bab5a8bccb14 at 660e5e80ab9d |
| BG1983 | Dani Okafor (engineering) | 2026-12-16 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 218c9f482c05aa27 at 85716899c805 |
| BG1992 | Dani Okafor (engineering) | 2026-12-16 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | none - no test declared | b21fcbb3d0413049 at 78a31f73e9c5 |
| BG1985 | Dani Okafor (engineering) | 2026-12-16 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | none - no test declared | a12af3840b1ebe12 at 5fadfcb1e764 |
| BG1997 | Dani Okafor (engineering) | 2026-12-16 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | none - no test declared | fb721676a8e0e6aa at 4dfd1f442727 |
| BG1968 | Dani Okafor (engineering) | 2026-12-16 | TRUE 11, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 0 | 00fdeebb1c5f337a at 6f2b9ee3b79b |
| BG1991 | Dani Okafor (engineering) | 2026-12-16 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | bad472fcc6fb8492 at aec3f7974d48 |
| BG1986 | Dani Okafor (engineering) | 2026-12-16 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 2 | ad53f247c78f2699 at 861b3b8c8b3e |
| BG2027 | Dani Okafor (engineering) | 2026-12-16 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 21cdcdc6a9db7fa5 at 3ab6962e99f1 |
| BG2007 | Dani Okafor (engineering) | 2026-12-16 | TRUE 18, FALSE 0, UNVERIFIABLE 2 | killed 10, survived 0 | 6686a7844d9b89f0 at 6454bf5a5308 |
| BG2006 | Dani Okafor (engineering) | 2026-12-16 | TRUE 16, FALSE 0, UNVERIFIABLE 1 | killed 13, survived 0 | a62732353ed84c82 at 7f0e05f773a0 |
| BG1984 | Dani Okafor (engineering) | 2026-12-16 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 42f994686744efc4 at daa74b435201 |
| US1448 | Dani Okafor (engineering) | 2026-12-16 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 1 | b12e0e6962d27526 at f4892835b730 |
| BG1976 | Dani Okafor (engineering) | 2026-12-16 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 1 | 04386a56ac3e684d at 38380da13c3f |
| BG1980 | Dani Okafor (engineering) | 2026-12-16 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 567cf08f476987d1 at 102a996d26fb |
| BG1974 | Dani Okafor (engineering) | 2026-12-16 | TRUE 20, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 0 | 32a77f6282a6f141 at 83988a92652d |
| BG2025 | Dani Okafor (engineering) | 2026-12-16 | TRUE 25, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 1 | c4428d45ef3c0eb2 at e0f818be56b1 |
| BG2001 | Dani Okafor (engineering) | 2026-12-16 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 1 | 6784c79b1cd6e5d7 at d03691105bb8 |
| BG1988 | Dani Okafor (engineering) | 2026-12-16 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | none - no test declared | cfda7ff517ae0566 at 8ccd56ba86cf |
| BG1982 | Dani Okafor (engineering) | 2026-12-16 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 8e8873588c39a754 at 75f0953ab813 |
| BG2026 | Dani Okafor (engineering) | 2026-12-16 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 5a5bb5bc8baa7b16 at 58c3a89313af |
| BG1977 | Dani Okafor (engineering) | 2026-12-16 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 1d43f8e3d8687264 at 50d50266e504 |
| BG1978 | Dani Okafor (engineering) | 2026-12-16 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 1fb2c556452183f3 at 70746e375cb6 |
| BG1994 | Dani Okafor (engineering) | 2026-12-16 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | c2d72c9fd8df078e at aa5dfc70dff2 |
| BG1976 | Dani Okafor (engineering) | 2026-12-16 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 1 | 86e1586e6f7de660 at 71c378b4ad06 |
| BG2033 | Dani Okafor (engineering) | 2026-12-16 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | f2c2a39ecc0846e5 at 9a98fa988117 |
| BG2027 | Dani Okafor (engineering) | 2026-12-16 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | 4d659c8f43fc7a74 at 1463877cb1fc |
| BG1975 | Dani Okafor (engineering) | 2026-12-16 | TRUE 9, FALSE 0, UNVERIFIABLE 1 | killed 7, survived 0 | 4ac20b98db40dd19 at d7f9be7509b0 |
| BG1993 | Dani Okafor (engineering) | 2026-12-16 | TRUE 14, FALSE 0, UNVERIFIABLE 1 | killed 13, survived 0 | 87d87fc49c37deb0 at a927cb24ad29 |
| BG1996 | Dani Okafor (engineering) | 2026-12-16 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | d81536a8f0dfaeb2 at 8bad3294f1b5 |
| BG1987 | Dani Okafor (engineering) | 2026-12-16 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 1 | 7025eb68c9428d85 at 081daf082460 |
| BG1995 | Dani Okafor (engineering) | 2026-12-16 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | 5f63e4c4cf57c6e9 at 650b89be79c8 |
| BG2004 | Dani Okafor (engineering) | 2026-12-16 | TRUE 9, FALSE 0, UNVERIFIABLE 1 | killed 7, survived 0 | 9ac9c5d5b59f82dc at a7a95ac849da |
| BG1999 | Dani Okafor (engineering) | 2026-12-16 | TRUE 14, FALSE 0, UNVERIFIABLE 1 | killed 10, survived 0 | fdbf726de330e72f at cef53984d32e |
| BG2008 | Dani Okafor (engineering) | 2026-12-16 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 2b98bc1323173a79 at 243bea22792f |
| BG2022 | Dani Okafor (engineering) | 2026-12-16 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 2f4a487d992841dd at 6596f70e9444 |
| BG2032 | Dani Okafor (engineering) | 2026-12-16 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 487094fbdafd4f9f at eaf1d0197549 |
| BG2023 | Dani Okafor (engineering) | 2026-12-16 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 7806fd030e583e42 at 3769c5157d40 |
| BG2039 | Dani Okafor (engineering) | 2026-12-16 | TRUE 4, FALSE 0, UNVERIFIABLE 1 | none - no test declared | 64b5e93dfc5476a6 at e3a87cf29275 |
| BG1999 | Dani Okafor (engineering) | 2026-12-16 | TRUE 11, FALSE 0, UNVERIFIABLE 1 | killed 18, survived 0 | eb2b2f01d538fcaf at e88c512034f3 |
| BG2005 | Dani Okafor (engineering) | 2026-12-16 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 4c85fa7870b7ec89 at d8d3c09f04a7 |
| BG2023 | Dani Okafor (engineering) | 2026-12-16 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 0187c680a320903f at 88c5dc063edd |
| BG1987 | Dani Okafor (engineering) | 2026-12-16 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 2 | ccb5cab3728cf828 at 294865a1080f |
| BG1993 | Dani Okafor (engineering) | 2026-12-16 | TRUE 15, FALSE 0, UNVERIFIABLE 1 | killed 15, survived 0 | a1c2a09e1308e4d6 at 4bca92d28b34 |
| BG1995 | Dani Okafor (engineering) | 2026-12-16 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 6d2ae630ab737e9a at dcefbb215c59 |
| BG2032 | Dani Okafor (engineering) | 2026-12-16 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | ee83a6b9a4766bf0 at b8db3dcdcd9b |
| BG2011 | Dani Okafor (engineering) | 2026-12-16 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | ce61592a300365a3 at 72c17c64a51e |
| BG2028 | Dani Okafor (engineering) | 2026-12-16 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | f804fe88f713d23d at a8e4a9cd5d8f |
| BG2029 | Dani Okafor (engineering) | 2026-12-16 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 4de7b707a1fddf5e at cb3d771b3771 |
| BG2040 | Dani Okafor (engineering) | 2026-12-16 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | d27182f37cd24baf at 8e1dfa41ab76 |
| BG2041 | Dani Okafor (engineering) | 2026-12-16 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | b12eadf8325958a3 at 39f17188fc95 |
| BG2043 | Dani Okafor (engineering) | 2026-12-16 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 2d42ee9ba3d208de at df078fb5e7d7 |
| BG2042 | Dani Okafor (engineering) | 2026-12-16 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 3 | 1319fb68ca7c50a9 at ffbf68fd0ebf |
| BG1945 | Dani Okafor (engineering) | 2026-12-16 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | e312856880eda6fa at fbcf373990b1 |
| BG1945 | Dani Okafor (engineering) | 2026-12-16 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 96c5c0dd4a4e0241 at fe45f739a474 |
| BG1971 | Dani Okafor (engineering) | 2026-12-16 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | fb9ba980433eb420 at 749819f93efd |
| BG1972 | Dani Okafor (engineering) | 2026-12-16 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 9542a8223923eb63 at 4effc5e6643a |
| BG2009 | Dani Okafor (engineering) | 2026-12-16 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 697ae8b3b89b81ee at 8a5bf685ef37 |
| BG1989 | Dani Okafor (engineering) | 2026-12-16 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 676f1af9f364fc72 at b95857b057de |
| BG1971 | Dani Okafor (engineering) | 2026-12-16 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | ff9c2f033ba823da at a01c1cf69585 |
| BG1990 | Dani Okafor (engineering) | 2026-12-16 | TRUE 6, FALSE 0, UNVERIFIABLE 2 | killed 3, survived 0 | 7a120f58210f88b0 at 2454e777fd20 |
| BG2024 | Dani Okafor (engineering) | 2026-12-16 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 516f6bed8cadd5ea at 6e49007da66b |
| BG1998 | Dani Okafor (engineering) | 2026-12-16 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 2a52f4981eb706fb at 559bf6549da4 |
| BG1989 | Dani Okafor (engineering) | 2026-12-16 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 21, survived 0 | 86bcc2d715f8e7bb at 64ff4cbdac28 |
| BG2000 | Dani Okafor (engineering) | 2026-12-16 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 32695c5fa985cc4f at 60357856384c |
| BG2050 | Dani Okafor (engineering) | 2026-12-16 | TRUE 4, FALSE 0, UNVERIFIABLE 2 | killed 2, survived 1 | ae65d8094589dce7 at 2c7bc3e5dd3e |
| BG2030 | Dani Okafor (engineering) | 2026-12-16 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 21eeba81ca3067c0 at cd465fc676cf |
| BG1998 | Dani Okafor (engineering) | 2026-12-16 | TRUE 7, FALSE 0, UNVERIFIABLE 1 | killed 10, survived 0 | ea9b12a23446ae72 at 7c0465715bb4 |
| BG2031 | Dani Okafor (engineering) | 2026-12-16 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | c07844109f9aa1f4 at 4978d5c0d42d |
| BG2000 | Dani Okafor (engineering) | 2026-12-16 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | d75c183b1a270d81 at e101a7f63ecd |
| BG2031 | Dani Okafor (engineering) | 2026-12-16 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 096a0c8c7a78cfa8 at e56404a206cf |
| US1449 | Dani Okafor (engineering) | 2026-12-16 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | e3f0910e56d6f36f at 19458e1dd961 |
| US1456 | Dani Okafor (engineering) | 2026-12-16 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 3475754afb698509 at 49705eb9069d |
| US1457 | Dani Okafor (engineering) | 2026-12-16 | TRUE 10, FALSE 0, UNVERIFIABLE 1 | killed 8, survived 0 | 3489899beaf5feba at 0128867be6fc |
| US1450 | Dani Okafor (engineering) | 2026-12-16 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 8ebc3ba985306d2b at 954dcf182844 |
| US1461 | Dani Okafor (engineering) | 2026-12-16 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 722cc4b008eb814c at 3b05ce585cd8 |
| US1457 | Dani Okafor (engineering) | 2026-12-16 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 0a5a3c02a84ef3f2 at 6bd0094d4e68 |
| US1451 | Dani Okafor (engineering) | 2026-12-16 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | ba317e8c3cd67feb at fb432435327e |
| US1396 | Dani Okafor (engineering) | 2026-12-16 | TRUE 15, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 0 | bc9c1b22ea3b11c6 at 28e845906f59 |
| US1452 | Dani Okafor (engineering) | 2026-12-16 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | dd826ff4730f7456 at dddb3e642712 |
| US1251 | Dani Okafor (engineering) | 2026-12-16 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | b9c9008025003d10 at 583f3f92b14d |
| US1396 | Dani Okafor (engineering) | 2026-12-16 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 1 | 4a25432f00c0f973 at c6a66fccb1d7 |
| BG2063 | Dani Okafor (engineering) | 2026-12-16 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 701bb6adea2aca45 at 0b86c953f067 |
| US1453 | Dani Okafor (engineering) | 2026-12-16 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 0fa93f89916ae01d at d21fc2f2f923 |
| US1458 | Dani Okafor (engineering) | 2026-12-16 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | e400a356f6493c7c at 5fbb812d28d1 |
| US1459 | Dani Okafor (engineering) | 2026-12-16 | TRUE 7, FALSE 0, UNVERIFIABLE 1 | killed 6, survived 0 | b1adae58cba12037 at cc05e26c130a |
| US1398 | Dani Okafor (engineering) | 2026-12-16 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 7d7f5ba34df90040 at 89d1e02f79e5 |
| US1252 | Dani Okafor (engineering) | 2026-12-16 | TRUE 9, FALSE 0, UNVERIFIABLE 1 | killed 8, survived 0 | 3f2aa6288536fe1c at 323c298474c4 |
| US1397 | Dani Okafor (engineering) | 2026-12-16 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | bf6b21cc29409b0b at eddae823ba8d |
| US1454 | Dani Okafor (engineering) | 2026-12-16 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 9018976c79a8ecba at 7086bb4b1d15 |
| US1455 | Dani Okafor (engineering) | 2026-12-16 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | aa69436c379340ff at 977914abcac0 |
| US1252 | Dani Okafor (engineering) | 2026-12-16 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 7cb50b87ea86078b at b49fd3f8b52f |
| US1458 | Dani Okafor (engineering) | 2026-12-16 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 25217653a52e26df at ede4821fc52a |
| US1462 | Dani Okafor (engineering) | 2026-12-16 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 983bfde8d6cbaa0f at cccc2431476e |
| US1398 | Dani Okafor (engineering) | 2026-12-16 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 1abf7a3c6a87472d at 1e6068b66cc3 |
| US1460 | Dani Okafor (engineering) | 2026-12-16 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 581f6678e145de18 at 2a0309f96931 |
| US1399 | Dani Okafor (engineering) | 2026-12-16 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | d5eedb7b986a80ae at 75476284ff39 |
| BG2036 | Dani Okafor (engineering) | 2026-12-17 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 7145a97dc1d99223 at 27cf27481ede |
| BG2038 | Dani Okafor (engineering) | 2026-12-17 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 91755e96bf09d50b at 9e2f8fcec72c |
| BG2059 | Dani Okafor (engineering) | 2026-12-17 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 80769cb8f8f45fde at 31fee8bbd945 |
| BG2048 | Dani Okafor (engineering) | 2026-12-17 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 4329c691b3cab11f at fcdba7920e83 |
| BG2047 | Dani Okafor (engineering) | 2026-12-17 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 82a1bf4df0fffeb5 at a1a3a2d145eb |
| BG2062 | Dani Okafor (engineering) | 2026-12-17 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 475c591331097f24 at 32b69c0da47b |
| BG2047 | Dani Okafor (engineering) | 2026-12-17 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | b8a98b2875961822 at c96ce10fafdd |
| BG2061 | Dani Okafor (engineering) | 2026-12-17 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 4222ede797b23046 at 064c96888e5c |
| BG2064 | Dani Okafor (engineering) | 2026-12-17 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | b0e5813942f7e21d at 0f314deecc39 |
| BG2048 | Dani Okafor (engineering) | 2026-12-17 | TRUE 4, FALSE 0, UNVERIFIABLE 2 | killed 5, survived 1 | 2296193a6c5f72b1 at fe653872cf6b |
| BG2065 | Dani Okafor (engineering) | 2026-12-17 | TRUE 5, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 1 | f42fd03a46f6e556 at a6abe20cdadb |
| BG2046 | Dani Okafor (engineering) | 2026-12-17 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 01b9e56faf42a5f1 at 1748f0747973 |
| BG2068 | Dani Okafor (engineering) | 2026-12-17 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | bdadfbec7729762a at 34a01f1e86bc |
| BG2066 | Dani Okafor (engineering) | 2026-12-17 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 56dd79b3249a6472 at e521cea373e7 |
| BG2067 | Dani Okafor (engineering) | 2026-12-17 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | da5c01d641729f78 at fdd49b32665a |
| BG2051 | Dani Okafor (engineering) | 2026-12-17 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 80b9f424ac1cc2ce at cbc3435bcf9a |
| BG2064 | Dani Okafor (engineering) | 2026-12-17 | TRUE 4, FALSE 0, UNVERIFIABLE 1 | killed 3, survived 0 | a91a84dbf628430d at c1dd06d45d66 |
| BG2065 | Dani Okafor (engineering) | 2026-12-17 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | f8288503244f691e at 2aafa341408f |
| BG2037 | Dani Okafor (engineering) | 2026-12-17 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 115858fbe86ef804 at c93463ef63ea |
| BG2044 | Dani Okafor (engineering) | 2026-12-17 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 165f4027510d2bd0 at 6cef22c0e557 |
| BG2069 | Dani Okafor (engineering) | 2026-12-17 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 245f5f71d1e9010f at b19ca1a2fb41 |
| BG2046 | Dani Okafor (engineering) | 2026-12-17 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | aae1a74d0b687a3b at ebf240e2c8d4 |
| BG2057 | Dani Okafor (engineering) | 2026-12-17 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | b535fa034e53c2d3 at 83980ad5e4cb |
| BG2071 | Dani Okafor (engineering) | 2026-12-17 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 3093928bdd1c3433 at 71a0216616cb |
| BG2055 | Dani Okafor (engineering) | 2026-12-17 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | d237c6c9cda4c8bf at ad93ec3fba17 |
| BG2049 | Dani Okafor (engineering) | 2026-12-17 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | afacb2950605fbc4 at 17d59552a73d |
| BG2079 | Dani Okafor (engineering) | 2026-12-17 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 3a19d7c26dac75ad at b54f5cf539cb |
| BG2053 | Dani Okafor (engineering) | 2026-12-17 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | d62986056bc803a0 at 33a32b1f57df |
| BG2071 | Dani Okafor (engineering) | 2026-12-17 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 10f45770366695a1 at 7b2d5ad2b327 |
| BG2072 | Dani Okafor (engineering) | 2026-12-17 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 0b023d3d76e75d62 at 0f9c9a5ee50f |
| BG2054 | Dani Okafor (engineering) | 2026-12-17 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | cd98081d8a376e24 at 78a555e2da5d |
| BG2074 | Dani Okafor (engineering) | 2026-12-17 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | c184d7d072e658d1 at 7ef6bed6d69a |
| BG2049 | Dani Okafor (engineering) | 2026-12-17 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 2 | c8e63ee232c34b29 at 65e76c7403ef |
| BG2037 | Dani Okafor (engineering) | 2026-12-17 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | c8f74194dd2147dc at 85fcd05ca985 |
| BG2077 | Dani Okafor (engineering) | 2026-12-17 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | dbd4a5dcc82032dc at c214417b8546 |
| BG2072 | Dani Okafor (engineering) | 2026-12-17 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 2c9d0915bdf0ae0c at a0f56eb0bf27 |
| BG2057 | Dani Okafor (engineering) | 2026-12-17 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | f2bdb68b98adab8d at 10952d481069 |
| BG2070 | Dani Okafor (engineering) | 2026-12-17 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | efdbc48466b0ae0a at 3aeadba663dc |
| BG2074 | Dani Okafor (engineering) | 2026-12-17 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 54a68d45a31033ce at 6d3d06730d8d |
| US1464 | Dani Okafor (engineering) | 2026-12-17 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 7bff105b66a85aee at 077e12f7e0d4 |
| BG2056 | Dani Okafor (engineering) | 2026-12-17 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | b37b6afaa3bab22c at ac7820517f81 |
| US1463 | Dani Okafor (engineering) | 2026-12-17 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 5ae710c92646203a at 27134877bdc4 |
| BG2058 | Dani Okafor (engineering) | 2026-12-17 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 47be416178547bad at 950f52c748ab |
| BG2078 | Dani Okafor (engineering) | 2026-12-17 | TRUE 5, FALSE 0, UNVERIFIABLE 1 | killed 6, survived 1 | e38fc37866a8a69c at 6a6587a91403 |
| BG2073 | Dani Okafor (engineering) | 2026-12-17 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 94085dad37f9a942 at bf85246c00db |
| BG2052 | Dani Okafor (engineering) | 2026-12-17 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 96997872c861ed05 at c4a9003d5888 |
| BG2056 | Dani Okafor (engineering) | 2026-12-17 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 3 | 85d1748453637b79 at cb9a45eb6692 |
| BG2075 | Dani Okafor (engineering) | 2026-12-17 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | d1e9a56014347e7b at 8bae25319463 |
| BG2060 | Dani Okafor (engineering) | 2026-12-17 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 70166676b9a40b55 at 9068ac0f4dac |
| BG2080 | Dani Okafor (engineering) | 2026-12-17 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 4d926469d5eb3f06 at 136daa336ba4 |
| BG2076 | Dani Okafor (engineering) | 2026-12-17 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | d8e8438af603f9ff at 75aa020e7524 |
| BG2080 | Dani Okafor (engineering) | 2026-12-17 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | ead2cb60cb806732 at 69d90d625d4f |
| BG2045 | Dani Okafor (engineering) | 2026-12-17 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | d1f53a8947cc1684 at cfb4d8ef6320 |
| BG2081 | Dani Okafor (engineering) | 2026-12-17 | TRUE 5, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 0 | 8ceb891c584f23f0 at 5fc196c8f460 |
| BG2080 | Dani Okafor (engineering) | 2026-12-17 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 650b3ec3c3b26659 at ec28df21e340 |
| BG2081 | Dani Okafor (engineering) | 2026-12-17 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | fa86d3e2feb2cae1 at ec28df21e340 |
| BG2090 | Dani Okafor (engineering) | 2026-12-17 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | dc9e63448329e3c3 at 6bcfd7b56900 |
| BG2091 | Dani Okafor (engineering) | 2026-12-17 | TRUE 12, FALSE 0, UNVERIFIABLE 1 | none - no test declared | d10ccd626857a9e3 at 1609f393e535 |
| BG2090 | Dani Okafor (engineering) | 2026-12-17 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 5a13a099c34dc42a at 1609f393e535 |
| BG2092 | Dani Okafor (engineering) | 2026-12-17 | TRUE 5, FALSE 0, UNVERIFIABLE 4 | none - no test declared | f04d79250cf597cb at a43e584cfc7c |
| BG2093 | Dani Okafor (engineering) | 2026-12-17 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | none - no test declared | d841291918c8d9e6 at 12c9dbcdde10 |
| US1465 | Dani Okafor (engineering) | 2026-12-17 | TRUE 23, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 1 | a78ae504d36e52de at 86a9687b728a |
| BG2089 | Dani Okafor (engineering) | 2026-12-18 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 08fb5cb71b2f9bae at 5ae500726e66 |
| BG2097 | Dani Okafor (engineering) | 2026-12-18 | TRUE 9, FALSE 0, UNVERIFIABLE 1 | none - no test declared | ae059336ca030b08 at 9e32d672c8ef |
| BG2088 | Dani Okafor (engineering) | 2026-12-18 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 7941caffcf26b594 at d88ede98e737 |
| BG2082 | Dani Okafor (engineering) | 2026-12-18 | TRUE 17, FALSE 0, UNVERIFIABLE 1 | killed 13, survived 0 | 4ff454ea8dd0b974 at 902624e0796f |
| BG2086 | Dani Okafor (engineering) | 2026-12-19 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 1 | c27065f03e5a82a7 at 195811c580c5 |
| BG2083 | Dani Okafor (engineering) | 2026-12-19 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | f341215183c11e7d at d24e106cc14c |
| BG2087 | Dani Okafor (engineering) | 2026-12-19 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | aae18e48d9dbf4b2 at 19546e7857d3 |
| BG2082 | Dani Okafor (engineering) | 2026-12-19 | TRUE 15, FALSE 0, UNVERIFIABLE 1 | killed 17, survived 0 | 8df8a1e5e01e5eea at c4f45dfcad47 |
| BG2083 | Dani Okafor (engineering) | 2026-12-19 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 362e8ac342fc53bc at e08dae3a2460 |
| BG2087 | Dani Okafor (engineering) | 2026-12-19 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 215fe0d1f79b556d at 82df5ca547dd |
| BG2084 | Dani Okafor (engineering) | 2026-12-19 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 0 | d70967c5c8e17a59 at 810c95737ef4 |
| BG2098 | Dani Okafor (engineering) | 2026-12-19 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 0bcd092fb984cb37 at 05d7f3ce4987 |
| BG2084 | Dani Okafor (engineering) | 2026-12-20 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 29, survived 0 | 36fb780c467490d2 at 06ad339d5345 |
| BG2085 | Dani Okafor (engineering) | 2026-12-20 | TRUE 16, FALSE 0, UNVERIFIABLE 2 | killed 15, survived 0 | cca12be3728782b2 at fb147792c5f2 |
| BG2099 | Dani Okafor (engineering) | 2026-12-20 | TRUE 15, FALSE 0, UNVERIFIABLE 1 | killed 8, survived 1 | a6d2ca523cf0fc73 at 76ea857da993 |
| BG2095 | Dani Okafor (engineering) | 2026-12-20 | TRUE 10, FALSE 0, UNVERIFIABLE 1 | killed 9, survived 0 | af0d07d19ea04d73 at be054e81c602 |
| BG2085 | Dani Okafor (engineering) | 2026-12-20 | TRUE 11, FALSE 0, UNVERIFIABLE 2 | killed 7, survived 0 | 86af490c05ab3e52 at 9c94c9eed79d |
| BG2096 | Dani Okafor (engineering) | 2026-12-20 | TRUE 8, FALSE 0, UNVERIFIABLE 1 | killed 7, survived 0 | 8ba7b8064b750ec6 at b291b64d5af8 |
| BG2094 | Dani Okafor (engineering) | 2026-12-20 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 1 | f48066a723ef8231 at 9ed0a4c0bb89 |
| BG2095 | Dani Okafor (engineering) | 2026-12-20 | TRUE 12, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 0 | 88cb99290e362413 at 0eab8ec69d06 |
| BG2094 | Dani Okafor (engineering) | 2026-12-20 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | ca111e80e52104fa at f4e2d7306078 |
| BG2103 | Dani Okafor (engineering) | 2026-12-20 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 203258f892fb2b77 at 203cfff58545 |
| BG2104 | Dani Okafor (engineering) | 2026-12-20 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | e6039ff4a0424e9e at 203cfff58545 |
| BG2100 | Dani Okafor (engineering) | 2026-12-20 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 62106cdd6c866b8b at 203cfff58545 |
| BG2087 | Dani Okafor (engineering) | 2026-12-20 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | c0a5fa05710f61e0 at 20112df9f8b7 |
| BG2106 | Dani Okafor (engineering) | 2026-12-20 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 10ed00b980c2ab89 at f0e366b64be8 |
| BG2101 | Dani Okafor (engineering) | 2026-12-21 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 576c3768ceaad193 at 0526db17c65e |
| BG2102 | Dani Okafor (engineering) | 2026-12-21 | TRUE 4, FALSE 0, UNVERIFIABLE 1 | killed 1, survived 0 | d32eb0e662263d60 at b01341b33c95 |
| US1467 | Dani Okafor (engineering) | 2026-12-21 | TRUE 4, FALSE 0, UNVERIFIABLE 2 | killed 6, survived 0 | 230d06b03cf28078 at 26967f9551b7 |
| BG2102 | Dani Okafor (engineering) | 2026-12-21 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 554db0128ef83bac at 6b1a5873e024 |
| US1403 | Dani Okafor (engineering) | 2026-12-21 | TRUE 9, FALSE 0, UNVERIFIABLE 3 | killed 11, survived 0 | 990855e5dd225d0a at a7bccbb909e4 |
| US1403 | Dani Okafor (engineering) | 2026-12-21 | TRUE 13, FALSE 0, UNVERIFIABLE 3 | killed 15, survived 0 | 418b3cdb99d1c199 at 86b5b90d384f |
| BG2107 | Dani Okafor (engineering) | 2026-12-21 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 5d74a20caf0f23f1 at 70771705184a |
| BG2107 | Dani Okafor (engineering) | 2026-12-21 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 46eac33246d9096a at bd7308522a33 |
| US1180 | Dani Okafor (engineering) | 2026-12-21 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 8e6835c483df3270 at caa7a2a767f7 |
| US1466 | Dani Okafor (engineering) | 2026-12-21 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 0e79baf5a6a0efe6 at d451f8dc8cfc |
| US1179 | Dani Okafor (engineering) | 2026-12-21 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | ef214f2915225fa6 at 5ab076916856 |
| US1468 | Dani Okafor (engineering) | 2026-12-21 | TRUE 14, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 1 | 8d5daa263ec02fc6 at d0e0e6dbe93d |
| US1179 | Dani Okafor (engineering) | 2026-12-21 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 19, survived 0 | 8ab903996a67d640 at 3c36bab4f88b |
| US1405 | Dani Okafor (engineering) | 2026-12-21 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 09aea35b39733a5f at 888d7a785b99 |
| US1469 | Dani Okafor (engineering) | 2026-12-21 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 6ff1636c2fe2e709 at 686c508bc811 |
| US1472 | Dani Okafor (engineering) | 2026-12-21 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 23c1d8c5c9c03a79 at 1a857cf814bc |
| US1468 | Dani Okafor (engineering) | 2026-12-21 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 1 | f521d48af3a58e54 at d7a4a15b7a68 |
| US1471 | Dani Okafor (engineering) | 2026-12-21 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | e11569e2e3e7e2a8 at 42e95ed4f935 |
| US1470 | Dani Okafor (engineering) | 2026-12-21 | TRUE 12, FALSE 0, UNVERIFIABLE 2 | killed 8, survived 0 | 3f67c66d79723042 at e07761a211d2 |
| BG2112 | Dani Okafor (engineering) | 2026-12-21 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 8d63ae1ee3230c92 at bd2cfd368f2c |
| BG2113 | Dani Okafor (engineering) | 2026-12-21 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | d131456979471483 at bd2cfd368f2c |
| BG2114 | Dani Okafor (engineering) | 2026-12-21 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | none - no test declared | a9ef1c5c7e3194ba at bd2cfd368f2c |
| BG2116 | Dani Okafor (engineering) | 2026-12-21 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 838d1d3e621a188b at f92a3350471b |
| BG2115 | Dani Okafor (engineering) | 2026-12-21 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | eb4193d4809e7327 at 9ee52f7c5e0b |
| BG2108 | Dani Okafor (engineering) | 2026-12-21 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 7e4ffef55a61d916 at 9ee52f7c5e0b |
| BG2110 | Dani Okafor (engineering) | 2026-12-21 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | d3637788ec25cd86 at 9ee52f7c5e0b |
| BG2105 | Dani Okafor (engineering) | 2026-12-21 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | abce2136a7b90a00 at 8821aff5bec2 |
| BG2108 | Dani Okafor (engineering) | 2026-12-21 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | e6467308e73c7605 at d1bf2427dcda |
| US1474 | Dani Okafor (engineering) | 2026-12-21 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 0f61ca4a9f7bd3b0 at cd3a82827e8e |
| US1475 | Dani Okafor (engineering) | 2026-12-21 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | b2b91f0bd6f570d9 at cd3a82827e8e |
| US1476 | Dani Okafor (engineering) | 2026-12-21 | TRUE 4, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 0 | c71577cc253a6cb3 at cd3a82827e8e |
| US1479 | Dani Okafor (engineering) | 2026-12-21 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 7f1eceb2ba9ed945 at 200d22acf220 |
| US1480 | Dani Okafor (engineering) | 2026-12-21 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | dad199a54761ea49 at 200d22acf220 |
| US1481 | Dani Okafor (engineering) | 2026-12-21 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | dd955f8a82f735f5 at 200d22acf220 |
| US1482 | Dani Okafor (engineering) | 2026-12-21 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | b2e6c4a1c196a838 at 200d22acf220 |
| US1477 | Dani Okafor (engineering) | 2026-12-21 | TRUE 4, FALSE 0, UNVERIFIABLE 1 | killed 6, survived 0 | e5d7a536baa01839 at 824651ec67cc |
| US1478 | Dani Okafor (engineering) | 2026-12-21 | TRUE 7, FALSE 0, UNVERIFIABLE 1 | killed 6, survived 0 | 8d02c20a820ebaee at 824651ec67cc |
| US1414 | Dani Okafor (engineering) | 2026-12-21 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 2bdcee3518817584 at 4923f071ee61 |
| US1415 | Dani Okafor (engineering) | 2026-12-21 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 5a937f81f50f811a at 4923f071ee61 |
| US1478 | Dani Okafor (engineering) | 2026-12-21 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | aa4c642b7aec1ba4 at fd6307756e69 |
| BG2109 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | a2e35e25ae1e7248 at 0502b023f90b |
| BG2111 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 2f997bdb0c99b48d at 0502b023f90b |
| BG2119 | agent-aeded3327a0460323 | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 1 | 6aa09662dcf314cd at 0502b023f90b |
| BG2117 | Claude (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 9b61646c5c23da47 at 0502b023f90b |
| BG2105 | Dani Okafor (engineering) | 2026-12-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 4fc49c148c1027b5 at 9a3835e336bc |
| US1474 | Dani Okafor (engineering) | 2026-12-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | 8302dc17650f2e46 at 3400202b5033 |
| US1475 | Dani Okafor (engineering) | 2026-12-22 | TRUE 5, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 0 | e4a4fbcc70f5d736 at 3400202b5033 |
| US1482 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 9537890076c63443 at 3400202b5033 |
| US1239 | Dani Okafor (engineering) | 2026-12-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | bdc9d0a43e443c0e at 48a3b833ae2c |
| US1483 | Dani Okafor (engineering) | 2026-12-22 | TRUE 5, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 0 | 35fe27a1cda81a60 at 48a3b833ae2c |
| US1473 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | none - no test declared | b7a7e3a0f9464b35 at 9092c936c518 |
| US1483 | Claude (orchestrator) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 84db1dc36f091aa9 at 82ce24539dd5 |
| US1473 | Claude (orchestrator) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 5674ecbeaacd9e83 at 833e81f6a583 |
| BG2123 | Claude (orchestrator) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 0445483080883da6 at 4a227e009cee |
| BG2120 | Dani Okafor (engineering) | 2026-12-22 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | c98ff152c6a54c8f at e5bcee6dd58a |
| BG2108 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | cbf6b6f7ad499377 at f6f9aae9bbdb |
| BG2118 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 436517f0ead7ac0b at f6f9aae9bbdb |
| US1467 | Dani Okafor (engineering) | 2026-12-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 86812101e5a74069 at 2e07a87ec5e5 |
| BG2124 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 446f9ccec0b86399 at 2e07a87ec5e5 |
| US1421 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 1 | cfbae9248c73c96c at 2e07a87ec5e5 |
| US1047 | Dani Okafor (engineering) | 2026-12-22 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 4be72c5e7bef42de at 8e050614c590 |
| US1048 | Dani Okafor (engineering) | 2026-12-22 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | a153973b7bac938a at 8e050614c590 |
| US1240 | Dani Okafor (engineering) | 2026-12-22 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 52c964758628cfc0 at 3396ccbbc177 |
| US1241 | Dani Okafor (engineering) | 2026-12-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 3a63db5a923d063a at 3396ccbbc177 |
| BG2121 | Dani Okafor (engineering) | 2026-12-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | ef071dfbbcf31881 at 16a729ef6ffa |
| US1392 | Dani Okafor (engineering) | 2026-12-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 91fc572e3b03e721 at 16a729ef6ffa |
| US1393 | Dani Okafor (engineering) | 2026-12-22 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 002303173038a18f at 16a729ef6ffa |
| BG2108 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 13807a5e12a11702 at 16a729ef6ffa |
| US1467 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | f06e3aa431ca7d22 at 16a729ef6ffa |
| US1047 | Dani Okafor (engineering) | 2026-12-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 51d18ecc55dd19de at 16a729ef6ffa |
| US1048 | Dani Okafor (engineering) | 2026-12-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | 028d0a930f0bd008 at 16a729ef6ffa |
| US1242 | Dani Okafor (engineering) | 2026-12-22 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 820be38ab40278b6 at a35cc47f93ba |
| US1219 | Dani Okafor (engineering) | 2026-12-22 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 4cd8913b972fc77b at a35cc47f93ba |
| US1218 | Dani Okafor (engineering) | 2026-12-22 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 5cf7447c3214b4bc at 165c764dc939 |
| US1240 | Dani Okafor (engineering) | 2026-12-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 135b673a58f507c1 at 165c764dc939 |
| US1241 | Dani Okafor (engineering) | 2026-12-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | f50003d4afc673ef at 165c764dc939 |
| US1391 | Dani Okafor (engineering) | 2026-12-22 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 15941acdbfd56c2e at 165c764dc939 |
| BG2121 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 11057e20c3d3ad31 at 165c764dc939 |
| US1392 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 818843da4f77d768 at 165c764dc939 |
| US1049 | Dani Okafor (engineering) | 2026-12-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 90418971032e7e54 at 165c764dc939 |
| US1050 | Dani Okafor (engineering) | 2026-12-22 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | d4ba4cad5030230e at 165c764dc939 |
| US1051 | Dani Okafor (engineering) | 2026-12-22 | TRUE 14, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 61e908be59642f9a at 165c764dc939 |
| BG2125 | Dani Okafor (engineering) | 2026-12-22 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 0b8150e9c73ba4dd at 165c764dc939 |
| BG2126 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 6a01f75d247278ea at 165c764dc939 |
| US1219 | Dani Okafor (engineering) | 2026-12-22 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 576e166f0a0cd00b at 165c764dc939 |
| US1391 | Dani Okafor (engineering) | 2026-12-22 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 0c223961f7b3a1d7 at 5616aa2e3507 |
| BG2129 | Dani Okafor (engineering) | 2026-12-22 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 9eff6b2ad6459844 at 5616aa2e3507 |
| US1049 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 282b54d1a60b11c2 at 5616aa2e3507 |
| US1050 | Dani Okafor (engineering) | 2026-12-22 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | d9a976ae975fb8d8 at 5616aa2e3507 |
| BG2127 | Dani Okafor (engineering) | 2026-12-22 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 6645a9e977047717 at 5616aa2e3507 |
| BG2128 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | eb4e9d4a9dcd754f at 5616aa2e3507 |
| BG2130 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 9fc3823b036ee3e3 at 5616aa2e3507 |
| BG2131 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 751e5b5b80eeb8ad at 5616aa2e3507 |
| BG2135 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 5a7d1dac636e1a23 at c5aff2f3775e |
| BG2129 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | a5759ffbef183a5c at 16d0b918ef11 |
| BG2136 | Dani Okafor (engineering) | 2026-12-22 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 366c190f5a7ab72b at 16d0b918ef11 |
| BG2137 | Dani Okafor (engineering) | 2026-12-22 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 256c74ebdd391819 at 16d0b918ef11 |
| BG2138 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 8ccc1c5888766475 at 16d0b918ef11 |
| BG2142 | Dani Okafor (engineering) | 2026-12-22 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 5f9c04931417e68d at ac5014f9fdd1 |
| BG2139 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 808d5cabea3b7b1f at ac5014f9fdd1 |
| BG2134 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | b905855ace32ec94 at ac5014f9fdd1 |
| BG2141 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | ecdcf17db4256651 at ac5014f9fdd1 |
| BG2143 | Dani Okafor (engineering) | 2026-12-22 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | e4ebafd88f6b82fd at ac5014f9fdd1 |
| BG2145 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 2707ee6eae226f87 at ac5014f9fdd1 |
| BG2144 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | adc8bcf3e22a0e9c at ac5014f9fdd1 |
| BG2132 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | b427f130c22ace0b at ac5014f9fdd1 |
| BG2142 | Dani Okafor (engineering) | 2026-12-22 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | c8161e570e54c0a8 at 2489cb68d8a9 |
| BG2139 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | cc611b4a9d6db09c at 2489cb68d8a9 |
| BG2143 | Dani Okafor (engineering) | 2026-12-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | d8b9880c52f3d366 at 2489cb68d8a9 |
| BG2147 | Dani Okafor (engineering) | 2026-12-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 97cd6c6433e8aa42 at 2489cb68d8a9 |
| BG2148 | Dani Okafor (engineering) | 2026-12-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | c2b2a8a3abc9ec12 at 2489cb68d8a9 |
| BG2149 | Dani Okafor (engineering) | 2026-12-22 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 2f2b8b4304cf091c at 2489cb68d8a9 |
| BG2150 | Dani Okafor (engineering) | 2026-12-22 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 523e3061ed67e3fb at 2489cb68d8a9 |
| BG2140 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | a23a0d11f324d105 at 2489cb68d8a9 |
| BG2151 | Dani Okafor (engineering) | 2026-12-22 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 3dbd6fd4b1445616 at 2489cb68d8a9 |
| BG2156 | Dani Okafor (engineering) | 2026-12-22 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 77d4d7dacc693dc1 at 2489cb68d8a9 |
| BG2147 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | afec71c581759a41 at c7d48b1b21c9 |
| BG2148 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 0ddddfadd8ad9c1d at c7d48b1b21c9 |
| BG2150 | Dani Okafor (engineering) | 2026-12-22 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 3b3f5e86966b7d07 at c7d48b1b21c9 |
| BG2156 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 00e6d78ffdecdb92 at c7d48b1b21c9 |
| BG2158 | Dani Okafor (engineering) | 2026-12-22 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | c1e67368c2195d2e at c7d48b1b21c9 |
| BG2159 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 94558c53a726cad2 at c7d48b1b21c9 |
| BG2160 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 5159d4a40f94e758 at c7d48b1b21c9 |
| BG2161 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 82bb19bfdb0319fa at c7d48b1b21c9 |
| BG2158 | Dani Okafor (engineering) | 2026-12-22 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | e26e180dbd66568e at 43bde1091e6b |
| BG2160 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 34fdab58680e7a41 at 43bde1091e6b |
| BG2161 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 9836167d4dd23680 at 43bde1091e6b |
| BG2162 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 7f8b33c56167c70c at 43bde1091e6b |
| BG2163 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | f389cf5c74c64d29 at 43bde1091e6b |
| BG2164 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 3105275f99fd60c5 at 43bde1091e6b |
| BG2165 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 2cb2fc6a38fa4b5e at 43bde1091e6b |
| BG2162 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 6d55c0662d2a7464 at eb4aa4fbd0c8 |
| BG2164 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 9c849b604fdef035 at eb4aa4fbd0c8 |
| BG2168 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 54692b2f0976b074 at eb4aa4fbd0c8 |
| BG2169 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | d86cf15b112ca011 at eb4aa4fbd0c8 |
| BG2170 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 5c0bfb3aff5b9844 at eb4aa4fbd0c8 |
| BG2168 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 08f2eb12a412dc22 at 80ab2727acae |
| BG2169 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 455c9ffc3d205f36 at 80ab2727acae |
| BG2170 | Dani Okafor (engineering) | 2026-12-22 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 1db5126f40c02903 at 80ab2727acae |
| BG2171 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 76d08a081d661255 at 80ab2727acae |
| BG2172 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | dfe2425f7eb50d50 at 80ab2727acae |
| BG2171 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | 251b843b617bae7a at 984bcda6814d |
| BG2172 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 7e0e175fb75c27e6 at 984bcda6814d |
| BG2173 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 8e5d31ffcb463a76 at 984bcda6814d |
| BG2174 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 39f50e07d5313adf at 984bcda6814d |
| BG2154 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 969b0cd3bbcaf877 at e19d8938560c |
| BG2176 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 25858d4560d9937e at 9187afe27209 |
| BG2177 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | a1fd6a7653b7cab5 at 9187afe27209 |
| BG2176 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | c9a365de364496b1 at 12c4cc97931e |
| BG2177 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | eb062b3f62c7bfd1 at 12c4cc97931e |
| BG2176 | Dani Okafor (engineering) | 2026-12-22 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 858437ac8454d818 at c6627f5c0c5d |
| BG2178 | Dani Okafor (engineering) | 2026-12-22 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 5feda59f3017c500 at c6627f5c0c5d |
| BG2176 | Dani Okafor (engineering) | 2026-12-23 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | c7696e203da9b914 at 4ad9202cf629 |
| BG2178 | Dani Okafor (engineering) | 2026-12-23 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | b8426d9cdaf98ace at 4ad9202cf629 |
| BG2146 | Dani Okafor (engineering) | 2026-12-23 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 1485a30d5d00a0d1 at cacdedbe7b87 |
| BG2157 | Dani Okafor (engineering) | 2026-12-23 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 73540800399fc576 at cacdedbe7b87 |
| BG2179 | Dani Okafor (engineering) | 2026-12-23 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | e1a6bda3d34f3c6b at cacdedbe7b87 |
| BG2180 | Dani Okafor (engineering) | 2026-12-23 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 7d656c383e63017e at cacdedbe7b87 |
| BG2181 | Dani Okafor (engineering) | 2026-12-23 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 3ddc2e0a9deab2f1 at cacdedbe7b87 |
| BG2182 | Dani Okafor (engineering) | 2026-12-23 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 93e24d1c1b29744f at cacdedbe7b87 |
| BG2180 | Dani Okafor (engineering) | 2026-12-23 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | e8fe8f6369b634d8 at 7f961436cec6 |
| BG2182 | Dani Okafor (engineering) | 2026-12-23 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | d7a8fd7f98286fc0 at 7f961436cec6 |
| BG2184 | Dani Okafor (engineering) | 2026-12-23 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | e188d158ec131875 at 2ec962db89d2 |
| BG2185 | Dani Okafor (engineering) | 2026-12-23 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 299b0e9cef734721 at 2ec962db89d2 |
| BG2185 | Dani Okafor (engineering) | 2026-12-23 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 6acf220ad11ce60e at 3e108ca51191 |
| BG2186 | Dani Okafor (engineering) | 2026-12-23 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 86e5f621dbb3baf9 at 3e108ca51191 |
| BG2187 | Dani Okafor (engineering) | 2026-12-23 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 1, survived 0 | 42b1d9f92dd0104d at 3e108ca51191 |
| BG2187 | Dani Okafor (engineering) | 2026-12-23 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 8fdb2ec8457374a2 at aefa08f4b49d |
| BG2188 | Dani Okafor (engineering) | 2026-12-23 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 2fb4fcfaf0f78dba at aefa08f4b49d |
| US1485 | Dani Okafor (engineering) | 2026-12-23 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 334da546d06a2b48 at 3c9518202e66 |
| US1485 | Dani Okafor (engineering) | 2026-12-23 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | a72f6261834d00b9 at 4b1238993a6c |
| BG2190 | Dani Okafor (engineering) | 2026-12-23 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | db1db4c9d8e30a3d at c0e1a1906c20 |
| BG2191 | Dani Okafor (engineering) | 2026-12-23 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 41e8ccb93a905293 at 656b6532cf7c |
| BG2192 | Dani Okafor (engineering) | 2026-12-23 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 2f3e6eaa8dddc32d at a054a8774d46 |
| BG2192 | Dani Okafor (engineering) | 2026-12-23 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 18b9c682111ffe83 at a054a8774d46 |
| BG2142 | Dani Okafor (engineering) | 2026-12-23 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 26, survived 0 | 0096cea1ddc09ddd at b61778ff7107 |
| BG2139 | Dani Okafor (engineering) | 2026-12-23 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 93604d9aa6bb392c at b61778ff7107 |
| BG2142 | Dani Okafor (engineering) | 2026-12-23 | TRUE 17, FALSE 0, UNVERIFIABLE 0 | killed 55, survived 0 | cda57ac9196c4ce6 at c72b500820fc |
| BG2139 | Dani Okafor (engineering) | 2026-12-23 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | b995703f1f00ca27 at c72b500820fc |
| BG2142 | Dani Okafor (engineering) | 2026-12-23 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 84, survived 0 | 711bef7e5a4055c1 at 51a9e79742ef |
| BG2175 | Dani Okafor (engineering) | 2026-12-23 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 9deddffea27388e8 at 42221413ea48 |
| BG2133 | Dani Okafor (engineering) | 2026-12-23 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 46efb3f6a071ec6b at 42221413ea48 |
| BG2155 | Dani Okafor (engineering) | 2026-12-23 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | none - no test declared | af7b598c959a8e8a at 42221413ea48 |
| BG2196 | Dani Okafor (engineering) | 2026-12-23 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | e72fed13e9f3a7d6 at fe7c1c2ac5b3 |
| BG2133 | Dani Okafor (engineering) | 2026-12-23 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | e3da49166f34f1b6 at 0c1beeee4d1c |
| BG2175 | Dani Okafor (engineering) | 2026-12-23 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 7b9b747a426fa391 at 0c1beeee4d1c |
| BG2196 | Dani Okafor (engineering) | 2026-12-23 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | da83b6724f53bc0a at 93807ad37737 |
| BG2197 | Dani Okafor (engineering) | 2026-12-23 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 7c6b800c8071c111 at d7cac401edd1 |
| BG2153 | Dani Okafor (engineering) | 2026-12-23 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 21ac5c6385f6f59a at f11af4819849 |
| BG2197 | Dani Okafor (engineering) | 2026-12-23 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | a2153f3ffecf3e3a at f29a673882d7 |
| BG2153 | Dani Okafor (engineering) | 2026-12-23 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | 99611131aaec6cfc at 55fd054039bd |
| BG2153 | Dani Okafor (engineering) | 2026-12-23 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 22, survived 0 | 10dfcbe33d413c16 at fc0218188f47 |
| BG2153 | Dani Okafor (engineering) | 2026-12-23 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 23, survived 0 | 90934f0dfabc196f at 32af7b811ed0 |
| BG2155 | Dani Okafor (engineering) | 2026-12-24 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 8da8cab38609520a at a5394930b298 |
| BG2199 | Dani Okafor (engineering) | 2026-12-26 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | dfe2aa26d3f1df28 at 138aa80b31c5 |
| BG2223 | Dani Okafor (engineering) | 2026-12-26 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 5f58a810c9b04bb3 at 138aa80b31c5 |
| BG2225 | Dani Okafor (engineering) | 2026-12-26 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | d2f273718d7ff2c8 at 138aa80b31c5 |
| BG2226 | Dani Okafor (engineering) | 2026-12-26 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | cdd35325ce7ef2a6 at 138aa80b31c5 |
| BG2230 | Dani Okafor (engineering) | 2026-12-26 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | fd92fd18baf1e839 at 138aa80b31c5 |
| BG2231 | Dani Okafor (engineering) | 2026-12-26 | TRUE 7, FALSE 0, UNVERIFIABLE 1 | killed 3, survived 0 | 46d4082aa0b6e781 at d3a815721609 |
| BG2232 | Dani Okafor (engineering) | 2026-12-26 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 787307dfad99d1a3 at d3a815721609 |
| BG2233 | Dani Okafor (engineering) | 2026-12-26 | TRUE 4, FALSE 0, UNVERIFIABLE 1 | killed 4, survived 0 | a0c9056852c8cd4f at d3a815721609 |
| BG2234 | Dani Okafor (engineering) | 2026-12-26 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 697db5727de81f8e at d3a815721609 |
| BG2235 | Dani Okafor (engineering) | 2026-12-26 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 141e53b14680088c at d3a815721609 |
| US1484 | Dani Okafor (engineering) | 2026-12-26 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | none - no test declared | 9b9303f63686a726 at d3a815721609 |
| BG2228 | Dani Okafor (engineering) | 2026-12-26 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 16af415cb61dc3f6 at 35c76b4b1e43 |
| BG2229 | Dani Okafor (engineering) | 2026-12-26 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 3c6fb5ce69deeeb9 at 35c76b4b1e43 |
| BG2152 | Dani Okafor (engineering) | 2026-12-26 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | e887a658056a23d8 at 35c76b4b1e43 |
| BG2230 | Dani Okafor (engineering) | 2026-12-26 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | e3dea481fd23f957 at bd7e7ef244f3 |
| BG2233 | Dani Okafor (engineering) | 2026-12-26 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 2ee8d695ef8907f2 at bd7e7ef244f3 |
| BG2199 | Dani Okafor (engineering) | 2026-12-26 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 777afac1c542d0d1 at bd7e7ef244f3 |
| BG2223 | Dani Okafor (engineering) | 2026-12-26 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 79fe0832e80bcac3 at bd7e7ef244f3 |
| BG2228 | Dani Okafor (engineering) | 2026-12-26 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | c9ef44182c389542 at a119c742ced9 |
| BG2229 | Dani Okafor (engineering) | 2026-12-26 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 3de24ec42c1ce257 at a119c742ced9 |
| BG2152 | Dani Okafor (engineering) | 2026-12-26 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 25fc85ee18f2c214 at a119c742ced9 |
| BG2228 | Dani Okafor (engineering) | 2026-12-27 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | 1003a56a9c19f69a at 96c42e12f72f |
| BG2152 | Dani Okafor (engineering) | 2026-12-27 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 2, survived 0 | fd406c397ff5c792 at 96c42e12f72f |
| BG2209 | Dani Okafor (engineering) | 2026-12-27 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 0f31c9298992f14b at 96c42e12f72f |
| BG2211 | Dani Okafor (engineering) | 2026-12-27 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 3ba4bc3f1670c7a8 at 96c42e12f72f |
| BG2223 | Dani Okafor (engineering) | 2026-12-27 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 2cc17204e8e13044 at 96c42e12f72f |
| BG2233 | Dani Okafor (engineering) | 2026-12-27 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 2beb35e05e745bc4 at 96c42e12f72f |
| BG2246 | engineering | 2026-12-27 | TRUE 38, FALSE 0, UNVERIFIABLE 1 | killed 26, survived 0 | c7fcb4f9741a5b21 at 3807c6a8c6a6 |
| BG2236 | engineering | 2026-12-27 | TRUE 13, FALSE 0, UNVERIFIABLE 0 | killed 22, survived 0 | eccafa890735008a at 3807c6a8c6a6 |
| US1390 | engineering | 2026-12-27 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | becf1e167e6afbb9 at 3807c6a8c6a6 |
| US1385 | engineering | 2026-12-27 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 917d1cd11ae11ff0 at 3807c6a8c6a6 |
| US1255 | engineering | 2026-12-27 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 12, survived 0 | f87a1e40a1caecaf at f89b71028ee4 |
| US1400 | engineering | 2026-12-27 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 8d01c7c3dd408cc0 at f89b71028ee4 |
| US1388 | engineering | 2026-12-27 | TRUE 2, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | c9254a52dbdb5d80 at f89b71028ee4 |
| US1379 | engineering | 2026-12-27 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | feb6d9d7baf13383 at f89b71028ee4 |
| US1387 | engineering | 2026-12-27 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 7dfb6d89a92ab091 at f89b71028ee4 |
| US1384 | engineering | 2026-12-27 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 3a9bb58674af4e3b at f89b71028ee4 |
| US1416 | engineering | 2026-12-27 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 1b51d0ac0d5dc71a at f89b71028ee4 |
| US1383 | engineering | 2026-12-27 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | ced44ecc61d8facb at f89b71028ee4 |
| US1381 | engineering | 2026-12-27 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 34fb9062261a9ada at f89b71028ee4 |
| BG2247 | engineering | 2026-12-27 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 233d55dff0c480ad at f89b71028ee4 |
| BG2246 | engineering | 2026-12-28 | TRUE 24, FALSE 0, UNVERIFIABLE 4 | killed 32, survived 0 | 66e6951b761133c3 at 9c8349decdf7 |
| BG2236 | engineering | 2026-12-28 | TRUE 18, FALSE 0, UNVERIFIABLE 0 | killed 33, survived 0 | 1238ae06cdaec86b at 9c8349decdf7 |
| US1255 | engineering | 2026-12-28 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 22, survived 0 | c550a454985e4b4a at 9c8349decdf7 |
| US1400 | engineering | 2026-12-28 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | 0d3a425727b6315d at 9c8349decdf7 |
| BG2247 | engineering | 2026-12-28 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | e57e53241670378b at 9c8349decdf7 |
| US1379 | engineering | 2026-12-28 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 4c9e3d4649fe3ef8 at 9c8349decdf7 |
| US1384 | engineering | 2026-12-28 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 712a4ab25895d29f at 9c8349decdf7 |
| US1416 | engineering | 2026-12-28 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 29dcfd5b9b0136c0 at 9c8349decdf7 |
| US1378 | engineering | 2026-12-28 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 16e24b94bc3d02b9 at 9c8349decdf7 |
| US1380 | engineering | 2026-12-28 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 26f8fdeb68039f2b at 9c8349decdf7 |
| US1376 | engineering | 2026-12-28 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 13, survived 0 | 1b03255eed01af5c at 9c8349decdf7 |
| US1377 | engineering | 2026-12-28 | TRUE 6, FALSE 0, UNVERIFIABLE 1 | killed 14, survived 0 | 1e6d26c224df512e at 9c8349decdf7 |
| US1386 | engineering | 2026-12-28 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 5, survived 0 | 5889ba3b682889ba at 9c8349decdf7 |
| US1401 | engineering | 2026-12-28 | TRUE 5, FALSE 0, UNVERIFIABLE 1 | killed 10, survived 0 | f725c3d149d58cea at 9c8349decdf7 |
| US1382 | engineering | 2026-12-28 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 6, survived 0 | 308f2e1253a818a9 at 9c8349decdf7 |
| BG2248 | engineering | 2026-12-28 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 13736d66265061cd at 9c8349decdf7 |
| US1402 | engineering | 2026-12-28 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | f06846cab62e5b33 at 9c8349decdf7 |
| US1417 | engineering | 2026-12-28 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 693e60d84743854f at 9c8349decdf7 |
| US1419 | engineering | 2026-12-28 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | f8d860dd6b93ac78 at 9c8349decdf7 |
| US1418 | engineering | 2026-12-28 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 70e3da2843a77e20 at 9c8349decdf7 |
| US1389 | engineering | 2026-12-28 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | 076fa23e36b2019d at 9c8349decdf7 |
| BG2236 | engineering | 2026-12-28 | TRUE 19, FALSE 0, UNVERIFIABLE 0 | killed 33, survived 0 | 1238ae06cdaec86b at 9c8349decdf7 |
| US1390 | engineering | 2026-12-28 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 14, survived 0 | 1ac0d27e78432942 at 9c8349decdf7 |
| US1386 | engineering | 2026-12-28 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 10, survived 0 | e6e6db985a488d1a at 9c8349decdf7 |
| US1419 | engineering | 2026-12-28 | TRUE 5, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | cf33a258b1eda005 at 9c8349decdf7 |
| BG2252 | engineering | 2026-12-28 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 21, survived 0 | df47b63722a6c304 at 9c8349decdf7 |
| US1379 | engineering | 2026-12-28 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 6f13edd9e1e76341 at 9c8349decdf7 |
| US1377 | engineering | 2026-12-28 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 0 | ab4384974ed3b805 at 9c8349decdf7 |
| US1418 | engineering | 2026-12-28 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | 28829b15d2bbe765 at 9c8349decdf7 |
| US1384 | engineering | 2026-12-28 | TRUE 4, FALSE 0, UNVERIFIABLE 0 | killed 9, survived 0 | 9ccb035c467245eb at 9c8349decdf7 |
| US1390 | engineering | 2026-12-28 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | f27177659af1533e at 9c8349decdf7 |
| BG2252 | engineering | 2026-12-28 | TRUE 10, FALSE 0, UNVERIFIABLE 0 | killed 37, survived 0 | 57ce209dea8a059a at 9c8349decdf7 |
| US1386 | engineering | 2026-12-28 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | 95febec0b8a2fb34 at 9c8349decdf7 |
| US1418 | engineering | 2026-12-28 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 44, survived 0 | 4dfede16ac3c089e at 9c8349decdf7 |
| US1376 | engineering | 2026-12-28 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 18, survived 0 | a7a72ab72c9abf26 at 9c8349decdf7 |
| US1377 | engineering | 2026-12-28 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 22, survived 0 | 6ee70bea0f01cb4a at 9c8349decdf7 |
| US1418 | engineering | 2026-12-28 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | 7de22c376647e349 at 9c8349decdf7 |
| BG2252 | engineering | 2026-12-28 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 41, survived 0 | b4a633dad28049b9 at 9c8349decdf7 |
| BG2262 | builder-lane (engineering) | 2026-12-28 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 16, survived 0 | 94825f33f1a54765 at 19f01d274ecd |
| BG2263 | builder-lane (engineering) | 2026-12-28 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 4d529f4aac93ad41 at 19f01d274ecd |
| BG2264 | builder-verify (engineering) | 2026-12-28 | TRUE 13, FALSE 0, UNVERIFIABLE 1 | killed 11, survived 0 | 26011ac583a12b0f at 19f01d274ecd |
| BG2242 | builder-low (engineering) | 2026-12-28 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | daf935c8fc41f474 at 19f01d274ecd |
| BG2242 | builder-low (engineering) | 2026-12-28 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | b4aef4e90caf71ac at 19f01d274ecd |
| BG2254 | builder-low (engineering) | 2026-12-28 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | eebc799c42551197 at 19f01d274ecd |
| BG2257 | builder-low (engineering) | 2026-12-28 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 23e7d06bd2002686 at 19f01d274ecd |
| BG2258 | builder-low (engineering) | 2026-12-28 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 699b29a119ccf481 at 19f01d274ecd |
| BG2254 | builder-low (engineering) | 2026-12-28 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 15, survived 0 | eebc799c42551197 at 19f01d274ecd |
| BG2242 | builder-low (engineering) | 2026-12-28 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | b4aef4e90caf71ac at 19f01d274ecd |
| BG2258 | builder-low (engineering) | 2026-12-28 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | 699b29a119ccf481 at 19f01d274ecd |
| BG2257 | builder-low (engineering) | 2026-12-28 | TRUE 3, FALSE 0, UNVERIFIABLE 0 | killed 3, survived 0 | 23e7d06bd2002686 at 19f01d274ecd |
| BG2264 | builder-verify (engineering) | 2026-12-28 | TRUE 12, FALSE 0, UNVERIFIABLE 2 | killed 14, survived 0 | da658e2ba36109f0 at 19f01d274ecd |
| BG2254 | builder-low (engineering) | 2026-12-28 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 20, survived 0 | f72502bb0284da75 at 19f01d274ecd |
| BG2263 | builder-lanes (engineering) | 2026-12-28 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | 21cdbe239b50804b at 19f01d274ecd |
| US1488 | builder-fence (engineering) | 2026-12-28 | TRUE 15, FALSE 0, UNVERIFIABLE 2 | killed 5, survived 0 | ac9a12cadbcfd75e at 675dda07c78a |
| US1491 | builder-fence (engineering) | 2026-12-28 | TRUE 12, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 6392e9a0fb6d6f41 at 675dda07c78a |
| US1486 | builder-budget (engineering) | 2026-12-28 | TRUE 15, FALSE 0, UNVERIFIABLE 0 | killed 23, survived 0 | 66ddc92390f7a216 at 675dda07c78a |
| US1487 | builder-budget (engineering) | 2026-12-28 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | ae48abe1be902804 at 675dda07c78a |
| US1486 | builder-budget (engineering) | 2026-12-28 | TRUE 16, FALSE 0, UNVERIFIABLE 0 | killed 29, survived 0 | 62ae483a94eebd51 at 675dda07c78a |
| US1487 | builder-budget (engineering) | 2026-12-28 | TRUE 6, FALSE 0, UNVERIFIABLE 0 | killed 17, survived 0 | 9e8ca71f04cd56d2 at 675dda07c78a |
| US1489 | builder-gateway (engineering) | 2026-12-28 | TRUE 9, FALSE 0, UNVERIFIABLE 0 | killed 8, survived 0 | 49420c5550e1b214 at 35eb92f9480a |
| US1490 | builder-gateway (engineering) | 2026-12-28 | TRUE 7, FALSE 0, UNVERIFIABLE 1 | killed 5, survived 0 | 9586d3e3b4be1e2b at 35eb92f9480a |
| BG2274 | builder-gateway (engineering) | 2026-12-28 | TRUE 7, FALSE 0, UNVERIFIABLE 0 | killed 4, survived 0 | d65a67863ba916f9 at 35eb92f9480a |
| US1489 | Dani Okafor (engineering) | 2026-12-29 | TRUE 11, FALSE 0, UNVERIFIABLE 0 | killed 11, survived 0 | 9da6cfe72f6881df at 35eb92f9480a |
| US1490 | Dani Okafor (engineering) | 2026-12-29 | TRUE 8, FALSE 0, UNVERIFIABLE 1 | killed 12, survived 0 | 8e49db4683bb0479 at 35eb92f9480a |
| BG2274 | Dani Okafor (engineering) | 2026-12-29 | TRUE 8, FALSE 0, UNVERIFIABLE 0 | killed 7, survived 0 | b6664cdaf3c7849a at 35eb92f9480a |
