---
title: "계정을 만들었다. 운영을 시작해도 될까?"
weight: 1
topics: [landing-zone]
description: "계정 발급과 인계를 구분하고, 세 클라우드에서 같은 기준을 검증한다."
---

제조사 품질팀이 매일 불량률 리포트를 만듭니다. 개발자는 합성 데이터로 계산식을 고치고, 운영 배치만 실제 검사 기록을 읽어야 합니다. 감사 때는 두 팀이 바꿀 수 없는 기록도 필요합니다. 이 가상 설계에서는 **누가 읽을 수 있는지**를 운영 계정에서 정하고, **누가 로그를 쓰고 보관하는지**는 별도 계정에서 정합니다.

처음 읽는다면: [쉬운 사례 · 교육 서버 반납](../training-server/)

더 연습하기: [랜딩 존 거버넌스의 판단 유형별 사례](../../topics/landing-zone/)

## 경계부터 그리기

### 1. 개발과 운영은 별도 계정으로, 공통 정책은 OU에

- **발급:** 플랫폼 팀이 Control Tower의 Account Factory에서 개발용·운영용 계정을 각각 신청합니다. 필요한 기준선이 활성화된 등록 OU를 선택합니다. 개발 계정의 역할에 준 권한이 운영 계정의 리소스로 자동 복사되지는 않습니다.[1][19][23]
- **배치:** AWS Organizations에서 개발 계정은 비운영 OU(조직 단위), 운영 계정은 운영 OU에 둡니다. 예를 들어 운영 OU에 감사 설정 변경을 제한하는 SCP를 붙이면 그 아래 멤버 계정에 적용됩니다. 공장별로 정책을 다시 쓰거나 개발 OU에 같은 제한을 붙일 필요가 없습니다. **OU는 정책을 물려주는 위치이지, 데이터를 담는 곳이나 방화벽이 아닙니다.**[2]
- **역할 분리:** 관리 계정은 조직 관리에만 씁니다. 앱은 워크로드 계정에서 실행하고, 탐지 결과는 보안 도구 계정에서 검토합니다. 감사 원본을 보존할 S3 버킷은 이들과 분리한 로그 보관 계정이 소유합니다.

### 2. 개발자가 운영 데이터를 읽으려 하면 어디서 막힐까?

품질팀의 합성 시험 파일 하나를 예로 들어 봅니다. 같은 파일에 대해 **운영 배치 역할은 읽기 성공, 개발자 역할은 읽기 거부**가 기대 결과입니다. 다음 세 가지를 따로 봐야 합니다.

- **개발 역할로 S3를 직접 읽는 경우:** 개발자가 운영 버킷의 객체에 `s3:GetObject`를 요청합니다. 이런 교차 계정 요청은 호출자 쪽 정책과 운영 버킷 쪽 정책이 모두 허용해야 합니다. 이 설계에서는 개발 역할에 운영 객체 읽기를 부여하지 않고, 버킷 정책도 개발 역할에 접근을 열지 않습니다. 반면 운영 배치 역할에는 읽어야 하는 객체 경로만 허용합니다.[23]
- **운영 역할로 바꿔 읽는 경우:** `sts:AssumeRole`은 운영 역할의 임시 자격 증명을 받는 별도 요청입니다. 개발 주체 쪽의 역할 전환 권한과 운영 역할의 **신뢰 정책**(누가 이 역할을 맡을 수 있는지)을 함께 봅니다. 운영 역할이 개발팀을 신뢰하도록 두면, 개발 역할의 S3 권한만 지워서는 이 경로를 닫지 못합니다.[33]
- **사설 RDS에 연결하는 경우:** 여기서는 객체 권한보다 먼저 패킷이 DB 포트까지 가는지 봅니다. 계정이 달라도 VPC 피어링과 양쪽 서브넷의 라우팅이 있으면 사설 경로가 생길 수 있습니다. 운영 DB의 보안 그룹은 운영 앱에서 오는 DB 포트만 허용하고 개발망은 허용하지 않습니다. 운영 앱의 시험 조회와 개발망의 연결 제한을 각각 확인합니다. **포트에 연결됐다는 것과 DB 사용자가 쿼리 권한을 받았다는 것은 다릅니다.**[28][32]

