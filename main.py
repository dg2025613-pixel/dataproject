import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="여름은 점점 더워지고 있는가?",
    layout="wide"
)

st.title("🌡️ 여름은 점점 더워지고 있는가?")
st.subheader("기상청 장기 기온 데이터를 이용한 통계적 탐구")

# 파일명 그대로 사용
df = pd.read_csv("ta_20260601093156.csv")

# 날짜 정리
df["날짜"] = df["날짜"].astype(str).str.strip()
df["날짜"] = pd.to_datetime(df["날짜"])

# 연도, 월 추출
df["연도"] = df["날짜"].dt.year
df["월"] = df["날짜"].dt.month

# 여름(6~8월)
summer = df[df["월"].isin([6, 7, 8])]

# 연도별 여름 평균기온
summer_year = (
    summer.groupby("연도")["평균기온(℃)"]
    .mean()
    .reset_index()
)

st.header("1. 연도별 여름 평균기온")

chart_data = summer_year.set_index("연도")
st.line_chart(chart_data)

# 선형회귀(1차)
x = summer_year["연도"].values
y = summer_year["평균기온(℃)"].values

slope, intercept = np.polyfit(x, y, 1)

st.header("2. 추세 분석")

st.metric(
    "연평균 상승량",
    f"{slope:.4f} ℃/년"
)

st.write(
    f"""
    추세선 기울기 = **{slope:.4f} ℃/년**

    기울기가 양수이면 시간이 지날수록
    여름 평균기온이 상승하고 있음을 의미합니다.
    """
)

# 예측 추세선
summer_year["추세선"] = slope * x + intercept

st.subheader("실제값과 추세선")

trend_df = summer_year.set_index("연도")[["평균기온(℃)", "추세선"]]
st.line_chart(trend_df)

# 초기 30년 vs 최근 30년
st.header("3. 초기 30년과 최근 30년 비교")

years = sorted(summer_year["연도"].unique())

first_years = years[:30]
last_years = years[-30:]

first_avg = summer_year[
    summer_year["연도"].isin(first_years)
]["평균기온(℃)"].mean()

last_avg = summer_year[
    summer_year["연도"].isin(last_years)
]["평균기온(℃)"].mean()

difference = last_avg - first_avg

col1, col2, col3 = st.columns(3)

col1.metric(
    "초기 30년 평균",
    f"{first_avg:.2f} ℃"
)

col2.metric(
    "최근 30년 평균",
    f"{last_avg:.2f} ℃"
)

col3.metric(
    "상승량",
    f"{difference:.2f} ℃"
)

# 상관계수
corr = np.corrcoef(x, y)[0, 1]

st.header("4. 상관관계 분석")

st.metric(
    "연도-기온 상관계수",
    f"{corr:.3f}"
)

if corr > 0:
    st.success("연도가 증가할수록 여름 평균기온도 증가하는 경향이 나타납니다.")
else:
    st.warning("뚜렷한 증가 경향이 확인되지 않습니다.")

# 가장 더웠던 여름
st.header("5. 가장 더웠던 여름 TOP 10")

top10 = (
    summer_year
    .sort_values("평균기온(℃)", ascending=False)
    .head(10)
)

st.dataframe(top10, use_container_width=True)

# 결론
st.header("6. 탐구 결론")

if slope > 0 and difference > 0:
    st.success(
        f"""
        데이터 분석 결과,

        • 여름 평균기온 추세선 기울기 : {slope:.4f} ℃/년
        • 최근 30년이 초기 30년보다 {difference:.2f} ℃ 높음
        • 상관계수 : {corr:.3f}

        따라서 장기적으로 볼 때
        **여름은 점점 더워지고 있다고 판단할 수 있습니다.**
        """
    )
else:
    st.error(
        "현재 데이터만으로는 여름이 더워지고 있다고 명확히 결론 내리기 어렵습니다."
    )
