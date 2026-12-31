# 모깎기체 Mokkakgi 1.100

![모깎기체](images/og.png)

획이 꺾이는 곳마다 45도로 틈을 낸 글꼴입니다. 전자시계의 숫자판처럼 획을 토막으로 나눴지만, 한글의 짜임을 먼저 잡고 그 위에 틈을 내도록 했습니다.

틈의 폭은 어느 글자에서나 비슷하게 맞췄습니다. Bold는 16, Light는 15쯤입니다(글자 크기 1,000 기준). Stripe는 Bold에 가로줄을 그어 만들었고, 줄이 획의 끝에 어중간하게 걸리지 않도록 글자마다 획의 높이를 줄에 맞췄습니다.

소개와 써 보기: https://notjust.co.kr/mokkakgi/

## 내려받기

[Mokkakgi.zip](https://github.com/foldedpress/mokkakgi/releases/latest/download/Mokkakgi.zip): OTF, 웹용 WOFF2, 라이선스 전문

맥의 크롬 브라우저와 인디자인 2027에서 확인했습니다. 종이에 찍어 보거나 일러스트레이터, 포토샵, 윈도에서 써 보지는 못했습니다.

## 1.100에서 바뀐 내용

- 글자마다 짙기를 고르게 맞췄습니다. 유난히 짙거나 옅어 보이는 글자가 없도록 획 굵기를 글자마다 다시 정했습니다. 자주 쓰는 한글 2,350자의 짙기 편차는 Bold가 4.1%에서 1.1%로, Light가 5.5%에서 1.8%로, Stripe가 6.8%에서 0.9%로 줄었습니다.
- 받침이 달라도 같은 닿자는 키와 굵기가 같아 보이게 했습니다. 발, 밤, 벌, 별의 ㅂ이 그렇습니다.
- 좁은 자리에서 찌그러지던 낱자를 폈습니다. 닫의 ㄷ, 값의 ㅂ, 글의 ㄹ, 앉의 ㄴ이 제 모양으로 서게 했습니다.
- 글자 폭은 1.001과 같고, 커닝은 새 모양에 맞춰 다시 쟀습니다.

전체 기록은 [FONTLOG](FONTLOG.txt)에 있습니다.

## 앞 판을 받으셨다면

인디자인을 끄고 앞 판의 파일을 새 파일로 바꿔 설치해 주세요. 이미 짜 둔 문서도 그대로 열립니다. 글자 폭은 그대로지만 커닝이 달라져 줄 길이가 조금 바뀔 수 있습니다. 앞 판으로 짠 글을 인디자인에서 새 판으로 열어 보니 1% 안쪽이었습니다. 마무리한 문서라면 줄이 바뀐 곳이 없는지 한번 살펴봐 주세요.

1.000에서 바로 넘어오셨다면, 세로로 짠 글은 부호와 글자 사이도 달라지니 함께 살펴봐 주세요. 맥에서 글꼴 이름이 계속 영문으로 보이면 인디자인을 끄고, 파인더의 '폴더로 이동'에서 `~/Library/Caches/Adobe InDesign`을 연 뒤 그 안의 `AdobeFnt_OSFonts.lst`를 찾아 지워 주세요. 지워도 인디자인이 켜지면서 새로 만드는 파일입니다.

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
- 1.100 evens out the text colour: stroke weights are set per syllable, the same initial consonant keeps its height and weight whatever the final, and letters that were squashed in tight spots keep their shape. Advance widths are the same as 1.001; kerning was measured again, so line lengths may change slightly. Checked in Chrome and InDesign 2027 on macOS, not in print, Illustrator, Photoshop or Windows.
- Free for commercial use under the SIL Open Font License 1.1

This font was made with AI. Claude was used for the drawing scripts, font production, checks, web page and this document. Han Haram set the direction, chose between versions and pointed out what to fix. No image-generation AI was used.
