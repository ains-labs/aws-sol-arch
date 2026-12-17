---
title: "협력사 연동을 열기 전에 누가 무엇을 승인할까?"
weight: 2
topics: [review]
description: "다섯 참조 설계로 새 워크로드와 중대 변경을 검토하고, 기술 검토와 위험 수용을 분리한다."
---

품질팀은 계정을 인계받았다. 이제 협력사가 품질 요약을 내려받게 하려 한다. 내부 리포트에 외부 주체가 새로 들어왔으므로, 기존 출시 승인을 그대로 쓰지 않는다. **첫 리뷰는 전체 데이터 흐름을, 변경 리뷰는 바뀐 신뢰 경계와 그 영향 범위를** 본다. 협력사에게 집계 결과를 줄 수 있다는 승인이 원본 검사 기록까지 읽게 해도 된다는 뜻은 아니다.

처음 읽는다면: [쉬운 사례 · 숨긴 시트가 있는 엑셀](../summary-file/)

## 리뷰를 여는 시점과 산출물

신규 워크로드, 외부 공개, 데이터 등급·리전 변경, 계정 간 권한 신설, 키 또는 로그 보관 책임 변경을 이 사례의 리뷰 조건으로 삼는다. 요청자는 흐름도에 **호출자 → 인증 지점 → 읽는 데이터 → 기록이 남는 위치**를 표시한다. 변경 건이면 전후 차이, 영향받는 소비자, 되돌릴 조건도 붙인다.

- **AWS:** Well-Architected Framework의 보안 원칙으로 사람·머신 권한, 탐지, 데이터 보호, 사고 대응을 점검한다.[5]
- **Google Cloud:** Well-Architected Framework의 *Security, privacy, and compliance* 관점에서 동일 흐름의 서비스 계정, 데이터 경계와 보존 요구를 묻는다.[6]
- **Azure:** Azure Well-Architected Framework의 Security 점검으로 설계 증거를 대조한다. 구독을 어디에 배치하는지 정하는 Cloud Adoption Framework의 랜딩 존 안내와 역할이 다르다.[7][4]

세 점검표에 체크했다고 인증이나 출시 승인이 생기지는 않는다. 리뷰어는 발견마다 **위험 → 담당자 → 수정 또는 예외 → 재검토 조건**을 남긴다. 보안 변경이 복구·가용성·비용에 미치는 영향도 기록한다. 예를 들어 키를 차단하면 유출을 제한하지만 정상 배치의 복구도 막을 수 있다.

## 다섯 참조 설계: 제품을 고르기 전에 시험을 정한다

아래는 품질 리포트에 맞춘 **설계 예시**다. 제공자별 제품은 같은 통제 목표를 논의하기 위한 출발점이지 서로 교체 가능한 구성이 아니다.

| 통제 목표 | AWS / GCP / Azure에서 볼 구성 | 리뷰 통과에 필요한 증거 예시 |
|---|---|---|
| 신원: 사람과 작업 분리 | IAM Identity Center·IAM 역할 / Cloud Identity·서비스 계정 / Entra ID·관리 ID | 퇴사자 접근 회수 경로, 작업 신원의 단기 자격 증명. 협력사 신원으로 요약만 읽히고 원본은 거부되는지 확인 |
| 망: 승인된 진입점만 | VPC·보안 그룹 / VPC·방화벽 정책 / VNet·NSG | 공개 진입점과 원본 저장소의 경로 분리. 승인 호출과 비승인 경로의 결과를 짝지어 기록 |
| 암호화: 읽기와 키 관리 분리 | KMS / Cloud KMS / Key Vault의 키 | 전송 중 TLS, 저장 암호화, 키 관리자·사용자 분리, 키 장애 시 복구 책임과 복구 시험 기록 |
| 로깅: 행위자·대상·결과 연결 | CloudTrail / Cloud Audit Logs / Azure Activity Log와 리소스 로그 | 관리 이벤트와 데이터 읽기 로그는 다르다. 대상 서비스의 데이터 접근 기록을 켠 뒤 요약 읽기 1건을 보관처까지 추적 |
| 비밀: 코드 밖에서 회전 | Secrets Manager / Secret Manager / Key Vault의 비밀 | 앱의 런타임 신원만 조회. 새 값 적용 후 이전 값 폐기, 실패 시 안전한 복구 확인. 원문 비밀은 증거에 남기지 않음 |

## 승인, 조건부 승인, 반려

![기술 리뷰어가 보완 통제와 잔여 위험을 검토하고 위임된 위험 소유자가 예외 수용 여부를 결정하는 순서](sequence.svg)

[그림 크게 보기](sequence.svg) · [Mermaid 원본](sequence.mmd)

**판정 예시 EX-01.** 협력사가 단기 연동 신원을 지원하기까지 14일을 요청했다. 먼저 장기 자격 증명 없이 별도 채널로 집계 파일만 전달하는 대안을 비교한다. 예외가 불가피하면 원본 접근 금지, 요약 전용 신원, 제한된 경로, 매일 접근 기록 확인, 즉시 폐기 담당자를 정하고 실제 동작 증거를 받는다. 14일은 이 사례의 가상 기간이다.

| 서명 항목 | 결정 기록 예시 |
|---|---|
| 기술 적합성 | 보안 아키텍트가 보완 통제 증거와 남은 노출을 기록. 검증 실패 시 반려 |
| 위험 수용 | 위임받은 고객 위험 소유자가 대상·사유·사업 영향·만료일에 서명. 운영 대행자가 고객 위험을 대신 수용하지 않음 |
| 철회와 종료 | 감시 중단·범위 변경이면 기한 전이라도 연동 중지. 만료 전 표준 방식 전환·기존 신원 폐기·재검증. 미해결이면 자동 연장 없이 중지 또는 새 심사 |

## 판단 연습

아키텍트가 ‘기술적으로 가능’이라고 서명했다. 출시일은 내일인데 위험 소유자 서명란이 비어 있다. **누가 무엇을 보완해야 출시할 수 있는가?** 답을 먼저 적고, 협력사가 요약이 아니라 원본을 요구하면 판단이 어떻게 달라질지 적는다.

{{< answer >}}
기술 의견만으로 잔여 위험이 수용되지 않는다. 표준 경로로 바꾸고 검증하거나, 위임된 소유자가 검증된 범위에 한해 기한부 수용해야 한다. 원본 요구는 EX-01 범위 밖의 새 데이터 흐름이다. 원래 예외를 넓게 해석하지 말고 분류·계약·보호 조치를 다시 검토한다. 스스로 물어보자. **내가 누구의 결정을 대신했다고 생각했는가?**
{{< /answer >}}

## Sources

[4] https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone — What is an Azure landing zone? - Cloud Adoption Framework | Microsoft Learn
[5] https://docs.aws.amazon.com/wellarchitected/latest/framework/security.html — Security - AWS Well-Architected Framework
[6] https://docs.cloud.google.com/architecture/framework/security — Well-Architected Framework: Security, privacy, and compliance pillar | Cloud Architecture Center | Google Cloud Documentation
[7] https://learn.microsoft.com/en-us/azure/well-architected/security — Security quick links - Microsoft Azure Well-Architected Framework | Microsoft Learn
