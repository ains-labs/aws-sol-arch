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

## 중앙 로그 보관 계정: 삭제·변조 방지 설정과 점검 {#log-archive-checks}

**합격 기준은 세 가지입니다.** CloudTrail은 계속 기록할 수 있고, 개발팀과 운영팀은 로그를 지우거나 같은 이름으로 새 내용을 쓸 수 없으며, 감사 담당자는 보존한 **같은 버전**을 다시 열 수 있어야 합니다. 아래는 AWS 조직 추적과 Log Archive 멤버 계정을 쓰는 경우입니다.

**시험 준비:** 운영과 분리한 계정·추적·전용 S3 버킷·KMS 키에 같은 정책 구조를 적용합니다. 시험 추적에는 합성 작업만 기록합니다. 조직이 관리하는 기존 버킷 정책 전체를 바꾸거나, 운영 로그 삭제·운영 추적 중지·운영 키 비활성화로 시험하지 않습니다.

### 1. IAM과 SSO: 두 팀이 보관 계정의 관리자가 되지 못하게 한다

- **설정:** IAM Identity Center의 **AWS 계정 → Log Archive → 할당된 사용자 및 그룹**에서 개발·운영 그룹에 관리 권한 세트를 할당하지 않습니다. 열람이 필요하면 승인된 로그 경로만 읽는 별도 역할을 둡니다. 특정 버전의 열람에는 `s3:GetObjectVersion`을, SSE-KMS를 쓰면 해당 키의 복호화 권한도 따로 줍니다. 읽기 역할에는 쓰기·삭제·정책 변경 권한을 주지 않습니다.[23][31][51]
- **점검:** 두 팀의 실제 시험 세션에서 각각 `aws sts get-caller-identity`로 계정과 역할 ARN을 기록합니다. 양쪽의 역할 전환 권한과 보관 계정 관리 역할의 신뢰 정책도 대조합니다. 격리된 시험에서 두 팀 모두 보관 계정 관리 역할로 `AssumeRole`이 거부되어야 합니다. 직접 접근이 거부돼도 보관 계정 관리 역할을 맡을 수 있으면 격리에 실패한 것입니다.[23][33]

### 2. S3 Object Lock: 버킷 설정이 아니라 파일 버전을 잠근다

- **설정:** S3의 **버킷 → 속성**에서 버전 관리를 켜고 Object Lock의 **기본 보존 → Compliance(규정 준수)**와 승인된 고정 기간을 지정합니다. 기존 버킷도 지원하지만, 기본값은 새로 쓰는 버전에 적용됩니다. 기존 로그는 버전별 보존 상태를 조사하고, 필요한 버전에 별도로 보존을 적용합니다.[25][45][46]
- **점검:** `s3:GetObjectRetention` 등 조회 권한이 있는 감사 역할로 아래 세 값을 읽습니다. 버전 관리는 `Enabled`, 버킷 기본 모드는 `COMPLIANCE`여야 합니다. 새로 도착한 시험 로그 **버전 자체**에서도 `Mode=COMPLIANCE`이고 `RetainUntilDate`가 승인 기간과 맞아야 합니다. 버킷 화면만 맞고 버전에 보존 기한이 없으면 통과가 아닙니다.[25][45]

```sh
# 조회 전용. B, K, V는 시험 버킷 이름, 전달된 로그의 객체 키, 그 버전 ID입니다.
aws s3api get-bucket-versioning --bucket "$B" --query Status
aws s3api get-object-lock-configuration --bucket "$B"
aws s3api get-object-retention --bucket "$B" --key "$K" --version-id "$V"
```

**보존 기간은 먼저 시험 버킷에서 짧게 검증하세요.** 버킷에서 Object Lock을 켜면 끄거나 버전 관리를 중단할 수 없습니다. 이미 Compliance로 보호한 버전은 루트 사용자도 기한 전에 영구 삭제하거나 기간을 줄일 수 없습니다. 기본값을 나중에 바꿔도 그 버전의 기한은 짧아지지 않습니다. 운영 기간을 잘못 길게 정하면 그동안 보관 비용도 계속 듭니다.[25][45]

### 3. 버킷 정책: 수집기는 쓰고, 사람은 원본을 바꾸지 못하게 한다

**먼저 정상 전달을 허용합니다.** [AWS의 조직 추적용 버킷 정책 예시](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-s3-bucket-policy-for-cloudtrail.html)에서 `cloudtrail.amazonaws.com`에 버킷의 `s3:GetBucketAcl`과 지정 경로의 `s3:PutObject`를 허용합니다. `aws:SourceArn`은 **보관 계정이 아니라 조직 관리 계정 소유의 추적 ARN**과 일치시킵니다. 쓰기에는 실제 접두사 아래 `AWSLogs/o-조직ID/*` 등 공식 예시의 경로와 `s3:x-amz-acl = bucket-owner-full-control` 조건을 유지합니다.[24]

