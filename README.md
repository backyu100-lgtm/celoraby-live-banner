# celoraby-live-banner

큐텐 상세페이지에 거는 배너 이미지를 **주소는 그대로 두고 시간대별로 자동 교체**하는 저장소.

- 큐텐에 거는 주소: `https://backyu100-lgtm.github.io/celoraby-live-banner/counter.png`
- 교체 주기: 15분마다 (GitHub Actions) + GitHub Pages 캐시 약 10분 → 실제 반영은 최대 25~30분 늦을 수 있음

## 쓰는 법
1. `slots/` 폴더에 시간대별 이미지(가로 820)를 올린다. 같은 이름으로 덮어쓰면 디자인만 바뀜.
2. `schedule.json`에서 기간(start/end), 시간대별 이미지(default), 특정 날짜 전용 설정(dates)을 고친다.
3. 저장하면 바로 한 번 실행되고, 이후 15분마다 자동 실행.
4. 기간 밖이면 투명 1px 이미지가 나가서 상세페이지에 아무것도 안 보임.

수동 실행: Actions 탭 → 「배너 이미지 교체」 → Run workflow