**누가 더 넓은 권한을 주려고 하면 어디서 제한할까요?**

- **운영 OU 전체:** 서비스 제어 정책(SCP)에서 명시적으로 거부한 작업은 해당 멤버 계정의 관리자도 할 수 없습니다. 관리 계정의 주체와 서비스 연결 역할에는 SCP가 적용되지 않습니다.[2]
- **팀이 만드는 역할 하나:** IAM permissions boundary(권한 경계)는 그 역할의 자격 증명 기반 정책이 줄 수 있는 최대 권한을 정합니다. 팀에 역할 생성을 위임할 때는 지정한 경계를 붙여야 생성할 수 있게 하고, 팀 마음대로 경계를 바꾸거나 떼지 못하게 합니다.[3]
- **실제 읽기 허가는 별개:** SCP와 권한 경계가 모두 허용 범위에 두더라도 그것만으로 `GetObject`가 허가되지는 않습니다. 호출 역할의 정책과 리소스 정책이 누구에게 어떤 작업을 허용하는지 확인합니다.[2][3][23]

### 3. 중앙으로 로그를 쓰는 주체와 지우는 주체를 분리한다

- **감사 로그가 가는 길:** 조직 관리 계정이나 CloudTrail 위임 관리자가 조직 추적(organization trail)의 기록 범위와 목적지를 지정합니다. 멤버 계정에서 수집 대상 API 호출이 발생하면 **개발자나 운영자가 아니라 CloudTrail 서비스**가 로그 파일을 보관 계정의 S3에 씁니다. 버킷 정책은 `cloudtrail.amazonaws.com`에 필요한 버킷 ACL 확인과 지정한 조직 경로의 `s3:PutObject`를 허용하고, `aws:SourceArn`으로 어느 추적의 요청인지 제한합니다.[24][26]
- **앱의 운영 로그는 다른 길:** 배치가 남긴 ‘리포트 생성 완료’ 메시지는 CloudTrail이 대신 모아 주지 않습니다. 예를 들어 앱이 CloudWatch Logs에 기록하면 구독 필터가 해당 로그를 중앙 Firehose로 보내고, Firehose가 보관 계정의 S3에 저장하게 구성합니다. 감사 이벤트와 앱 메시지는 서로 다른 시험 기록으로 확인합니다.[30][37]
- **두 팀이 원본을 바꾸지 못하게 하는 방법:** 두 팀 역할에는 보관 버킷에 쓰기·삭제하거나 정책을 바꿀 권한을 주지 않습니다. 보관 계정의 관리 역할도 두 팀이 맡지 못하게 합니다. 규정상 일정 기간 원본을 남겨야 한다면 버전 관리를 켜고 S3 Object Lock을 적용합니다. **Compliance 모드로 잠근 원본 버전은 보존 기한 전에는 계정의 루트 사용자도 영구 삭제할 수 없습니다.** 같은 이름에 새 버전이나 삭제 마커가 생겨도 보호된 원본 버전이 지워진 것은 아닙니다.[23][25][33]
- **키도 함께 보존:** 고객 관리형 KMS 키로 암호화한다면, 버킷과 키의 관리 권한을 분리하고 보관 담당자가 허가된 역할로 원본을 읽어 복호화할 수 있어야 합니다. Object Lock이 객체 버전을 남겨 줘도 쓸 수 있는 복호화 키까지 보장하지는 않습니다.[25][31]

### 인계 때 대조할 네 가지 증거

다음은 **합성 자료로 수행할 인수 시험**이지, 실제 고객 환경의 측정 결과가 아닙니다. 실제 로그나 고객 데이터로 삭제 시험을 하지 않습니다.

