---
title: "협력사 연동을 열기 전에 누가 무엇을 승인할까?"
weight: 2
topics: [review]
description: "다섯 참조 설계로 새 워크로드와 중대 변경을 검토하고, 기술 검토와 위험 수용을 분리한다."
---

품질팀이 내부에서만 보던 리포트를 협력사에도 제공하려고 합니다. 협력사가 읽도록 승인받은 자료는 집계한 요약뿐입니다. 원본 검사 기록까지 열리지 않는지 확인해야 하므로 기존 출시 승인만으로 연동을 열지 않습니다.

- **처음 만드는 서비스라면:** 누가 어떤 경로로 어떤 데이터를 읽는지 처음부터 끝까지 살펴봅니다.
- **기존 서비스를 바꾼다면:** 이전에는 접근하지 못했던 사람이 이제 무엇을 읽을 수 있는지, 그 변경이 다른 시스템에도 영향을 주는지 확인합니다.

처음 읽는다면: [쉬운 사례 · 숨긴 시트가 있는 엑셀](../summary-file/)

더 연습하기: [보안 아키텍처 리뷰의 판단 유형별 사례](../../topics/review/)

## 리뷰를 여는 시점과 산출물

- **언제 검토하나요?** 서비스를 새로 만들거나 외부에 공개할 때입니다. 데이터 등급·사용 리전이 바뀌거나, 계정 간 권한을 새로 주거나, 키·로그의 보관 책임자가 바뀔 때도 검토합니다.
- **무엇을 제출하나요?** 요청자는 흐름도에 누가 요청하는지, 어디서 신원을 확인하는지, 어떤 데이터를 읽고 어디에 기록을 남기는지 표시합니다. 기존 서비스를 바꾼다면 변경 전후 차이, 영향을 받는 사용자와 시스템, 이전 상태로 되돌릴 조건도 적습니다.

클라우드별로는 다음 기준을 사용합니다.

- **AWS:** Well-Architected Framework의 보안 원칙으로 사람과 자동화 작업의 권한, 탐지, 데이터 보호, 사고 대응을 점검합니다.[5]
- **Google Cloud:** Well-Architected Framework의 *Security, privacy, and compliance* 지침에 따라 서비스 계정이 어떤 데이터를 읽을 수 있고 얼마 동안 보존해야 하는지 확인합니다.[6]
- **Azure:** Azure Well-Architected Framework의 Security 항목으로 설계를 검토합니다. 구독을 어디에 배치할지 정할 때는 Cloud Adoption Framework의 랜딩 존 안내를 봅니다.[7][4]

점검표를 채워도 인증이나 출시 승인을 받은 것은 아닙니다. 검토자는 위험마다 담당자, 수정할지 예외를 요청할지, 언제 다시 볼지를 기록합니다. 복구·가용성·비용에 미칠 영향도 적습니다. 예를 들어 암호화 키 사용을 막으면 데이터 유출을 제한할 수 있지만 정상 배치 작업도 복구하지 못할 수 있습니다.

## 다섯 참조 설계: 제품을 고르기 전에 시험을 정한다

표의 마지막 열은 품질 리포트 설계를 통과시키기 전에 확인할 내용입니다. 가운데 열은 각 클라우드에서 해당 목표를 검토할 때 볼 제품을 나열한 것이며, 제품끼리 그대로 바꿔 쓸 수 있다는 뜻은 아닙니다.

| 통제 목표 | AWS / GCP / Azure에서 볼 구성 | 리뷰 통과에 필요한 증거 예시 |
|---|---|---|
| 신원: 사람과 작업 분리 | IAM Identity Center·IAM 역할 / Cloud Identity·서비스 계정 / Entra ID·관리 ID | 퇴사자 접근 회수 경로, 작업 신원의 단기 자격 증명. 협력사 신원으로 요약만 읽히고 원본은 거부되는지 확인 |
| 망: 승인된 진입점만 | VPC·보안 그룹 / VPC·방화벽 정책 / VNet·NSG | 공개 진입점과 원본 저장소의 경로 분리. 승인 호출과 비승인 경로의 결과를 짝지어 기록 |
| 암호화: 읽기와 키 관리 분리 | KMS / Cloud KMS / Key Vault의 키 | 전송 중 TLS, 저장 암호화, 키 관리자·사용자 분리, 키 장애 시 복구 책임과 복구 시험 기록 |
| 로깅: 행위자·대상·결과 연결 | CloudTrail / Cloud Audit Logs / Azure Activity Log와 리소스 로그 | 관리 이벤트와 데이터 읽기 로그는 다르다. 대상 서비스의 데이터 접근 기록을 켠 뒤 요약 읽기 1건을 보관처까지 추적 |
| 비밀: 코드 밖에서 회전 | Secrets Manager / Secret Manager / Key Vault의 비밀 | 앱의 런타임 신원만 조회. 새 값 적용 후 이전 값 폐기, 실패 시 안전한 복구 확인. 원문 비밀은 증거에 남기지 않음 |

### 요약 파일 한 번 읽기: 어느 단계에서 무엇을 확인할까?

리뷰어는 실제 고객 파일 대신 같은 분류와 권한을 적용한 시험 객체 두 개를 준비합니다. `summary/test.csv`에는 불량률을, `raw/test.csv`에는 가상의 원본 행을 넣습니다. 두 파일 모두 존재해야 ‘파일 없음’을 ‘접근 차단’으로 오해하지 않습니다.

