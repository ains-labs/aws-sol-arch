# aws-sol-arch · 클라우드 보안 아키텍트 핸드북

**[한국어 핸드북 읽기](https://ains-labs.github.io/aws-sol-arch/)** · [주제별 목차](https://ains-labs.github.io/aws-sol-arch/handbook/)

가상의 제조사 품질팀이 협력사에 불량률 리포트를 제공한다. 네 번의 결정을 따라가며 AWS를 중심으로 GCP·Azure의 통제 목표와 증거를 비교한다. 해설을 읽기 전에 **결정 / 확신도 / 결정을 뒤집을 증거**를 적어 본다.

| 장 | 결정 | 기본편 | 쉬운 사례 |
|---|---|---|---|
| 1 | 계정을 발급한 뒤 어떤 증거가 있어야 인계할까? | [랜딩 존](content/handbook/landing-zone/index.md) | [교육 서버 반납](content/handbook/training-server/index.md) |
| 2 | 외부 연동의 잔여 위험은 누가 수용할까? | [설계 리뷰와 예외](content/handbook/review/index.md) | [숨긴 시트가 있는 엑셀](content/handbook/summary-file/index.md) |
| 3 | 패치 배포와 취약점 종결은 어떻게 다른가? | [취약점과 감사 증거](content/handbook/posture/index.md) | [서버 네 대의 점검률](content/handbook/four-servers/index.md) |
| 4 | 같은 사실로 고객과 운영 리더에게 어떤 결정을 요청할까? | [CCoE 운영과 멘토링](content/handbook/ccoe/index.md) | [아침 보고서 교대 인계](content/handbook/shift-handover/index.md) |

## 주제별 추가 사례

| 카테고리 | 사례 1 | 사례 2 | 사례 3 |
|---|---|---|---|
| 계정과 랜딩 존 | [소유자 없는 비용 명세](content/handbook/owner-tag/index.md) | [구독 이동 전 권한 비교](content/handbook/subscription-move/index.md) | [로그 수집 공백 복구](content/handbook/log-gap/index.md) |
| 보안 아키텍처 리뷰 | [야간 배치의 비밀번호 교체](content/handbook/nightly-secret/index.md) | [복구 계정의 암호화 키](content/handbook/restore-key/index.md) | [협력사 전용 회선 전환](content/handbook/partner-route/index.md) |
| 취약점·컴플라이언스 | [주말을 포함한 수정 기한](content/handbook/weekend-sla/index.md) | [이상 로그인과 패치 분리](content/handbook/login-alert/index.md) | [분기 권한 검토의 감사 증거](content/handbook/audit-period/index.md) |
| CCoE 리더십 | [표준 개정과 전환 기한](content/handbook/standard-rollout/index.md) | [운영 인력 우선순위](content/handbook/competing-requests/index.md) | [신입 당직자의 중지 판단](content/handbook/oncall-rehearsal/index.md) |

## 읽고 고치기

**사례 해설 작성법:** 질문은 독자가 먼저 판단할 수 있도록 해설 밖에 둡니다. 해설 첫 문장에는 지금 내릴 결정을 씁니다. 경우가 갈리면 ‘검산만 필요할 때’, ‘작업자 이름까지 필요할 때’처럼 실제 조건을 불릿 앞에 놓고, 누가 무엇을 확인하거나 승인할지 적습니다. 숫자는 무엇을 센 것인지 단위를 붙이고, 비유는 같은 결론을 되풀이하지 않을 때만 씁니다.

Hugo **0.170.0**에서 검증한 독립 정적 사이트다. Ains Docs의 공통 CSS(`static/site.css`, `static/portal.css`)를 사이트와 함께 배포한다. 홈 → 카테고리 → 문서, 본문 목차, 카테고리별 검색을 제공한다. 기존 `/handbook/` 주소로도 사례 순서대로 읽을 수 있다. 검색은 브라우저 안에서만 실행하며, 원본 포털에 검색어나 요청을 보내지 않는다.

```sh
hugo server       # 터미널에 표시되는 로컬 URL로 열기
hugo              # Pages 게시 디렉터리 docs/ 생성
python3 tests/check_site.py
```

각 장의 `index.md`, `sequence.mmd`(Mermaid 시퀀스 원본), `sequence.svg`(정적 그림)는 같은 폴더에 있다. 그림을 바꾸면 Mermaid 11.12.2 호환 렌더러에서 SVG도 다시 내보낸다. 독자 브라우저에는 Mermaid나 외부 스크립트가 필요 없다. 게시 시 원고와 빌드 결과 `docs/`를 함께 커밋한다. GitHub Pages 소스는 `main:/docs`다.

**공개 범위:** 현대·메가존은 가상 보고의 독자 역할로만 등장한다. 본문은 두 회사의 정책·감사 결과·계약 SLA·실제 구성을 기술하지 않는다. 예시를 실무에 적용하려면 해당 고객의 통제 범위, 위험 수용권자와 기한을 다시 확인한다.