| 시험 | 어디서 무엇을 보면 통과인가? |
|---|---|
| 같은 운영 시험 객체를 두 역할로 읽기 | 운영 배치는 지정한 객체를 읽고, 개발 역할의 동일 요청은 권한 거부를 받습니다. 개발자가 운영 역할로 전환할 수 없는지도 별도로 확인합니다. 연결 시간 초과는 IAM 거부의 증거가 아닙니다. |
| 감사 이벤트의 중앙 도착 | 기록 대상인 운영 계정의 시험 리소스에 태그를 붙입니다. 보안 담당자가 **중앙 S3에 도착한 로그 파일**에서 `eventName=CreateTags`(EC2 예시), 역할, 대상과 요청 시각을 대조하고 `eventID`를 남깁니다. 멤버 계정 콘솔에서 최근 이벤트가 보이는 것만으로는 중앙 전달을 입증할 수 없습니다.[26][29] |
| 운영 로그의 중앙 도착 | 앱이 민감 정보 없는 시험 표식 `handover-test-01`을 한 번 남깁니다. 보관 담당자는 중앙 운영 로그에서 같은 표식을 찾습니다. 감사 로그만 도착했다면 앱 로그 전달은 아직 미확인입니다. |
| 보관본 보호와 복구 | 같은 정책·키·보존 조건을 적용한 **시험용 객체 버전**에서 양 팀 역할의 변경·버전 삭제가 거부되는지 확인합니다. 보관 역할은 같은 버전 ID로 원본을 다시 읽어야 합니다. 보호된 버전을 조회하지 않고 목록에서 이름이 사라졌다는 사실만으로 삭제됐다고 판단하지 않습니다.[25][31] |

**계정 ID는 발급 증거이고, 중앙 S3에서 찾은 시험 이벤트는 전달 증거입니다.** 하나를 다른 하나로 대신할 수 없습니다. 운영 데이터 읽기 경계나 필수 로그 도착이 미확인이면 인계를 보류합니다. 특히 S3 객체의 `GetObject` 자체를 감사하려면 대상 버킷의 **읽기 데이터 이벤트**도 추적에 포함해야 합니다. 기본 관리 이벤트 수집만으로는 객체 읽기가 남지 않습니다.[27]

### 같은 목표를 GCP·Azure에 적용하면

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

![개발과 운영 역할로 같은 시험 객체를 읽은 뒤, CloudTrail이 보관 계정 S3에 쓴 이벤트를 대조해 인계하는 순서](sequence.svg)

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
- **인계 전에 확인할 것:** 시험 요청 시각·계정·대상을 중앙 S3의 이벤트와 대조하고, 일치한 기록의 `eventID`와 파일 위치를 남깁니다. 같은 이벤트를 찾아야 로그 전달을 확인한 것입니다.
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
[23] https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html — Cross-account policy evaluation logic - AWS Identity and Access Management
[24] https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-s3-bucket-policy-for-cloudtrail.html — Amazon S3 bucket policy for CloudTrail - AWS CloudTrail
[25] https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html — Locking objects with Object Lock - Amazon Simple Storage Service
[26] https://docs.aws.amazon.com/awscloudtrail/latest/userguide/creating-trail-organization.html — Creating a trail for an organization - AWS CloudTrail
[27] https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html — Logging data events - AWS CloudTrail
[28] https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-routing.html — Update your route tables for a VPC peering connection - Amazon Virtual Private Cloud
[29] https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html — CloudTrail record contents for management, data, and network activity events - AWS CloudTrail
[30] https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/SubscriptionFilters.html — Log group-level subscription filters - Amazon CloudWatch Logs
[31] https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html — Using server-side encryption with AWS KMS keys (SSE-KMS) - Amazon Simple Storage Service
[32] https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.RDSSecurityGroups.html — Controlling access with security groups - Amazon Relational Database Service
[33] https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_permissions-to-switch.html — Grant a user permissions to switch roles - AWS Identity and Access Management
[37] https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CrossAccountSubscriptions-Firehose-Account.html — Cross-account cross-Region account-level subscriptions using Firehose - Amazon CloudWatch Logs
