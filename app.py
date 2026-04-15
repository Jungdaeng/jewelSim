import streamlit as st
import copy

# ─── 페이지 설정 ───
st.set_page_config(
    page_title="마비노기 보석 태그 교환 시뮬레이터",
    page_icon="💎",
    layout="wide",
)

# ─── 태그 목록 및 색상/이모지 ───
TAGS = ["방해", "연타", "강타", "이동", "소환", "보조", "생존", "원소"]

TAG_COLORS = {
    "방해": "#e74c3c",
    "연타": "#f39c12",
    "강타": "#e67e22",
    "이동": "#2ecc71",
    "소환": "#9b59b6",
    "보조": "#3498db",
    "생존": "#1abc9c",
    "원소": "#e84393",
}

TAG_EMOJI = {
    "방해": "🛡️",
    "연타": "⚡",
    "강타": "💥",
    "이동": "🏃",
    "소환": "🌀",
    "보조": "💫",
    "생존": "❤️",
    "원소": "🔮",
}

# ─── CSS 스타일 ───
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap');

.stApp {
    font-family: 'Noto Sans KR', sans-serif;
}

.main-title {
    text-align: center;
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    padding: 30px 20px;
    border-radius: 16px;
    margin-bottom: 24px;
    border: 1px solid #6c5ce7;
    box-shadow: 0 0 30px rgba(108, 92, 231, 0.3);
}
.main-title h1 {
    color: #fff;
    font-size: 2rem;
    font-weight: 900;
    margin: 0;
    text-shadow: 0 0 20px rgba(108, 92, 231, 0.8);
}
.main-title p {
    color: #b8b5ff;
    font-size: 0.95rem;
    margin: 8px 0 0 0;
}

