# web-design-studio

어떤 사이트를 만들지 클로드가 하나씩 묻고, 옆 창에 시안을 띄워 고르게 한 뒤, 웹디자인 프롬프트를 만들어 주는 스킬이에요. 참조 이미지를 넣을 수 있고, 유명한 디자인 스킬의 지침을 상황에 맞게 골라 써요.

## 클로드 코드에 설치

```
/plugin marketplace add a90957814-dev/web-design-studio
/plugin install web-design-studio@web-design-studio
```

자동으로 업데이트받으려면 `/plugin`을 열고 Marketplaces에서 `web-design-studio`를 골라 자동 업데이트를 켜요. 한 번만 하면 돼요.

시안 창에는 [Node.js](https://nodejs.org) 18 이상이 필요해요.

## 클로드 앱에 설치

[앱용 ZIP](https://github.com/a90957814-dev/web-design-studio/releases/tag/app)을 받아 클로드 앱의 스킬 메뉴에 올려요. 앱에서는 시안이 대화 옆 아티팩트로 떠요. 새 버전이 나오면 ZIP을 다시 올려야 해요.

## 쓰기

그냥 말하면 돼요.

- "동아리 사이트 디자인하고 싶어"
- "이 이미지 같은 느낌으로 만들고 싶어" (이미지 첨부)
- "새 후보 봐줘"

## 업데이트

매주 월요일에 깃허브가 두 가지를 해요.

- **새 스킬 찾기.** 별 5,000개 이상, 만든 지 60일 이상, 최근 6개월 안에 고친 웹디자인 스킬을 [추천 목록](catalog.json)에 자동으로 넣어요. 내용을 검토한 목록은 아니에요.
- **쓰는 스킬 확인.** 원본이 바뀌면 검사한 뒤 승인 요청이나, 승인 요청을 만드는 링크가 담긴 이슈를 올려요. 저장소 주인이 승인해야 반영돼요. 스킬은 클로드가 따르는 지시문이라, 사람이 한 번 보도록 했어요.

## 개인정보

참조 이미지와 시안은 내 PC의 `.design-studio/` 폴더에 있고, 시안 창은 내 PC에서만 열려요. 이 스킬이 따로 모으거나 보내는 정보는 없어요. 대화와 이미지는 평소처럼 클로드로 전달돼요.

## 출처

`references/`의 글은 아래 저장소에서 가져왔어요. 맨 위 설정 부분을 빼고 일부는 파일 이름을 바꿨어요. 정확한 버전은 [sources.json](sources.json), 라이선스 전문은 [licenses](licenses)에 있어요.

| 저장소 | 만든 사람 | 라이선스 |
|---|---|---|
| [anthropics/skills](https://github.com/anthropics/skills) frontend-design | Anthropic | Apache 2.0 |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Paul Bakaus | Apache 2.0 |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | Emil Kowalski | MIT |
| [greensock/gsap-skills](https://github.com/greensock/gsap-skills) | GreenSock | MIT |
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | Hallmark contributors | MIT |
| [heydamir/unslop](https://github.com/heydamir/unslop) | unslop by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)) | CC BY 4.0 |
| [zanwei/design-dna](https://github.com/zanwei/design-dna) | the design-dna authors | MIT |

문답과 시안 창은 새로 만들었어요. 이 부분은 [MIT 라이선스](LICENSE)예요. 위 프로젝트들과 공식적인 관계는 없어요.
