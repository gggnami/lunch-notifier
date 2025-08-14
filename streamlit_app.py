# -*- coding: utf-8 -*-
import os, json
import streamlit as st
import google.generativeai as genai

st.set_page_config(page_title="영화 추천 (Gemini)", page_icon="🎬")
st.title("🎬 취향 기반 영화 추천 – 최소본 (한글)")

# Gemini 초기화
genai.configure(api_key=os.environ.get("GOOGLE_API_KEY",""))

st.sidebar.header("🧭 취향 입력")
pref = st.sidebar.text_area("키워드/장르/감독/배우/분위기", "SF, 우주, 철학적, 가족애, Christopher Nolan")
k = st.sidebar.slider("추천 개수", 1, 20, 8)

PROMPT = """사용자 취향에 맞는 {k}편의 다양한 영화를 추천하라.
모든 내용은 반드시 한국어로 작성하라.
출력은 JSON 배열로만 하고, 다른 설명은 하지 마라.

각 영화 항목은 다음 구조여야 한다:
{{
  "title": "영화 제목",
  "year": 2024,
  "country": "제작 국가",
  "genres": "장르1, 장르2",
  "overview": "짧은 줄거리 설명",
  "poster": "포스터 이미지 URL"
}}

사용자 취향:
\"\"\"{pref}\"\"\""""

def call_gemini(pref: str, k: int):
    model = genai.GenerativeModel("gemini-1.5-flash")
    txt = model.generate_content(PROMPT.format(pref=pref, k=k)).text.strip()
    if txt.startswith("```"):
        txt = "\n".join([ln for ln in txt.strip("`").splitlines() if not ln.strip().lower().startswith("json")])
    return json.loads(txt)

st.markdown("---")
if st.button("🎯 추천받기"):
    items = call_gemini(pref, k)
    st.subheader(f"🏆 추천 결과 Top {min(k, len(items))}")
    for it in items[:k]:
        title   = it.get("title","(제목 없음)")
        year    = it.get("year","-")
        country = it.get("country","-")
        genres  = it.get("genres","")
        overview= it.get("overview","")
        poster  = it.get("poster","")
        c1, c2 = st.columns([1,3])
        with c1:
            if poster: st.image(poster, width=200)
            else: st.write("(포스터 없음)")
        with c2:
            st.markdown(f"### {title}  ({year}, {country})")
            if genres: st.write(f"**장르:** {genres}")
            if overview: st.write(overview)
        st.markdown("---")
    with st.expander("원본 JSON"):
        st.code(json.dumps(items, ensure_ascii=False, indent=2), language="json")
else:
    st.info("좌측에 취향을 입력하고 **추천받기**를 눌러 실행하세요.")