.gem-card {
    background: linear-gradient(145deg, #1a1a2e, #16213e);
    border: 1px solid #3a3a6a;
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 10px;
    transition: all 0.3s;
    box-shadow: 0 4px 15px rgba(0,0,0,0.3);
}
.gem-card:hover {
    border-color: #6c5ce7;
    box-shadow: 0 4px 20px rgba(108, 92, 231, 0.2);
}

.gem-name {
    color: #dda0dd;
    font-weight: 700;
    font-size: 1.05rem;
    margin-bottom: 8px;
}

.tag-badge {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 0.85rem;
    font-weight: 600;
    margin: 3px 4px 3px 0;
    color: #fff;
    text-shadow: 0 1px 2px rgba(0,0,0,0.3);
}

.tag-summary-box {
    background: linear-gradient(145deg, #1a1a2e, #16213e);
    border: 1px solid #3a3a6a;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 16px;
}

.exchange-box {
    background: linear-gradient(145deg, #1a1a2e, #0f3460);
    border: 1px solid #6c5ce7;
    border-radius: 16px;
    padding: 24px;
    text-align: center;
    box-shadow: 0 0 25px rgba(108, 92, 231, 0.15);
}

.exchange-arrow {
    font-size: 2rem;
    color: #6c5ce7;
    margin: 0 10px;
}

.count-change-up {
    color: #2ecc71;
    font-weight: 700;
}
.count-change-down {
    color: #e74c3c;
    font-weight: 700;
}
.count-change-same {
    color: #95a5a6;
    font-weight: 500;
}

.section-header {
    color: #b8b5ff;
    font-size: 1.15rem;
    font-weight: 700;
    margin: 20px 0 12px 0;
    padding-bottom: 8px;
    border-bottom: 2px solid #3a3a6a;
}

.swap-result-header {
    text-align: center;
    color: #ffd700;
    font-size: 1.2rem;
    font-weight: 700;
    margin: 10px 0;
}

.highlight-changed {
    animation: glow 1s ease-in-out;
    box-shadow: 0 0 10px rgba(255, 215, 0, 0.5);
    border-color: #ffd700 !important;
}

.stButton > button {
    border-radius: 8px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)


# ─── 세션 상태 초기화 ───
if "gems" not in st.session_state:
    st.session_state.gems = []
if "exchange_history" not in st.session_state:
    st.session_state.exchange_history = []
if "last_exchange" not in st.session_state:
    st.session_state.last_exchange = None


# ─── 유틸리티 함수 ───
def tag_badge_html(tag):
    color = TAG_COLORS.get(tag, "#666")
    emoji = TAG_EMOJI.get(tag, "")
    return f'<span class="tag-badge" style="background:{color};">{emoji} #{tag}</span>'


def gem_card_html(gem, index=None, changed_tags=None):
    changed_tags = changed_tags or set()
    name = gem["name"]
    extra_class = "highlight-changed" if changed_tags else ""
    tags_html = ""
    for t in gem["tags"]:
        if t in changed_tags:
            tags_html += f'<span class="tag-badge" style="background:{TAG_COLORS.get(t, "#666")}; box-shadow: 0 0 8px #ffd700;">✨ #{t}</span>'
        else:
            tags_html += tag_badge_html(t)

    idx_label = f"#{index+1} " if index is not None else ""
    return f"""
    <div class="gem-card {extra_class}">
        <div class="gem-name">💎 {idx_label}{name}</div>
        <div>{tags_html}</div>
    </div>
    """


def get_tag_counts(gems):
    counts = {t: 0 for t in TAGS}
    for gem in gems:
        for tag in gem["tags"]:
            counts[tag] += 1
    return counts


def perform_exchange(gems, tag_a, tag_b):
    new_gems = copy.deepcopy(gems)
    changes = []
    for i, gem in enumerate(new_gems):
        old_tags = gem["tags"][:]
        new_tags = []
        for t in old_tags:
            if t == tag_a:
                new_tags.append(tag_b)
            elif t == tag_b:
                new_tags.append(tag_a)
            else:
                new_tags.append(t)
        gem["tags"] = new_tags
        changed = set()
        for j in range(3):
            if old_tags[j] != new_tags[j]:
                changed.add(new_tags[j])
        if changed:
            changes.append({"index": i, "old": old_tags, "new": new_tags, "changed": changed})
    return new_gems, changes


# ─── 타이틀 ───
st.markdown("""
<div class="main-title">
    <h1>💎 보석 태그 교환 시뮬레이터</h1>
    <p>모바일 마비노기 · 태그 교환 시스템 시뮬레이션</p>
</div>
""", unsafe_allow_html=True)

# ─── 레이아웃: 좌측(보석 관리), 우측(교환) ───
col_left, col_right = st.columns([1, 1], gap="large")

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 좌측: 보석 추가 & 목록
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with col_left:
    st.markdown('<div class="section-header">📋 보석 등록</div>', unsafe_allow_html=True)

    with st.expander("➕ 새 보석 추가", expanded=len(st.session_state.gems) == 0):
        gem_name = st.text_input(
            "보석 이름",
            placeholder="예: 온전한 스타프리즘",
            key="gem_name_input",
        )

        tag_cols = st.columns(3)
        selected_tags = []
        available = TAGS[:]
        for i in range(3):
            with tag_cols[i]:
                label = f"태그 {i+1}"
                choice = st.selectbox(
                    label,
                    options=available,
                    key=f"tag_select_{i}",
                    format_func=lambda x: f"{TAG_EMOJI.get(x, '')} {x}",
                )
                selected_tags.append(choice)

        # 중복 검사
        has_duplicate = len(set(selected_tags)) < 3

        add_col1, add_col2 = st.columns([1, 1])
        with add_col1:
            if st.button("✅ 보석 추가", use_container_width=True, type="primary"):
                if not gem_name.strip():
                    st.error("보석 이름을 입력해주세요!")
                elif has_duplicate:
                    st.error("태그 3개는 모두 달라야 합니다!")
                else:
                    st.session_state.gems.append({
                        "name": gem_name.strip(),
                        "tags": selected_tags[:],
                    })
                    st.session_state.last_exchange = None
                    st.rerun()
        with add_col2:
            if st.button("🗑️ 전체 초기화", use_container_width=True):
                st.session_state.gems = []
                st.session_state.exchange_history = []
                st.session_state.last_exchange = None
                st.rerun()

    # ── 빠른 추가: 프리셋 ──
    with st.expander("⚡ 빠른 추가 (프리셋)"):
        st.caption("자주 사용되는 보석 조합을 빠르게 추가합니다.")
        preset_cols = st.columns(2)
        presets = [
            ("방해/연타/강타", ["방해", "연타", "강타"]),
            ("방해/강타/이동", ["방해", "강타", "이동"]),
            ("방해/연타/소환", ["방해", "연타", "소환"]),
            ("방해/이동/소환", ["방해", "이동", "소환"]),
        ]
        for idx, (label, tags) in enumerate(presets):
            with preset_cols[idx % 2]:
                if st.button(f"{label}", key=f"preset_{idx}", use_container_width=True):
                    st.session_state.gems.append({
                        "name": f"보석 {len(st.session_state.gems)+1}",
                        "tags": tags[:],
                    })
                    st.session_state.last_exchange = None
                    st.rerun()

    # ── 보석 목록 ──
    st.markdown('<div class="section-header">💎 보유 보석 목록</div>', unsafe_allow_html=True)

    if not st.session_state.gems:
        st.info("등록된 보석이 없습니다. 위에서 보석을 추가해주세요!")
    else:
        st.caption(f"총 {len(st.session_state.gems)}개 보석 · 태그 {len(st.session_state.gems) * 3}개")
        for i, gem in enumerate(st.session_state.gems):
            gcol1, gcol2 = st.columns([5, 1])
            with gcol1:
                changed = set()
                if st.session_state.last_exchange:
                    for ch in st.session_state.last_exchange.get("changes", []):
                        if ch["index"] == i:
                            changed = ch["changed"]
                st.markdown(gem_card_html(gem, i, changed), unsafe_allow_html=True)
            with gcol2:
                st.write("")
                st.write("")
                if st.button("🗑️", key=f"del_{i}", help="이 보석 삭제"):
                    st.session_state.gems.pop(i)
                    st.session_state.last_exchange = None
                    st.rerun()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 우측: 태그 현황 & 교환
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with col_right:
    # ── 태그 보유 현황 ──
    st.markdown('<div class="section-header">📊 태그 보유 현황</div>', unsafe_allow_html=True)

    if st.session_state.gems:
        counts = get_tag_counts(st.session_state.gems)
        tag_cols = st.columns(4)
        for idx, tag in enumerate(TAGS):
            with tag_cols[idx % 4]:
                emoji = TAG_EMOJI[tag]
                color = TAG_COLORS[tag]
                count = counts[tag]
                st.markdown(
                    f'<div style="text-align:center; background:linear-gradient(145deg,#1a1a2e,#16213e); '
                    f'border:1px solid {color}40; border-radius:10px; padding:10px; margin-bottom:8px;">'
                    f'<div style="font-size:1.3rem;">{emoji}</div>'
                    f'<div style="color:{color}; font-weight:700; font-size:0.9rem;">#{tag}</div>'
                    f'<div style="color:#fff; font-size:1.4rem; font-weight:900;">{count}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
    else:
        st.info("보석을 먼저 등록해주세요.")

    # ── 태그 교환 ──
    st.markdown('<div class="section-header">🔄 태그 교환</div>', unsafe_allow_html=True)

    if not st.session_state.gems:
        st.info("보석을 등록한 후 태그 교환을 시도할 수 있습니다.")
    else:
        st.markdown(
            '<div class="exchange-box">'
            '<p style="color:#b8b5ff; margin:0 0 12px 0; font-size:0.9rem;">'
            '교환할 두 태그를 선택하세요</p></div>',
            unsafe_allow_html=True,
        )

        exc_col1, exc_mid, exc_col2 = st.columns([2, 1, 2])
        with exc_col1:
            tag_a = st.selectbox(
                "태그 A",
                options=TAGS,
                key="exchange_a",
                format_func=lambda x: f"{TAG_EMOJI.get(x, '')} {x}",
            )
        with exc_mid:
            st.markdown(
                '<div style="text-align:center; padding-top:28px;">'
                '<span style="font-size:2rem; color:#6c5ce7;">⇄</span></div>',
                unsafe_allow_html=True,
            )
        with exc_col2:
            tag_b = st.selectbox(
                "태그 B",
                options=TAGS,
                key="exchange_b",
                index=1,
                format_func=lambda x: f"{TAG_EMOJI.get(x, '')} {x}",
            )

        # 미리보기
        if tag_a == tag_b:
            st.warning("같은 태그끼리는 교환할 수 없습니다.")
        else:
            counts_before = get_tag_counts(st.session_state.gems)
            new_gems, changes = perform_exchange(st.session_state.gems, tag_a, tag_b)
            counts_after = get_tag_counts(new_gems)

            affected = len(changes)
            st.markdown(
                f'<div style="text-align:center; color:#ffd700; margin:8px 0; font-size:0.95rem;">'
                f'📢 영향받는 보석: <b>{affected}개</b> / {len(st.session_state.gems)}개</div>',
                unsafe_allow_html=True,
            )

            # 변화 미리보기
            preview_col1, preview_col2 = st.columns(2)
            with preview_col1:
                a_before = counts_before[tag_a]
                a_after = counts_after[tag_a]
                diff_a = a_after - a_before
                sign_a = f"+{diff_a}" if diff_a > 0 else str(diff_a)
                css_a = "count-change-up" if diff_a > 0 else ("count-change-down" if diff_a < 0 else "count-change-same")
                st.markdown(
                    f'<div style="text-align:center; background:#1a1a2e; border-radius:10px; padding:12px; '
                    f'border:1px solid {TAG_COLORS[tag_a]}50;">'
                    f'<div style="color:{TAG_COLORS[tag_a]}; font-weight:700;">{TAG_EMOJI[tag_a]} #{tag_a}</div>'
                    f'<div style="color:#fff; font-size:1.5rem; font-weight:900;">{a_before} → {a_after}</div>'
                    f'<div class="{css_a}">({sign_a})</div></div>',
                    unsafe_allow_html=True,
                )
            with preview_col2:
                b_before = counts_before[tag_b]
                b_after = counts_after[tag_b]
                diff_b = b_after - b_before
                sign_b = f"+{diff_b}" if diff_b > 0 else str(diff_b)
                css_b = "count-change-up" if diff_b > 0 else ("count-change-down" if diff_b < 0 else "count-change-same")
                st.markdown(
                    f'<div style="text-align:center; background:#1a1a2e; border-radius:10px; padding:12px; '
                    f'border:1px solid {TAG_COLORS[tag_b]}50;">'
                    f'<div style="color:{TAG_COLORS[tag_b]}; font-weight:700;">{TAG_EMOJI[tag_b]} #{tag_b}</div>'
                    f'<div style="color:#fff; font-size:1.5rem; font-weight:900;">{b_before} → {b_after}</div>'
                    f'<div class="{css_b}">({sign_b})</div></div>',
                    unsafe_allow_html=True,
                )

            st.write("")
            if st.button("🔄 교환 실행!", use_container_width=True, type="primary"):
                st.session_state.exchange_history.append({
                    "tag_a": tag_a,
                    "tag_b": tag_b,
                    "before_counts": counts_before,
                    "after_counts": counts_after,
                })
                st.session_state.gems = new_gems
                st.session_state.last_exchange = {
                    "tag_a": tag_a,
                    "tag_b": tag_b,
                    "changes": changes,
                }
                st.rerun()

    # ── 최근 교환 결과 ──
    if st.session_state.last_exchange:
        le = st.session_state.last_exchange
        st.markdown(
            f'<div class="swap-result-header">'
            f'✅ 최근 교환: {TAG_EMOJI[le["tag_a"]]} #{le["tag_a"]} ⇄ {TAG_EMOJI[le["tag_b"]]} #{le["tag_b"]}</div>',
            unsafe_allow_html=True,
        )
        if le["changes"]:
            for ch in le["changes"]:
                idx = ch["index"]
                old_tags_html = " ".join([tag_badge_html(t) for t in ch["old"]])
                new_tags_html = ""
                for t in ch["new"]:
                    if t in ch["changed"]:
                        new_tags_html += f'<span class="tag-badge" style="background:{TAG_COLORS.get(t, "#666")}; box-shadow: 0 0 8px #ffd700;">✨ #{t}</span>'
                    else:
                        new_tags_html += tag_badge_html(t)
                st.markdown(
                    f'<div class="gem-card">'
                    f'<div class="gem-name">💎 #{idx+1} {st.session_state.gems[idx]["name"]}</div>'
                    f'<div style="margin-bottom:4px;">{old_tags_html}</div>'
                    f'<div style="color:#ffd700; font-size:1.1rem; margin:4px 0;">⬇️ 교환 후</div>'
                    f'<div>{new_tags_html}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.caption("교환에 영향받은 보석이 없습니다.")

    # ── 교환 이력 ──
    if st.session_state.exchange_history:
        with st.expander(f"📜 교환 이력 ({len(st.session_state.exchange_history)}건)"):
            for i, hist in enumerate(reversed(st.session_state.exchange_history)):
                ta, tb = hist["tag_a"], hist["tag_b"]
                st.markdown(
                    f'<div style="padding:6px 0; border-bottom:1px solid #333;">'
                    f'<span style="color:#888;">#{len(st.session_state.exchange_history)-i}</span> '
                    f'{TAG_EMOJI[ta]} <b style="color:{TAG_COLORS[ta]};">#{ta}</b> ⇄ '
                    f'{TAG_EMOJI[tb]} <b style="color:{TAG_COLORS[tb]};">#{tb}</b>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
