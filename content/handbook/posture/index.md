---
title: "대시보드에서 사라진 취약점은 닫아도 될까?"
weight: 3
topics: [posture]
description: "관측 범위, 수정 기한, 재검사와 감사 증거를 연결해 ‘0건’의 의미를 판단한다."
---

협력사에 요약 파일을 보내는 작업에서 취약한 패키지를 발견했습니다. 품질팀이 패키지를 고쳐 새 이미지를 만들었고 다음 날 대시보드에서 경보가 사라졌습니다. 실제로 수정한 버전이 실행 중일까요? 검사가 중단됐거나 자산을 더는 사용하지 않아도 경보는 보이지 않을 수 있습니다.

처음 읽는다면: [쉬운 사례 · 서버 네 대의 점검률](../four-servers/)

더 연습하기: [취약점·컴플라이언스의 판단 유형별 사례](../../topics/posture/)

## 서로 다른 신호를 한 건처럼 세지 않기

| 신호원 | 무엇을 알려 주나 | 이 신호만으로 말할 수 없는 것 |
|---|---|---|
| AWS Security Hub / Security Hub CSPM | 보안 점검과 연동된 발견을 모아 여러 계정의 상태를 비교한다.[8] | 미등록 계정까지 정상이라는 결론 |
| Amazon GuardDuty | 데이터 소스에서 의심스러운 활동을 탐지한다.[9] | 패키지 수정 여부. 위협 신호면 일반 패치 대기열이 아니라 사고 대응 판단도 필요 |
| Amazon Inspector | 지원 대상의 소프트웨어 취약점 등을 검사한다.[10] | 새 이미지가 실제 실행 중인 모든 워크로드에 배포됐다는 사실 |
| AWS Config | 구성 이력과 규칙 평가로 자원이 기준을 벗어났는지 본다.[11] | 모든 데이터 접근 또는 런타임 행위 |
| Google Security Command Center | 사용 중인 등급과 활성 소스에 따라 구성·취약점·위협 관련 발견을 모은다.[12] | 모든 프로젝트와 대상 서비스가 수집 범위에 들어왔다는 보장 |
| Microsoft Defender for Cloud | 연결된 구독·환경에서 보안 권장 사항과 활성 플랜의 보호 신호를 본다.[13] | 권장 사항이 사라졌다는 이유만으로 전체 조직이 인증됐다는 결론 |

먼저 자산 대장을 펴고 **점검해야 할 환경**과 **실제로 점검한 환경**을 구분합니다.

- **점검 대상 정하기:** 조직의 계정·프로젝트·구독별로 사용 리전과 대상 자산을 적습니다. 대시보드에 안 보인다고 목록에서 빼지 않습니다.
- **수집 상태 확인하기:** 위임 관리자와 집계 범위, 사용 중인 플랜, 센서 상태, 마지막 수집 성공 시각을 대조합니다. 정상 수집, 미등록, 수집 지연, 사유가 확인된 적용 제외를 따로 셉니다.
- **같은 발견 한 번만 세기:** Inspector 원본과 Security Hub의 사본은 원본 ID, 자산, 취약점이 같은지 확인합니다. 같은 경보의 사본은 한 건이지만, 다른 자산이나 버전에서 나온 발견까지 합치지는 않습니다.

### 원본 신호가 운영 티켓이 되는 과정

가상 품질 서버 한 대에서 ‘취약한 패키지’, ‘평소와 다른 로그인’, ‘구성 규칙 미준수’가 함께 보인다고 해 보겠습니다. **서버 ID가 같아도 확인할 사실은 세 가지**입니다.

| 원본 → 담당자 | 담당자가 하는 일 | 어느 기록으로 판정하나? |
|---|---|---|
| Inspector 발견 → 패치 담당 | 계정·리전·자산·패키지·발견 번호를 기록하고 같은 발견의 Security Hub 전달본을 연결합니다.[35][36] | 조치 후 실행 버전과 같은 대상을 검사한 기록입니다. 전달본을 숨기거나 티켓 담당자를 바꾼 기록은 쓰지 않습니다. |
| GuardDuty 발견 → 보안 당직 | 원본에서 발견 유형, 대상, 관찰 시각을 확인하고 해당 유형에 제공된 세부 정보로 당시 접근 기록을 찾습니다.[42] | 승인된 정비 건과 실제 신원·시각이 일치하는지, 다른 설명이나 추가 조사가 필요한지 기록합니다. 패치 완료로 이 조사를 닫지 않습니다. |
| Config 규칙 평가 → 구성 소유자 | 평가가 가리키는 리소스와 규칙을 찾고 실제 설정값을 기대값과 비교합니다. 변경 뒤 같은 범위의 재평가를 확인합니다.[41] | 해당 규칙의 준수 여부입니다. 통과해도 계정 전체가 안전하다거나 분기 내내 그 설정이었다는 증거는 아닙니다. |