**그다음 명시적 거부를 추가합니다.** 아래는 **CloudTrail 전용 시험 버킷**에서 쓰는 세 개의 `Statement` 예입니다. 앞의 전달용 `Allow`를 대체하는 정책이 아닙니다. 예시 버킷과 역할 ARN을 바꾸고, 두 예외 역할을 개발·운영팀이 맡거나 변경할 수 없는지 먼저 확인합니다. 예외는 거부 대상에서 빼는 것이지 권한을 주는 것이 아닙니다.[23][50]

```json
[
  {
    "Sid": "OnlyCloudTrailMayWriteObjects",
    "Effect": "Deny", "Principal": "*", "Action": "s3:PutObject",
    "Resource": "arn:aws:s3:::example-log-archive/*",
    "Condition": {"StringNotEqualsIfExists": {"aws:PrincipalServiceName": "cloudtrail.amazonaws.com"}}
  },
  {
    "Sid": "ProtectArchivedVersions",
    "Effect": "Deny", "Principal": "*",
    "Action": ["s3:DeleteObject", "s3:DeleteObjectVersion", "s3:PutObjectRetention", "s3:PutObjectLegalHold", "s3:PutObjectAcl"],
    "Resource": "arn:aws:s3:::example-log-archive/*",
    "Condition": {"ArnNotEquals": {"aws:PrincipalArn": "arn:aws:iam::111122223333:role/RecordsCustodian"}}
  },
  {
    "Sid": "ProtectArchiveSettings",
    "Effect": "Deny", "Principal": "*",
    "Action": ["s3:DeleteBucket", "s3:PutBucketPolicy", "s3:DeleteBucketPolicy", "s3:PutBucketVersioning", "s3:PutBucketObjectLockConfiguration", "s3:PutLifecycleConfiguration"],
    "Resource": "arn:aws:s3:::example-log-archive",
    "Condition": {"ArnNotEquals": {"aws:PrincipalArn": "arn:aws:iam::111122223333:role/ArchiveChangeAdmin"}}
  }
]
```

- **어디까지 적용하나:** 첫 거부문은 버킷 전체에서 사람의 쓰기를 막습니다. Firehose나 AWS Config가 같은 버킷에 쓰는 환경에 그대로 붙이면 정상 전달까지 끊길 수 있습니다. 전용 버킷을 쓰거나 수집기별 경로와 쓰기 주체를 분리해 시험합니다.[24][37][50]
- **점검:** 양 팀의 시험 역할로 같은 키에 새 버전 쓰기와 삭제가 거부되는지 봅니다. 설정 변경은 보관 계정 안의 **예외가 아닌 시험 관리자**로 시험 버킷에 현재와 동일한 정책을 다시 저장하려 해도 거부되는지 봅니다. 외부 계정의 `PutBucketPolicy`는 소유 계정 제약만으로도 `405 Method Not Allowed`가 날 수 있으므로 그 응답을 명시적 거부의 증거로 세지 않습니다. 버킷 소유 계정 루트의 정책 변경도 버킷 정책만으로 막을 수 없으므로 다음 단계가 필요합니다.[47]

### 4. SCP: 버킷 소유자와 추적 관리자를 다른 위치에서 제한한다

- **보관 버킷:** Organizations에서 **Log Archive 멤버 계정 또는 그 OU**에 SCP를 연결합니다. 보호할 버킷 ARN을 대상으로 `s3:PutBucketPolicy`, `s3:DeleteBucketPolicy`, `s3:PutBucketVersioning`, `s3:PutBucketObjectLockConfiguration`, `s3:DeleteBucket` 등 설정 변경을 승인된 변경 역할 외에는 명시적으로 거부합니다. 예외 역할의 신뢰 정책과 변경 권한도 두 팀에서 분리합니다.[2][47]
- **수집기:** `cloudtrail:StopLogging`, `cloudtrail:DeleteTrail`, `cloudtrail:UpdateTrail`, `cloudtrail:PutEventSelectors`는 **추적을 관리할 수 있는 주체** 쪽에서 제한합니다. 보관 OU의 SCP 하나로 다른 계정의 추적 관리자까지 막을 수는 없습니다. 위임 관리자 멤버 계정에는 해당 계정의 SCP를, SCP가 적용되지 않는 조직 관리 계정에는 좁은 IAM 권한·별도 변경 승인·변경 알림을 씁니다. AWS Config도 쓴다면 레코더가 있는 멤버 계정에서 중지·삭제 권한을 따로 제한합니다. 서비스 연결 역할은 SCP 적용 대상이 아닙니다.[2][26]
- **점검:** 일반 멤버는 원래 조직 추적을 중지할 수 없습니다. 따라서 Log Archive 관리자의 거부 한 건만으로 SCP 효과라고 결론짓지 않습니다. **시험 OU에서 자기 시험 추적을 관리할 권한이 있는 관리자**를 사용하고, 시험 추적 ARN에도 같은 SCP가 적용되는지 확인합니다. 중지 요청 거부 사유·적용 정책·호출 ARN을 대조한 뒤, 다음 시험 이벤트도 도착하는지 봅니다.[2][26]

### 5. KMS: 로그를 남기는 권한과 읽지 못하게 할 권한을 분리한다

