# BIM 뷰어 시험판 (PMS 화면 안에서 IFC 보기)

PMS 화면 안에 오픈소스 BIM 뷰어를 넣을 수 있는지 확인하는 시험판입니다. PMS 본 코드와는 아직 연결하지 않았습니다.

- `make_ifc.py`: IfcOpenShell로 3층 골조 샘플 IFC(`sample.ifc`)와 연결표(`links.json`)를 만듭니다. 각 객체에 `PMS_Link` 속성(작업 ID·위치 코드·공종 코드)을 넣습니다.
- `viewer.html`: web-ifc(MPL-2.0)와 three.js(MIT)로 브라우저에서 IFC를 열고, 공정 상태(완료·진행·미착수)로 색을 칠합니다(4D). 객체를 누르면 연결된 작업을 보여 줍니다.
- 외부 CDN을 쓰지 않습니다. 모든 파일을 PMS 서버에서 내려주므로 사내망에서도 동작합니다.

```bash
pip install ifcopenshell      # 0.9.0 확인
npm install                   # web-ifc 0.0.81, three 0.187.0
python make_ifc.py
python -m http.server 8765    # http://localhost:8765/viewer.html
```

![시험판 화면](poc.png)

## 측정 결과 (클라우드 컨테이너, 헤드리스 Chromium, 소프트웨어 렌더링)

| 모델 | IFC 크기 | 객체 수 | 열기(해석+화면 구성) | JS 메모리 |
|---|---|---|---|---|
| 3층 | 25KB | 24 | 즉시 | — |
| 20층 | 3.7MB | 3,640 | 1.0초 | 45MB |
| 60층 | 11.3MB | 10,920 | 3.3초 | 81MB |

- 객체가 단순한 상자(기둥·보·슬래브·벽)라서 실제 모델보다 유리한 조건입니다. 곡면·설비(MEP)·상세 부재가 많으면 같은 객체 수라도 더 느립니다.
- 열기 시간은 객체 수에 거의 비례했습니다(약 0.3ms/객체). 수백 MB짜리 실제 모델을 그대로 열면 수십 초~수 분과 GB 단위 메모리가 예상되므로, 실사용에서는 서버에서 미리 변환(That Open Fragments)하고 층·구역 단위로 나눠 받아야 합니다.
