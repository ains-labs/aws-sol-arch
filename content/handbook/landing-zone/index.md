---
title: "계정을 만들었다. 운영을 시작해도 될까?"
weight: 1
topics: [landing-zone]
description: "계정 발급과 인계를 구분하고, 세 클라우드에서 같은 기준을 검증한다."
---

가상의 제조사 품질팀은 불량률 리포트를 매일 만든다. 개발자가 운영 데이터를 직접 볼 필요는 없다. 계정 수를 정하기 전에 묻자. **개발자의 실수가 닿아서는 안 되는 데이터와 증거는 무엇인가?** 이 사례에서는 개발·운영 워크로드를 분리하고, 운영팀도 지울 수 없는 별도 로그 보관 경계를 둔다.

처음 읽는다면: [쉬운 사례 · 교육 서버 반납](../training-server/)

## 경계부터 그리기

AWS Organizations는 계정을 관리하고, OU(조직 단위)는 비슷한 제한을 받을 계정을 묶는다. Control Tower는 이 구조 위에 랜딩 존과 통제를 구성하며, Account Factory는 표준 절차로 계정을 공급한다.[1][19] 조직도에 따라 공장별 OU를 만들면 조직 개편이 곧 정책 변경이 된다. 이 사례는 **정책이 다른 이유**에 맞춰 운영·비운영 OU를 나눈다. 관리 계정은 조직 관리만, 보안 도구 계정은 발견 집계, 로그 보관 계정은 증거 보존, 워크로드 계정은 애플리케이션 실행을 맡긴다.

| 같은 목표 | AWS | Google Cloud | Azure |
|---|---|---|---|
| 정책을 상속할 위치 | Organizations → OU → 계정 | 조직 → 폴더 → 프로젝트 | Entra 테넌트 아래 관리 그룹 → 구독 → 리소스 그룹 |
| 새 환경 발급 | 필요한 기준선이 활성화된 등록 OU를 선택해 Account Factory로 발급 | 프로젝트 발급 절차에 폴더·결제·IAM·로그 라우팅 포함 | 구독 발급 절차에서 관리 그룹·RBAC·Policy·연결 설정 |
| 경계를 시험할 곳 | 워크로드 계정의 실행 역할과 중앙 로그 보관 계정 | 프로젝트의 실제 서비스 계정과 중앙 로그 대상 | 구독의 관리 ID와 중앙 로그 대상 |

GCP 프로젝트와 Azure 구독은 여기서 **발급·운영 단위**를 비교한 것이다. 세 플랫폼의 신원, 과금, 정책 상속이 동일하다는 뜻은 아니다. GCP의 계층·제약과 Azure의 랜딩 존·정책 할당은 각 공급자의 모델로 확인한다.[15][16][4][17]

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

1. **요청·승인:** 품질팀이 소유자, 비용 책임자, 데이터 등급, 사용 지역, 폐기 조건을 제출한다. 플랫폼 팀이 승인된 OU와 기준선 버전을 기록한다. 소유자가 없으면 발급을 보류한다.
2. **발급·인계:** 계정 ID가 생겨도 완료가 아니다. 연동 로그인과 비상 접근 담당자, 최소 권한, 로그 보관처에 도착한 시험 이벤트, 탐지 수집 범위와 망 경계를 확인한다. 기록이 없으면 운영 데이터 반입을 보류한다.
3. **드리프트 복구:** 기준선과 현재 설정이 다르면 변경 이력·유효한 예외·영향받은 계정을 먼저 맞춘다. Control Tower가 식별한 드리프트 유형에 맞춰 OU 재등록이나 계정 업데이트 등 지원되는 복구 경로를 선택한다.[18] 한 계정에서 검증하고 확장한다. 설정 복구 뒤 로그가 다시 도착했는지 확인한다. 수집이 끊겼던 시간대는 소급해서 ‘정상’ 처리하지 않는다.
4. **폐기:** 소유자가 소비자와 의존성을 확인한 후 신규 작업을 중지한다. 법적 보존·복구 필요성을 확인한다. 보관 계정의 권한과 폐쇄 뒤에도 유지할 키만 사용해 필수 데이터·로그 사본을 복호화하고 복구해 본다. 닫을 계정의 KMS 키가 여전히 필요하면 폐기를 멈춘다. 연결·권한을 회수하고 승인된 절차로 계정을 닫은 뒤 잔여 비용·보관 책임자·자산대장을 대조한다. 보존 대상이 불명확하면 폐기 보류다.

## 판단 연습

운영 OU에 편입됐고 태그도 정확하다. 그런데 중앙 보관처에는 시험 이벤트가 없다. **인계할 것인가?** 결정과 확신도(낮음·중간·높음)를 적고, 결정을 뒤집을 증거 하나를 적는다.

{{< answer >}}
보류한다. OU 소속과 태그는 정책의 적용 대상이라는 단서이지, 전달 경로의 작동 증거가 아니다. 발생 시각·대상 계정·이벤트 식별자를 보관처 기록과 대조한다. GCP에서 로그 싱크가 생성됐지만 대상에서 이벤트가 보이지 않을 때도 판단은 같다. 처음에 승인했다면 **설정 상태와 관찰 결과**를 혼동한 것이다.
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
