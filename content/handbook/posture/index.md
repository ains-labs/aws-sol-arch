---
title: "대시보드에서 사라진 취약점은 닫아도 될까?"
weight: 3
topics: [posture]
description: "관측 범위, 수정 기한, 재검사와 감사 증거를 연결해 ‘0건’의 의미를 판단한다."
---

협력사 요약 서비스가 운영에 들어갔다. 배치 이미지에서 취약한 패키지가 발견됐고 팀은 새 이미지를 만들었다. 다음 날 대시보드에서 경보가 사라졌다. **수정됐는지, 관측을 멈췄는지, 더 이상 사용하지 않는 자산인지**를 구분하지 못하면 완료로 보고할 수 없다.

처음 읽는다면: [쉬운 사례 · 서버 네 대의 점검률](../four-servers/)

## 서로 다른 신호를 한 건처럼 세지 않기

| 신호원 | 무엇을 알려 주나 | 이 신호만으로 말할 수 없는 것 |
|---|---|---|
| AWS Security Hub / Security Hub CSPM | 보안 점검과 연동된 발견을 모아 여러 계정의 상태를 비교한다.[8] | 미등록 계정까지 정상이라는 결론 |
| Amazon GuardDuty | 데이터 소스에서 의심스러운 활동을 탐지한다.[9] | 패키지 수정 여부. 위협 신호면 일반 패치 대기열이 아니라 사고 대응 판단도 필요 |
| Amazon Inspector | 지원 대상의 소프트웨어 취약점 등을 검사한다.[10] | 새 이미지가 실제 실행 중인 모든 워크로드에 배포됐다는 사실 |
| AWS Config | 구성 이력과 규칙 평가로 자원이 기준을 벗어났는지 본다.[11] | 모든 데이터 접근 또는 런타임 행위 |
| Google Security Command Center | 사용 중인 등급과 활성 소스에 따라 구성·취약점·위협 관련 발견을 모은다.[12] | 모든 프로젝트와 대상 서비스가 수집 범위에 들어왔다는 보장 |
| Microsoft Defender for Cloud | 연결된 구독·환경에서 보안 권장 사항과 활성 플랜의 보호 신호를 본다.[13] | 권장 사항이 사라졌다는 이유만으로 전체 조직이 인증됐다는 결론 |

**분모를 먼저 고정한다.** 조직 인벤토리에서 계정·프로젝트·구독, 사용 리전, 대상 자산을 열거한다. 위임된 관리자나 집계 범위, 플랜과 센서 상태, 마지막 성공 시각을 대조한다. `관측 정상 / 미등록 / 수집 지연 / 근거 있는 적용 제외`를 따로 센다. Inspector 원본과 Security Hub로 전달된 동일 발견은 원본 ID·자산·약점으로 연결해 이중 집계하지 않는다. 서로 다른 버전과 자산까지 한 건으로 뭉개지 않는다.

## SLA: 시간과 종료 조건을 같이 약속한다

아래는 **교육용 달력 시간 예시**이며 실제 고객 SLA가 아니다. 최초 유효 탐지 시각에서 시계를 시작한다. 이관·재오픈·대시보드 억제는 시작 시각을 재설정하지 않는다. 신규 자산의 별도 발견은 따로 기록한다.

| 위험 | 분류·담당 지정 | 재검증까지의 목표 | 기한을 지키기 어려울 때 |
|---|---:|---:|---|
| 긴급: 외부 노출·중요 데이터 등 즉시 완화가 필요한 경우 | 4시간 | 72시간 | 즉시 노출 축소, 당직·서비스 소유자 에스컬레이션 |
| 높음 | 1일 | 7일 | 기한 전 변경 창 확보 또는 기한부 위험 수용 심사 |
| 중간 / 낮음 | 3일 / 5일 | 30일 / 90일 | 정기 배포에 편성, 미준수는 만료일과 함께 보고 |

같은 패키지라도 외부 노출, 데이터 민감도, 사용 중인 코드 여부와 보완 통제에 따라 우선순위는 달라진다. **완화**는 노출 감소, **해결**은 수정 후 재검증, **예외**는 해소되지 않은 위험의 기한부 수용이다. 예외가 유효해도 ‘수정 완료’ 분자에 넣지 않는다.

![탐지 결과에 소유자와 기한을 붙이고 실제 배포 대상의 재검사 결과가 일치할 때만 닫는 순서](sequence.svg)

