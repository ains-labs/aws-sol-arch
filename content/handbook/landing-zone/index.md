---
title: "계정을 만들었다. 운영을 시작해도 될까?"
weight: 1
topics: [landing-zone]
description: "계정 발급과 인계를 구분하고, 세 클라우드에서 같은 기준을 검증한다."
---

제조사 품질팀이 매일 불량률 리포트를 만듭니다. 이 가상 사례에서 개발자는 운영 데이터를 볼 필요가 없고, 운영팀도 감사에 쓸 로그를 지울 수 없어야 합니다. 그래서 개발과 운영을 서로 다른 계정에 두고, 로그는 두 팀이 지울 수 없는 별도 계정에 보관합니다.

처음 읽는다면: [쉬운 사례 · 교육 서버 반납](../training-server/)

더 연습하기: [소유자 없는 비용 명세](../owner-tag/) · [구독 이동 전 권한 비교](../subscription-move/) · [로그 수집 공백 복구](../log-gap/)

## 경계부터 그리기

품질팀은 운영 계정에 개발 계정보다 엄격한 제한을 적용하려고 합니다. 그래서 공장별로 OU(조직 단위)를 만드는 대신, 운영 OU와 비운영 OU에 계정을 나눠 넣습니다. 공장 조직도가 바뀌어도 그 이유만으로 계정의 보안 정책을 바꿀 필요는 없습니다.

- **계정을 묶고 발급할 때:** AWS Organizations에서 계정과 OU를 관리합니다. Control Tower로 랜딩 존과 통제를 설정하고, Account Factory로 같은 절차에 따라 계정을 발급합니다.[1][19]
- **계정의 역할을 나눌 때:** 관리 계정은 조직 관리에만 씁니다. 보안 도구 계정에는 탐지 결과를 모으고, 로그 보관 계정에는 증거를 보존합니다. 애플리케이션은 별도 워크로드 계정에서 실행합니다.

| 같은 목표 | AWS | Google Cloud | Azure |
|---|---|---|---|
| 정책을 상속할 위치 | Organizations → OU → 계정 | 조직 → 폴더 → 프로젝트 | Entra 테넌트 아래 관리 그룹 → 구독 → 리소스 그룹 |
| 새 환경 발급 | 필요한 기준선이 활성화된 등록 OU를 선택해 Account Factory로 발급 | 프로젝트 발급 절차에 폴더·결제·IAM·로그 라우팅 포함 | 구독 발급 절차에서 관리 그룹·RBAC·Policy·연결 설정 |
| 경계를 시험할 곳 | 워크로드 계정의 실행 역할과 중앙 로그 보관 계정 | 프로젝트의 실제 서비스 계정과 중앙 로그 대상 | 구독의 관리 ID와 중앙 로그 대상 |

표에서 비교한 것은 새 환경을 발급하고 운영하는 단위입니다. AWS 계정과 GCP 프로젝트, Azure 구독에서 신원·과금·정책 상속이 모두 같은 방식으로 작동하는 것은 아닙니다. GCP에서는 폴더의 제약이 프로젝트에 어떻게 적용되는지, Azure에서는 어느 관리 그룹이나 구독에 정책을 할당했는지 확인합니다.[15][16][4][17]

## 통제가 막는 것과 못 막는 것

| 통제 | 이 사례의 용도 | 착각하기 쉬운 한계 · 확인법 |
|---|---|---|
| 서비스 제어 정책(SCP) | 멤버 계정이 할 수 있는 작업의 상한 설정 | 권한을 부여하지 않는다. 관리 계정과 서비스 연결 역할 등 적용 예외가 있다. 정책이 붙은 OU와 실제 호출 주체를 함께 본다.[2] |
| IAM permissions boundary | 팀이 만든 사용자·역할에 자격 증명 기반 정책이 줄 수 있는 권한 제한 | boundary 자체는 허가가 아니다. 리소스 기반 정책·세션 주체도 별도로 검토한다.[3] |
| GCP Organization Policy / Azure Policy | 허용 위치·리소스 속성 등 공통 조건 집행 | IAM/RBAC에서 누가 쓸 수 있는지와 리소스가 어떤 모습이어야 하는지는 별개다. 상속·예외 범위 및 audit/deny 효과를 확인한다.[16][17] |
| 태그·라벨 | `owner`, `environment`, `data-class`로 비용·발견을 담당 팀에 연결 | 이름·값 표준이 있어도 모든 미태그 자원이 차단되는 것은 아니다. 지원 범위와 생성 경로를 확인하고 인벤토리에서 누락을 찾는다.[20] |
| 네트워크 분리 | 개발/운영의 VPC·VNet, 라우팅, 방화벽을 분리하고 필요한 흐름만 허용 | 서로 다른 계정도 공유 경로나 피어링으로 연결될 수 있다. 승인한 출발지→목적지와 차단할 경로를 각각 확인한다. |

