# 모깎기체 Mokkakgi 1.000

![모깎기체](images/og.png)

획이 꺾이는 곳마다 45도로 틈을 낸 글꼴입니다. 전자시계의 숫자판처럼 획을 토막으로 나눴지만, 한글의 짜임을 먼저 잡고 그 위에 틈을 내도록 했습니다.

틈의 폭은 글자마다 같게 맞췄습니다. Bold는 26, Light는 24입니다(글자 크기 1,000 기준). Stripe는 Bold에 가로줄을 그어 만들었고, 줄이 획의 끝에 어중간하게 걸리지 않도록 글자마다 획의 높이를 줄에 맞췄습니다.

소개와 써 보기: https://notjust.co.kr/mokkakgi/

## 내려받기

[Mokkakgi.zip](https://github.com/foldedpress/mokkakgi/releases/latest/download/Mokkakgi.zip): OTF, 웹용 WOFF2, 라이선스 전문

1.000은 0.600을 처음 공개한 뒤 획 굵기를 고르게 맞추고(0.700) 이어 세 차례(0.800, 0.900, 1.000) 더 고친 판입니다. 그래도 지금까지는 맥의 크롬 브라우저에서만 확인했습니다. 종이에 찍어 보거나 인디자인, 일러스트레이터, 윈도에서 써 보지는 못했습니다.

## 1.000에서 바뀐 내용

- 틈은 가늘게, 모는 크게 깎았습니다.
- ㄹ은 두 곳에만 틈을 내고 가운데 꺾임은 모만 깎아 접힌 띠로 했습니다. ㅎ 밑 ㅇ의 틈은 넷에서 둘로 줄였고, 겹받침(훑, 흙, 넋, 값)은 틈 없이 모만 깎았습니다.
- 안쪽 모를 깊게 깎아 꺾인 띠가 모서리에서도 같은 굵기로 돌게 했습니다.
- 획 굵기 폭비 Bold 1.50에서 1.32로, Light 1.35에서 1.24로, Stripe 1.13에서 1.14로

폭비는 완성형 2,350자에서 잰 획 굵기의 5%와 95% 사이 비율이고, 짙기 편차는 글자마다 먹이 차지하는 넓이의 편차입니다. 둘 다 작을수록 고릅니다. 전체 기록은 [FONTLOG](FONTLOG.txt)에 있습니다.

## 견본

![Bold, Light, Stripe](images/styles.png)

![이어 쓴 글](images/text.png)

## 규칙

- 꺾이는 곳을 45도로 잘랐습니다. ㄱ, ㄴ, ㄷ, ㄹ, ㅁ, ㅂ, ㅇ의 모서리에 같은 폭의 틈을 냈습니다.
- 쌍자음은 틈으로 갈랐습니다. ㄸ과 ㄲ은 두 낱자 사이를 비워, 작은 크기에서도 한 덩어리로 뭉치지 않게 했습니다.
- 숫자 0에는 사선을 비웠습니다. 로마자 O와 나란히 놓아도 갈리도록 했습니다.

## 글자

한글 11,172자를 모두 넣었습니다. 여기에 한글 낱자 93자, 로마자와 유럽 글자, 그리스 글자, 숫자, 문장부호와 기호를 더해 모두 12,322자입니다. 한자와 가나, 키릴 글자는 넣지 않았습니다.

## 쓰는 법

Bold와 Stripe는 24pt 이상, Light는 18pt 이상. 행간 130~150%. 한글과 로마자에 커닝을 넣었으니, 쓰는 프로그램에서 커닝을 '메트릭'으로 두세요.

## 라이선스

[SIL 오픈 폰트 라이선스 1.1](OFL.txt)을 따릅니다. 인쇄, 웹, 영상, 로고에 무료로 쓸 수 있고, 고치거나 다시 나눠도 됩니다. 글꼴 파일만 따로 팔 수는 없습니다. 고친 글꼴을 나눌 때는 같은 라이선스를 붙여야 합니다.

## AI 활용

이 글꼴은 AI(Claude)를 써서 만들었습니다. 글자를 그리는 스크립트와 글꼴 파일, 검사, 소개 페이지와 이 문서를 Claude와 함께 작업했습니다. 글꼴의 방향을 잡고 시안을 고르고 고칠 곳을 짚은 사람은 한하람입니다.

이미지 생성 AI는 쓰지 않았습니다. 글자의 윤곽은 모두 [build](build/BUILD.md)의 스크립트로 계산했습니다.

## 함께 만든 여덟 벌

- [세모꼴](https://github.com/foldedpress/semokkol): 곁줄기를 세모로 바꾼 글꼴
- **모깎기체**: 꺾이는 곳마다 45도 틈을 낸 글꼴
- [질주체](https://github.com/foldedpress/jilju): 획의 왼쪽 끝을 칼날로 깎은 기운 글꼴
- [굽은관체](https://github.com/foldedpress/gubeungwan): 둥글게 휜 관에 구슬을 꿴 글꼴
- [기운모꼴](https://github.com/foldedpress/kiunmo): 두 줄에 한 칸씩 기운 픽셀 이탤릭
- [방울모꼴](https://github.com/foldedpress/bangulmo): 픽셀 칸마다 방울을 놓아 이은 글꼴
- [주사선체](https://github.com/foldedpress/jusaseon): 브라운관의 주사선으로 그은 글꼴
- [오락실체](https://github.com/foldedpress/oraksil): 아래로 갈수록 점이 작아지는 글꼴

## 만든 곳

접힌프레스, 한하람디자인스튜디오 (https://notjust.co.kr)

## English

Strokes break at every corner with a 45-degree slit, like a segment display rebuilt on Hangul proportions. Bold, Light and a striped cut.

- All 11,172 modern Hangul syllables, Latin with European accents, Greek, figures, punctuation and symbols: 12,322 characters
- Styles: Bold, Light, Stripe
- 1.000 comes after three rounds of revision since the first release (0.600), but so far it has been checked only in Chrome on macOS, not in print, InDesign, Illustrator or Windows.
- Free for commercial use under the SIL Open Font License 1.1

This font was made with AI. Claude was used for the drawing scripts, font production, checks, web page and this document. Han Haram set the direction, chose between versions and pointed out what to fix. No image-generation AI was used.