[그림 크게 보기](sequence.svg) · [Mermaid 원본](sequence.mmd)

**발견 기록 F-07 (가상):** 월요일 09:00 UTC 최초 탐지, 높음, 품질팀 배정 → 화요일 수정 이미지 생성 → 수요일 배포 목록에서 이전 버전 1개 확인 → 열린 상태 유지 → 교체 후 이전 버전이 모두 내려갔는지 확인한다. 실제 실행 이미지와 같은 식별자로 재검사가 성공하고 **해당 취약점이 해소됐다는 결과**를 확인해야 종결한다. 자산을 폐기했다면 검사 ‘미발견’ 대신 폐기 승인·인벤토리 제거·재배포 방지 근거를 붙인다. 재발하면 원기록을 연결해 반복 원인을 추적한다.

## 규정의 문장을 증거로 바꾸기

고객의 승인된 프레임워크 **이름·버전·적용 범위**를 먼저 받는다. 아래는 NIST SP 800-53 Rev. 5를 활용한 교습용 교차표이며 고객이 이를 채택했다는 뜻이 아니다.[14] 조항 매핑은 통제 소유자와 감사 담당자가 검토한다. 규칙 하나가 통과해도 조항 전체를 충족했다는 증명이 되지는 않는다.

| 요구사항 예시 | 운영 통제·소유자 | 감사자가 다시 확인할 증거 | 남는 공백 |
|---|---|---|---|
| SI-2 결함 개선 | 품질팀이 기한 안에 수정, 운영팀이 재검증 | F-07 최초 탐지, 기한, 배포 버전, 재검사 성공 시각·대상·해당 취약점 해소 결과, 검증자 | 검사 제외 자산은 별도 명세와 담당자 필요 |
| AU-6 감사 기록 검토·분석·보고 | 보안 운영팀이 접근 로그를 검토하고 이상 건을 분류 | 대상 기간, 수집 상태, 검토 기록, 후속 티켓과 보고 승인 | 수집 기록만 있고 사람 또는 자동 검토 결과가 없으면 미입증 |

증거 묶음에는 통제 ID, 대상·기간·시간대, 원천, 수집자, 재현할 조회 조건, 검토자, 접근 제한·보존 기한을 남긴다. 원본은 권한을 제한한 저장소에 두고 외부 보고에는 참조 번호와 집계만 싣는다. 정책이 존재한다는 **설계 증거**와 그 기간 실제 작동했다는 **운영 증거**를 분리한다.

## 판단 연습

어제 발견 1건, 오늘 0건이다. 마지막 성공 검사는 어제이고 오늘 센서는 미수집이다. 월간 보고에 어떤 숫자와 문장을 넣겠는가? 답을 적고, 오늘 검사가 성공했더라도 더 확인할 조건을 하나 적는다.

{{< answer >}}
‘해결 1건’이 아니라 ‘이전 발견 1건은 미검증, 현재 상태 미수집’으로 쓴다. 관측 범위 분모에는 남겨 둔다. 새 검사라도 **수정한 자산·버전·배포 범위**와 일치하고 해당 취약점의 해소 결과도 있어야 한다. 처음에 경보 수만 비교했다면 내 결론을 지탱한 것은 수정 증거가 아니라 화면의 공백이었다.
{{< /answer >}}

## Sources

[8] https://docs.aws.amazon.com/securityhub/latest/userguide/what-is-securityhub.html — Introduction to AWS Security Hub CSPM - AWS Security Hub
[9] https://docs.aws.amazon.com/guardduty/latest/ug/what-is-guardduty.html — What is Amazon GuardDuty? - Amazon GuardDuty
[10] https://docs.aws.amazon.com/inspector/latest/user/what-is-inspector.html — What is Amazon Inspector? - Amazon Inspector
[11] https://docs.aws.amazon.com/config/latest/developerguide/WhatIsConfig.html — What Is AWS Config? - AWS Config
[12] https://docs.cloud.google.com/security-command-center/docs/security-command-center-overview — Security Command Center overview | Google Cloud Documentation
[13] https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction — Microsoft Defender for Cloud Overview - Microsoft Defender for Cloud | Microsoft Learn
[14] https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final — SP 800-53 Rev. 5, Security and Privacy Controls for Information Systems and Organizations | CSRC