**아무 신호도 없는 경우가 별도로 필요합니다.** 위임 관리자는 자산 대장에 있는 계정·리전을 기준으로 검사 대상과 수집 상태를 대조합니다. AWS에서는 Inspector의 계정·자원별 커버리지를 보고, GCP와 Azure에서는 각각 SCC 발견 소스와 Defender 플랜·대상 범위를 확인합니다.[43][12][13] 미수집 한 곳을 ‘발견 0건’인 곳에 섞지 않습니다. [계정·리전 점검률 계산](../region-inventory/)

## SLA: 시간과 종료 조건을 같이 약속한다

기한은 취약점을 처음 확인한 시각부터 달력 시간으로 계산합니다. 담당 팀을 바꾸거나, 티켓을 다시 열거나, 대시보드에서 경보를 숨겨도 기한은 처음부터 다시 세지 않습니다. 새 자산에서 발견한 취약점은 별도로 기록합니다. 아래 기한은 교육용 예시이며 실제 고객 SLA가 아닙니다.

| 위험 | 분류·담당 지정 | 재검증까지의 목표 | 기한을 지키기 어려울 때 |
|---|---:|---:|---|
| 긴급: 외부 노출·중요 데이터 등 즉시 완화가 필요한 경우 | 4시간 | 72시간 | 즉시 노출 축소, 당직·서비스 소유자 에스컬레이션 |
| 높음 | 1일 | 7일 | 기한 전 변경 창 확보 또는 기한부 위험 수용 심사 |
| 중간 / 낮음 | 3일 / 5일 | 30일 / 90일 | 정기 배포에 편성, 미준수는 만료일과 함께 보고 |

같은 패키지라도 외부에서 접근할 수 있는지, 민감한 데이터를 다루는지, 해당 코드가 실행되는지, 다른 보호 조치가 있는지에 따라 처리 순서가 달라집니다. 보고서에는 위험을 낮춘 경우와 실제로 고친 경우를 구분합니다.

- **완화:** 외부 접근을 막는 등 노출을 줄였습니다. 취약점 자체는 남아 있을 수 있습니다.
- **해결:** 수정한 뒤 다시 검사해 해당 취약점이 해소됐음을 확인했습니다.
- **예외:** 남은 위험을 정해진 기간만 받아들였습니다. 예외가 유효해도 ‘수정 완료’ 건수에는 넣지 않습니다.

![Inspector 원본 발견과 집계 사본을 연결하고 실제 배포 이미지의 재검증 결과로 F-07을 닫는 순서](sequence.svg)

[그림 크게 보기](sequence.svg) · [Mermaid 원본](sequence.mmd)

**발견 기록 F-07: 새 이미지를 만들었는데도 왜 티켓이 열려 있을까요?** 다음은 가상의 처리 기록입니다.

- **월요일 09:00 UTC:** 취약점을 처음 확인했습니다. 위험 등급은 ‘높음’이며, 품질팀이 수정을 맡았습니다.
- **화요일~수요일:** 화요일에 수정 이미지를 만들었지만 수요일 배포 목록에 구버전이 하나 남아 있습니다. F-07을 열어 두고 구버전을 교체합니다.
- **교체한 뒤:** 구버전이 모두 내려갔는지 확인합니다. 실제 실행 중인 이미지의 식별자와 재검사 대상이 같고, 검사가 성공했으며, F-07이 해소됐다는 결과가 있어야 닫습니다.
- **자산을 폐기했다면:** ‘재검사에서 발견 없음’이라고 쓰지 않습니다. 폐기 승인, 자산 대장에서 빠진 기록, 다시 배포되지 않도록 한 근거를 붙입니다. 같은 문제가 다시 생기면 원래 기록과 연결해 원인을 추적합니다.

### F-07을 닫을 때 대조할 기록 세 개

품질 배치가 ECR 저장소에서 단일 아키텍처 이미지를 가져와 ECS에서 실행하는 경우를 보겠습니다. 아래의 A·B는 설명용 이미지 식별자입니다. 실무에서는 `latest` 같은 태그가 아니라 이미지 내용을 식별하는 **전체 다이제스트**를 비교합니다.[34][35]

1. **검사 기록:** Inspector의 원본 발견에서 계정·리전·저장소·`imageHash`와 취약한 패키지를 읽습니다. Security Hub에 전달된 같은 발견은 별도 취약점으로 더하지 않습니다.[35][36]
2. **실행 기록:** 운영팀은 이 배치를 실행 중인 ECS 태스크들의 컨테이너 `imageDigest`를 확인합니다. 수정 이미지 B가 저장소에 있어도 실행 목록이 ‘B, B, A’라면 기존 이미지 A를 쓰는 태스크가 하나 남아 있습니다.[34]
3. **종결 기록:** 운영 범위에 A가 남지 않고 재배포 설정도 B를 가리키는지 봅니다. 같은 저장소의 B를 성공적으로 검사해 해당 패키지 문제가 해소됐다는 결과를 배포 기록에 붙입니다. B의 검사 기록이 없다면 티켓은 **배포 완료·검증 대기**입니다. 저장소에 남아 있는 A의 원본 발견은 운영 배포 티켓과 구분해 추적합니다.

## 규정의 문장을 증거로 바꾸기

