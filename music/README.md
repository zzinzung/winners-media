# 위너스 음악 라이브러리

저작권이 끝난 클래식 명곡을 클럽 드릴 비트로 편곡한 원곡 모음. 릴스·쇼츠 배경음용 (각 40초).

| 파일 | 곡 | BPM | 느낌 |
|---|---|---|---|
| club-drill-fate.mp3 | 운명 교향곡 (베토벤) | 142 | 무겁고 긴장감, 뉴스·규제 |
| club-drill-toccata.mp3 | 토카타와 푸가 (바흐) | 142 | 오르간, 가장 강렬 |
| club-drill-swan.mp3 | 백조의 호수 (차이콥스키) | 142 | 우아하고 어두움 |
| club-drill-elise.mp3 | 엘리제를 위하여 (베토벤) | 142 | 피아노, 비교적 부드러움 |
| club-drill-mountain.mp3 | 산왕의 궁전에서 (그리그) | 142 | 몰아치는 긴장감 |
| club-drill-carmen.mp3 | 카르멘 하바네라 (비제) | 144 | 끈적하고 섹시함 |
| club-drill-mozart40.mp3 | 교향곡 40번 (모차르트) | 144 | 급하고 긴장감 |
| club-drill-funeral.mp3 | 장송행진곡 (쇼팽) | 144 | 가장 어둡고 묵직함 |

다른 길이가 필요하면: `python3 drill2.py <곡키> <초> out.wav` (곡키: fate, toccata, swan, elise, mountain, carmen, mozart40, funeral)

## 하드 드릴 (145 BPM, 심장박동 인트로 + 찌그러진 808 + 금관 스탭)

| 파일 | 곡 | 느낌 |
|---|---|---|
| hard-drill-valkyrie.mp3 | 발퀴레의 기행 (바그너) | 가장 웅장, 전투 장면 |
| hard-drill-diesirae.mp3 | 진노의 날 (그레고리오 성가) | 합창, 불길함 |
| hard-drill-fugue.mp3 | 소푸가 G단조 (바흐) | 오르간, 묵직하고 차가움 |
| hard-drill-fate.mp3 | 운명 (베토벤) | 운명의 하드 버전 |

하드 버전 길이 바꾸기: `HARD=1 python3 drill2.py <곡키> <초> out.wav` (곡키: valkyrie, diesirae, fugue, fate)

## 용도
위너스 릴스·쇼츠·클립 전체에 내용 분위기에 맞춰 골라 씀.

## 밝은 드릴 (144 BPM, 장조, 멜로디 조금 더 크게)

| 파일 | 곡 | 어울리는 콘텐츠 |
|---|---|---|
| bright-drill-canon.mp3 | 캐논 (파헬벨) | 감성, 단지 풍경, 감사 인사 |

## 밝고 희망찬 EDM (위너스 원곡, 신시사이저 직접 합성)
인트로 → 빌드업 → 드롭 → 아웃트로, 약 40초

| 파일 | 곡 | BPM | 어울리는 콘텐츠 |
|---|---|---|---|
| edm-hope.mp3 | 희망 (C장조) | 126 | 거래 완료, 축하 |
| edm-sunrise.mp3 | 새벽 (F장조) | 124 | 새해, 입주, 감사 인사 |
| edm-rise.mp3 | 도약 (G장조) | 128 | 시세 상승, 좋은 소식 |

다시 만들기: `python3 edm.py <hope|sunrise|rise> out.wav`

## 서정 비트 (위너스 원곡, 약 42초)

| 파일 | 곡 | BPM | 어울리는 콘텐츠 |
|---|---|---|---|
| lyric-yeoun.mp3 | 여운 (피아노) | 84 | 단지 풍경, 하루 마무리 |
| lyric-golmok.mp3 | 골목 (일렉 피아노) | 78 | 옛 사진, 동네 변화 이야기 |

다시 만들기: `python3 lyric.py <yeoun|golmok> <초> out.wav`

## 내 음원 (사용자가 직접 만든 곡) — music/my/

| 파일 | 곡 | 길이 | 장르 | 메모 |
|---|---|---|---|---|
| my/open-floor-plan.mp3 | Open Floor Plan (앨범: Prime Opportunity) | 3:00 | Electronic Hip-Hop | 2026-12-23 저장. 원본은 영상 파일(1024×1024)에서 오디오만 추출. 회사 릴스에 쓰기 전 만든 도구의 상업적 이용 권리 확인 |
| my/calculated-margin.mp3 | Calculated Margin (앨범: Market Equilibrium) | 3:00 | Dark Modern Trap | 2026-12-23 저장. 영상 파일에서 오디오만 추출. 회사 릴스에 쓰기 전 상업적 이용 권리 확인 |