## 인계 기준과 수명주기 런북

![계정 발급 결과를 받은 플랫폼 팀이 로그와 권한 경계를 검증한 뒤 인계하거나 보류하는 순서](sequence.svg)

[그림 크게 보기](sequence.svg) · [Mermaid 원본](sequence.mmd)

1. **발급 전:** 품질팀은 소유자, 비용 책임자, 데이터 등급, 사용할 지역, 폐기 조건을 제출합니다. 소유자가 없으면 발급을 보류합니다. 플랫폼 팀은 승인한 OU와 기준선 버전을 기록합니다.
2. **운영 데이터 반입 전:** 연동 로그인과 비상 접근 책임자, 최소 권한, 탐지 범위, 망 분리를 확인합니다. 중앙 로그 보관처에서 시험 이벤트도 찾아봅니다. 계정 ID만 있고 이 확인 기록이 없다면 운영 데이터를 넣지 않습니다.
3. **설정이 기준선에서 벗어나면(드리프트):** 변경 이력, 유효한 예외, 영향받은 계정을 확인합니다. Control Tower가 표시한 유형에 따라 OU 재등록이나 계정 업데이트 등 지원되는 방법을 고릅니다.[18] 먼저 한 계정에서 복구하고 로그가 다시 도착하는지 확인한 뒤 나머지 계정에 적용합니다. 수집이 끊겼던 시간은 그대로 기록합니다.
4. **계정을 닫기 전과 후:** 아래 순서로 확인합니다.
   - **사용 중단:** 소유자가 누가 이 계정을 쓰는지, 어떤 서비스가 연결돼 있는지 확인한 뒤 새 작업을 중단합니다.
   - **자료 보존:** 법적으로 보관할 자료와 복구할 자료를 정합니다. 보관 계정의 권한과 폐쇄 뒤에도 남는 키만으로 필수 데이터와 로그 사본을 복호화하고 복구해 봅니다. 보존할 자료가 불분명하거나 닫을 계정의 KMS 키가 여전히 필요하면 폐기하지 않습니다.
   - **폐쇄와 마무리:** 연결과 권한을 회수하고 승인된 절차로 계정을 닫습니다. 이후 남은 비용, 보관 책임자, 자산 대장을 대조합니다.

## 판단 연습

계정은 운영 OU에 들어갔고 태그도 정확합니다. 그런데 중앙 보관처에서 시험 이벤트를 찾을 수 없습니다. 운영팀에 계정을 인계할까요? 결정과 확신도(낮음·중간·높음)를 적고, 어떤 증거가 나오면 판단을 바꿀지도 하나 적어 보세요.

{{< answer >}}
**운영 인계를 보류합니다.** 계정은 올바른 OU에 들어갔지만, 이 계정의 로그가 중앙 보관처까지 도착하는지는 아직 확인하지 못했습니다.

- **OU와 태그로 확인한 것:** 어느 계정에 정책을 적용할지 정해졌습니다. 로그 전달에 성공했다는 뜻은 아닙니다.
- **인계 전에 확인할 것:** 시험 이벤트를 보낸 시각, 계정, 이벤트 식별자를 중앙 보관처의 기록과 대조합니다. 같은 이벤트를 찾아야 로그 전달을 확인한 것입니다.
- **GCP에서도:** 로그를 보낼 경로(로그 싱크)를 만들었어도 보관처에서 시험 이벤트를 찾지 못했다면 인계를 보류합니다.

처음에 인계해도 된다고 답했다면, 근거로 삼은 것이 설정 화면이었는지 보관처에서 찾은 기록이었는지 돌아보세요.
{{< /answer >}}

## Sources

[1] https://docs.aws.amazon.com/controltower/latest/userguide/what-is-control-tower.html — What Is AWS Control Tower? - AWS Control Tower
[2] https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html — Service control policies (SCPs) - AWS Organizations
[3] https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html — Permissions boundaries for IAM entities - AWS Identity and Access Management
[4] https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone — What is an Azure landing zone? - Cloud Adoption Framework | Microsoft Learn
[15] https://docs.cloud.google.com/resource-manager/docs/cloud-platform-resource-hierarchy — About resource hierarchy | Resource Manager | Google Cloud Documentation
[16] https://docs.cloud.google.com/organization-policy/overview — Organization Policy overview | Google Cloud Documentation
[17] https://learn.microsoft.com/en-us/azure/governance/policy/overview — Overview of Azure Policy - Azure Policy | Microsoft Learn
[18] https://docs.aws.amazon.com/controltower/latest/userguide/drift.html — Detect and resolve drift in AWS Control Tower - AWS Control Tower
[19] https://docs.aws.amazon.com/controltower/latest/userguide/account-factory.html — Provision and manage accounts with Account Factory - AWS Control Tower
[20] https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_tag-policies.html — Tag policies - AWS Organizations