1. **S3가 읽기 요청을 받습니다.** 이 설계에서 협력사는 전용 읽기 역할을 사용합니다. 역할에 `s3:GetObject`를 주되 대상은 `summary/` 아래 객체로 제한합니다. 같은 역할로 요약을 읽으면 시험 데이터가 돌아오고, 원본을 읽으면 권한 거부가 나와야 합니다. 다른 버킷 정책에서 원본 접근을 별도로 열어 주지 않았는지도 봅니다.[23]
2. **암호화된 요약에는 키 권한도 필요합니다.** 고객 관리형 KMS 키로 S3 객체를 암호화했다면 요약 읽기에는 `kms:Decrypt`도 필요합니다. 허용된 요약까지 실패하면 S3 객체 읽기 권한과 해당 키 사용 권한을 따로 대조합니다. 원인을 모른 채 원본 경로나 모든 키를 열어 주지 않습니다.[31]
3. **리뷰어가 전달된 로그를 대조합니다.** 추적에 시험 버킷의 S3 읽기 데이터 이벤트를 포함하고, 보관처에서 요약 읽기 이벤트의 역할·객체·시각을 원래 요청과 맞춥니다. 관리 이벤트만 켜져 있으면 요약 다운로드에 성공해도 `GetObject`는 기록되지 않습니다.[27][29]

## 승인, 조건부 승인, 반려

![기술 리뷰어가 보완 통제와 잔여 위험을 검토하고 위임된 위험 소유자가 예외 수용 여부를 결정하는 순서](sequence.svg)

[그림 크게 보기](sequence.svg) · [Mermaid 원본](sequence.mmd)

**예외 요청 EX-01:** 협력사는 짧은 시간만 유효한 연동 자격 증명을 지원하려면 14일이 필요하다고 합니다. 14일은 이 사례에서만 쓰는 가상 기간입니다.

- **예외 없이 보낼 수 있다면:** 장기 자격 증명을 발급하지 말고, 별도 채널로 집계 파일만 전달하는 방식을 먼저 비교합니다.
- **예외가 꼭 필요하다면:** 협력사에는 요약만 읽는 전용 신원을 주고 원본 접근을 막습니다. 허용된 경로만 쓸 수 있는지 시험하고, 누가 매일 접근 기록을 확인하고 필요할 때 자격 증명을 즉시 폐기할지 정합니다. 검토자에게는 이 조치들이 실제로 작동한 기록을 제출합니다.

| 서명 항목 | 결정 기록 예시 |
|---|---|
| 기술 적합성 | 보안 아키텍트가 보완 통제 증거와 남은 노출을 기록. 검증 실패 시 반려 |
| 위험 수용 | 위임받은 고객 위험 소유자가 대상·사유·사업 영향·만료일에 서명. 운영 대행자가 고객 위험을 대신 수용하지 않음 |
| 철회와 종료 | 감시 중단·범위 변경이면 기한 전이라도 연동 중지. 만료 전 표준 방식 전환·기존 신원 폐기·재검증. 미해결이면 자동 연장 없이 중지 또는 새 심사 |

## 판단 연습

아키텍트가 “기술적으로 가능합니다”라고 서명했습니다. 출시일은 내일인데 위험 소유자의 서명란은 비어 있습니다. 누가 무엇을 보완해야 출시할 수 있을까요? 먼저 내 답을 적고, 협력사가 요약 대신 원본을 요구한다면 무엇이 달라지는지도 생각해 보세요.

{{< answer >}}
**아키텍트의 서명만으로는 내일 예외 방식으로 출시할 수 없습니다.** 아키텍트는 보완 조치가 작동하는지 검토합니다. 그래도 남는 위험을 받아들일지는 위임받은 고객 위험 소유자가 결정합니다.

- **표준 방식으로 바꿀 수 있다면:** 연동 방식을 바꾸고 표준 요구사항을 충족하는지 검증합니다. 이 예외를 쓸 필요가 없습니다.
- **예외 방식이 필요하다면:** 위험 소유자에게 보완 조치의 시험 결과와 남은 위험을 제시합니다. 위험 소유자가 검증된 범위와 만료일에 서명해야 그 범위 안에서 출시할 수 있습니다.
- **협력사가 원본까지 요청한다면:** EX-01은 요약만 다룹니다. 원본을 보내기 전에 원본 데이터의 등급, 계약에서 허용한 사용 목적, 필요한 보호 조치를 새로 검토합니다.

처음에 출시해도 된다고 답했다면, 기술 검토자가 누구의 위험까지 대신 수용했다고 보았는지 확인해 보세요.
{{< /answer >}}

## Sources

[4] https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone — What is an Azure landing zone? - Cloud Adoption Framework | Microsoft Learn
[5] https://docs.aws.amazon.com/wellarchitected/latest/framework/security.html — Security - AWS Well-Architected Framework
[6] https://docs.cloud.google.com/architecture/framework/security — Well-Architected Framework: Security, privacy, and compliance pillar | Cloud Architecture Center | Google Cloud Documentation
[7] https://learn.microsoft.com/en-us/azure/well-architected/security — Security quick links - Microsoft Azure Well-Architected Framework | Microsoft Learn
[23] https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html — Cross-account policy evaluation logic - AWS Identity and Access Management
[27] https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html — Logging data events - AWS CloudTrail
[29] https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html — CloudTrail record contents for management, data, and network activity events - AWS CloudTrail
[31] https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html — Using server-side encryption with AWS KMS keys (SSE-KMS) - Amazon Simple Storage Service