고객이 승인한 프레임워크의 이름, 버전, 적용 범위를 먼저 확인합니다. 아래 표는 NIST SP 800-53 Rev. 5로 작성한 교육용 예시이며, 고객이 이 기준을 채택했다는 뜻은 아닙니다.[14] 각 조항과 운영 통제의 연결이 맞는지는 통제 소유자와 감사 담당자가 함께 검토합니다. 규칙 하나를 통과해도 조항 전체를 충족했다고 단정할 수는 없습니다.

| 요구사항 예시 | 운영 통제·소유자 | 감사자가 다시 확인할 증거 | 남는 공백 |
|---|---|---|---|
| SI-2 결함 개선 | 품질팀이 기한 안에 수정, 운영팀이 재검증 | F-07 최초 탐지, 기한, 배포 버전, 재검사 성공 시각·대상·해당 취약점 해소 결과, 검증자 | 검사 제외 자산은 별도 명세와 담당자 필요 |
| AU-6 감사 기록 검토·분석·보고 | 보안 운영팀이 접근 로그를 검토하고 이상 건을 분류 | 대상 기간, 수집 상태, 검토 기록, 후속 티켓과 보고 승인 | 수집 기록만 있고 사람 또는 자동 검토 결과가 없으면 미입증 |

감사자가 같은 기간의 결과를 다시 확인할 수 있도록 증거를 정리합니다.

- **기록에 넣을 것:** 통제 ID, 대상, 기간과 시간대, 원천 자료와 조회 조건, 수집자와 검토자, 접근 제한과 보존 기한입니다.
- **따로 보관할 것:** 정책 문서는 무엇을 하기로 했는지를 보여 줍니다. 해당 기간의 실행·검토 기록은 그 약속을 실제로 지켰는지를 보여 줍니다. 두 증거를 구분합니다.
- **외부에 보낼 것:** 참조 번호와 집계만 보냅니다. 원본은 접근 권한을 제한한 저장소에 둡니다.

## 판단 연습

어제는 발견이 1건, 오늘 화면에는 0건입니다. 마지막으로 검사가 성공한 날은 어제이고, 오늘 센서 기록은 없습니다. 월간 보고에 쓸 숫자와 문장을 적어 보세요. 만약 오늘 검사가 성공했다면, 티켓을 닫기 전에 무엇을 더 확인해야 할까요?

{{< answer >}}
**월간 보고에는 “이전 발견 1건은 아직 미검증이며, 오늘은 검사 결과를 수집하지 못했습니다”라고 씁니다.**

- **오늘의 0건:** 센서가 결과를 보내지 않았습니다. 취약점이 해소됐는지 알 수 없으므로 티켓을 열어 두고, 이 자산도 점검 대상 수에 포함합니다.
- **새 검사 결과가 도착하면:** 검사한 자산과 버전이 실제로 수정해 배포한 대상과 일치하는지, 배포 범위 전체를 확인했는지 대조합니다. 그 검사에서 해당 취약점이 해소됐다는 결과까지 확인해야 닫습니다.

처음에 ‘해결 1건’이라고 답했다면, 취약점이 사라진 기록을 봤는지 아니면 경보가 없는 화면만 봤는지 구분해 보세요.
{{< /answer >}}

## Sources

[8] https://docs.aws.amazon.com/securityhub/latest/userguide/what-is-securityhub.html — Introduction to AWS Security Hub CSPM - AWS Security Hub
[9] https://docs.aws.amazon.com/guardduty/latest/ug/what-is-guardduty.html — What is Amazon GuardDuty? - Amazon GuardDuty
[10] https://docs.aws.amazon.com/inspector/latest/user/what-is-inspector.html — What is Amazon Inspector? - Amazon Inspector
[11] https://docs.aws.amazon.com/config/latest/developerguide/WhatIsConfig.html — What Is AWS Config? - AWS Config
[12] https://docs.cloud.google.com/security-command-center/docs/security-command-center-overview — Security Command Center overview | Google Cloud Documentation
[13] https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction — Microsoft Defender for Cloud Overview - Microsoft Defender for Cloud | Microsoft Learn
[14] https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final — SP 800-53 Rev. 5, Security and Privacy Controls for Information Systems and Organizations | CSRC
[34] https://docs.aws.amazon.com/AmazonECS/latest/APIReference/API_Container.html — Container - Amazon Elastic Container Service
[35] https://docs.aws.amazon.com/inspector/v2/APIReference/API_AwsEcrContainerImageDetails.html — AwsEcrContainerImageDetails - Inspector
[36] https://docs.aws.amazon.com/inspector/latest/user/securityhub-integration.html — Amazon Inspector integration with AWS Security Hub CSPM - Amazon Inspector
[41] https://docs.aws.amazon.com/config/latest/developerguide/evaluate-config-rules.html — Components of an AWS Config Rule - AWS Config
[42] https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings-summary.html — Finding details - Amazon GuardDuty
[43] https://docs.aws.amazon.com/inspector/latest/user/assessing-coverage.html — Assessing Amazon Inspector coverage of your AWS environment - Amazon Inspector