- **설정:** 고객 관리형 키를 쓰면 CloudTrail의 `kms:GenerateDataKey*` 허용문을 추적 ARN과 대상 계정의 암호화 컨텍스트로 제한합니다. 키 정보를 조회하는 `kms:DescribeKey`는 공식 키 정책의 별도 허용문을 사용합니다. 감사 역할에는 해당 키의 `kms:Decrypt`를 허용합니다. `kms:DisableKey`, `kms:ScheduleKeyDeletion`, `kms:PutKeyPolicy`는 일상 운영 권한에서 빼고 별도 키 관리자와 승인 절차로 관리합니다.[48][49]
- **점검:** 키 정책만 보지 말고 IAM 정책으로 위임한 권한과 실제로 맡을 수 있는 역할까지 확인합니다. `aws kms describe-key --key-id "$KEY_ARN"`으로 상태가 `Enabled`인지 보고, 감사 역할로 **그 키로 암호화된 같은 S3 버전**을 내려받아 로그 내용을 읽습니다. 운영 키를 꺼 보거나 삭제 예약을 걸어 시험하지 않습니다. 키가 삭제되면 Object Lock이 파일을 남겼어도 내용을 복구할 수 없습니다.[31][48][49]

### 6. 인수 시험: 두 계정의 이벤트 도착과 양 팀의 변경 거부를 함께 본다

| 누가 무엇을 하나? | 통과로 인정할 기록 |
|---|---|
| 개발·운영 시험 담당자가 각 계정의 시험 EC2 리소스에 서로 다른 태그를 붙입니다. 추적의 쓰기 관리 이벤트 범위에 포함된 작업을 고릅니다. | 보관 담당자가 중앙 S3의 로그 파일에서 **두 계정 각각**의 `CreateTags`, 계정·호출 역할·대상·시각을 대조하고 `eventID`, 객체 키, `VersionId`를 기록합니다. S3 `PutObject`를 시험 이벤트로 쓰려면 해당 시험 버킷의 **쓰기 데이터 이벤트**를 먼저 켭니다.[26][27][29] |
| 두 팀의 시험 역할이 같은 **격리된 합성 로그 파일**에 각각 쓰기, 버전 미지정 삭제, 특정 버전 영구 삭제를 요청합니다. | 세 요청 모두 각 역할에서 `AccessDenied`여야 합니다. 버전 미지정 삭제가 성공해 삭제 마커가 생겼다면 원본이 잠겨 있어도 ‘두 팀의 삭제 차단’은 실패입니다. 잘못된 버전 ID, 파일 없음, KMS 오류, 시간 초과도 S3 정책 거부로 세지 않습니다.[25][45] |
| 감사 역할이 처음 적은 `VersionId`로 원본을 다시 읽고 후속 시험 이벤트를 조회합니다. | 원본 두 건의 `eventID`가 그대로이고 새 이벤트도 도착해야 합니다. 별도로 CloudTrail **로그 파일 무결성 검증**을 켰다면 다이제스트 도착 후 `aws cloudtrail validate-logs`로 리전·기간·추적 ARN·멤버 계정 ID를 지정해 검증합니다. 이는 전달 후 변조를 **탐지**하는 검사이지 삭제를 막는 설정이 아닙니다.[52][53] |

**거부 원인을 구분하려면:** 잠긴 버전의 삭제 거부만으로 IAM과 Object Lock 중 어디서 막았는지는 알 수 없습니다. 보존 자체를 확인하려면 격리 환경에서 버전 삭제 권한을 따로 받은 보존 담당자가 같은 조건의 합성 버전 둘을 비교합니다. 보존 기한이 지났고 법적 보존(legal hold)이 없는 버전은 삭제할 수 있고, 기한이 남은 Compliance 버전은 삭제할 수 없어야 합니다. 개발·운영 역할에는 이 시험을 위해 권한을 추가하지 않습니다.[25][45]

**인계 기록:** 시험 시각(UTC), 호출 계정·역할 ARN, 요청 종류·대상 버전, 기대값·관측값, AWS 요청 ID 또는 이벤트 ID, 재확인 담당자를 남깁니다. **중앙 도착·양 팀의 변경 거부·원본 재열람 중 하나라도 빠지면 인계를 보류합니다.**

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
[45] https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock-managing.html — Object Lock considerations - Amazon Simple Storage Service
[46] https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock-configure.html — Configuring S3 Object Lock - Amazon Simple Storage Service
[47] https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketPolicy.html — PutBucketPolicy - Amazon S3
[48] https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-kms-key-policy-for-cloudtrail.html — Configure AWS KMS key policies for CloudTrail - AWS CloudTrail
[49] https://docs.aws.amazon.com/kms/latest/developerguide/deleting-keys.html — Delete an AWS KMS key - AWS Key Management Service
[50] https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_notprincipal.html — AWS JSON policy elements: NotPrincipal - AWS Identity and Access Management
[51] https://docs.aws.amazon.com/singlesignon/latest/userguide/permissionsetsconcept.html — Manage AWS accounts with permission sets - AWS IAM Identity Center
[52] https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-validation-intro.html — Validating CloudTrail log file integrity - AWS CloudTrail
[53] https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-validation-cli.html — Validating CloudTrail log file integrity with the AWS CLI - AWS CloudTrail
