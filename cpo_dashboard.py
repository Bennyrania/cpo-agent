#!/usr/bin/env python3
"""
CPO Agent Dashboard — Streamlit 可视化界面
暗色主题，与架构设计图风格一致
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

import streamlit as st

# 将项目根目录加入路径
sys.path.insert(0, str(Path(__file__).parent))
from cpo_agent import CPOAgent

# ─── 页面配置 ──────────────────────────────────────────────────────────

st.set_page_config(
    page_title="CPO Agent · 首席产品官",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── 自定义 CSS — 暗色主题，与架构图风格一致 ──────────────────────────

PAGE_STYLE = """
<style>
    /* 全局基调 */
    .stApp {
        background: #020617;
    }
    .main > div {
        background: transparent;
    }

    /* 标题区 */
    .app-header {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 1rem 0 0.5rem 0;
        border-bottom: 1px solid #1e293b;
        margin-bottom: 1.5rem;
    }
    .app-header h1 {
        font-family: 'JetBrains Mono', 'SF Mono', monospace;
        font-size: 1.6rem;
        font-weight: 700;
        color: #f1f5f9;
        margin: 0;
        letter-spacing: -0.025em;
    }
    .app-header .pulse-dot {
        width: 12px; height: 12px;
        background: #22d3ee;
        border-radius: 50%;
        animation: pulse 2s infinite;
        flex-shrink: 0;
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    .app-header .subtitle {
        color: #64748b;
        font-size: 0.85rem;
        margin-left: 0.5rem;
    }

    /* 输入区 */
    .input-card {
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid #1e293b;
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 1.5rem;
    }
    .input-card label {
        color: #94a3b8;
        font-size: 0.8rem;
        font-family: 'JetBrains Mono', monospace;
        margin-bottom: 0.5rem;
        display: block;
    }

    /* PRD 输出卡片 */
    .prd-card {
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid #1e293b;
        border-radius: 12px;
        padding: 1.5rem;
    }
    .prd-card .card-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 1rem;
        padding-bottom: 0.75rem;
        border-bottom: 1px solid #1e293b;
    }
    .prd-card .card-title {
        color: #22d3ee;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.85rem;
        font-weight: 600;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    /* 状态徽标 */
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-family: 'JetBrains Mono', monospace;
        font-weight: 500;
    }
    .status-badge.idle {
        background: rgba(148, 163, 184, 0.15);
        color: #94a3b8;
        border: 1px solid rgba(148, 163, 184, 0.3);
    }
    .status-badge.working {
        background: rgba(52, 211, 153, 0.15);
        color: #34d399;
        border: 1px solid rgba(52, 211, 153, 0.3);
    }
    .status-badge.done {
        background: rgba(34, 211, 238, 0.15);
        color: #22d3ee;
        border: 1px solid rgba(34, 211, 238, 0.3);
    }
    .status-badge.error {
        background: rgba(251, 113, 133, 0.15);
        color: #fb7185;
        border: 1px solid rgba(251, 113, 133, 0.3);
    }
    .status-dot {
        width: 6px; height: 6px;
        border-radius: 50%;
        background: currentColor;
    }

    /* Sidebar 卡片 */
    .sidebar-card {
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid #1e293b;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 0.75rem;
    }
    .sidebar-card .label {
        color: #64748b;
        font-size: 0.7rem;
        font-family: 'JetBrains Mono', monospace;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 4px;
    }
    .sidebar-card .value {
        color: #e2e8f0;
        font-size: 0.9rem;
        font-weight: 500;
    }
    .sidebar-card .value.cyan { color: #22d3ee; }
    .sidebar-card .value.emerald { color: #34d399; }
    .sidebar-card .value.amber { color: #fbbf24; }

    /* 统计数据 */
    .stat-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 8px;
        margin-top: 0.5rem;
    }
    .stat-item {
        background: rgba(15, 23, 42, 0.4);
        border-radius: 8px;
        padding: 8px 12px;
        text-align: center;
    }
    .stat-item .num {
        font-size: 1.1rem;
        font-weight: 700;
        font-family: 'JetBrains Mono', monospace;
    }
    .stat-item .label {
        font-size: 0.65rem;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    /* Override Streamlit 默认样式 */
    .stTextArea textarea {
        background: rgba(15, 23, 42, 0.8) !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
        color: #e2e8f0 !important;
        font-family: 'JetBrains Mono', 'SF Mono', monospace !important;
        font-size: 0.85rem !important;
    }
    .stTextArea textarea:focus {
        border-color: #22d3ee !important;
        box-shadow: 0 0 0 1px rgba(34, 211, 238, 0.2) !important;
    }
    .stButton button {
        background: linear-gradient(135deg, #0d9488, #0891b2) !important;
        border: none !important;
        border-radius: 8px !important;
        color: white !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-weight: 600 !important;
        padding: 0.5rem 2rem !important;
        transition: all 0.2s ease !important;
    }
    .stButton button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 12px rgba(13, 148, 136, 0.3) !important;
    }
    .stButton button:disabled {
        opacity: 0.5 !important;
        transform: none !important;
    }

    /* Markdown 渲染优化 */
    .prd-content h1 {
        color: #22d3ee !important;
        font-size: 1.5rem !important;
        border-bottom: 1px solid #1e293b !important;
        padding-bottom: 0.5rem !important;
        margin-top: 1.5rem !important;
    }
    .prd-content h2 {
        color: #34d399 !important;
        font-size: 1.2rem !important;
        margin-top: 1.2rem !important;
    }
    .prd-content h3 {
        color: #fbbf24 !important;
        font-size: 1rem !important;
    }
    .prd-content strong {
        color: #f1f5f9 !important;
    }
    .prd-content code {
        background: rgba(34, 211, 238, 0.1) !important;
        color: #22d3ee !important;
        padding: 1px 5px !important;
        border-radius: 4px !important;
        font-size: 0.8em !important;
    }
    .prd-content blockquote {
        border-left: 3px solid #22d3ee !important;
        background: rgba(34, 211, 238, 0.05) !important;
        padding: 0.5rem 1rem !important;
        border-radius: 0 8px 8px 0 !important;
    }
    .prd-content table {
        width: 100% !important;
        border-collapse: collapse !important;
        margin: 1rem 0 !important;
    }
    .prd-content th {
        background: rgba(34, 211, 238, 0.1) !important;
        color: #22d3ee !important;
        padding: 8px 12px !important;
        border: 1px solid #1e293b !important;
        font-size: 0.8rem !important;
        text-transform: uppercase !important;
        letter-spacing: 0.05em !important;
    }
    .prd-content td {
        padding: 8px 12px !important;
        border: 1px solid #1e293b !important;
        color: #cbd5e1 !important;
        font-size: 0.85rem !important;
    }
    .prd-content tr:nth-child(even) {
        background: rgba(15, 23, 42, 0.3) !important;
    }
    .prd-content hr {
        border-color: #1e293b !important;
    }

    /* 滚动条 */
    ::-webkit-scrollbar {
        width: 6px;
        height: 6px;
    }
    ::-webkit-scrollbar-track {
        background: #0f172a;
    }
    ::-webkit-scrollbar-thumb {
        background: #334155;
        border-radius: 3px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #475569;
    }
</style>
"""


# ─── Session State ──────────────────────────────────────────────────────

def init_state():
    if "prd_history" not in st.session_state:
        st.session_state.prd_history = []
    if "agent_status" not in st.session_state:
        st.session_state.agent_status = "空闲"
    if "last_prd" not in st.session_state:
        st.session_state.last_prd = None
    if "last_stats" not in st.session_state:
        st.session_state.last_stats = None


init_state()


# ─── 侧边栏 — Agent 信息卡 ──────────────────────────────────────────────

with st.sidebar:
    # Agent 头像和状态
    st.markdown(
        """
        <div class="sidebar-card" style="text-align:center; padding:1.5rem 1rem;">
            <div style="font-size:3rem; margin-bottom:0.5rem;">🏢</div>
            <div style="color:#f1f5f9; font-size:1.1rem; font-weight:700; font-family:'JetBrains Mono',monospace;">CPO Agent</div>
            <div style="color:#64748b; font-size:0.75rem; margin-bottom:1rem;">首席产品官</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 状态卡片
    status_class = {
        "空闲": "idle",
        "工作中…": "working",
        "已完成": "done",
        "错误": "error",
    }.get(st.session_state.agent_status, "idle")

    st.markdown(
        f"""
        <div class="sidebar-card">
            <div class="label">状态</div>
            <div class="status-badge {status_class}">
                <span class="status-dot"></span>
                {st.session_state.agent_status}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 模型信息
    st.markdown(
        """
        <div class="sidebar-card">
            <div class="label">LLM 模型</div>
            <div class="value cyan">DeepSeek V4 Pro</div>
            <div style="color:#64748b; font-size:0.7rem; margin-top:4px;">deepseek-chat · API</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 输出目录设置
    st.markdown(
        '<div class="sidebar-card">'
        '<div class="label">PRD 输出目录</div>',
        unsafe_allow_html=True,
    )
    output_dir = st.text_input(
        "输出路径",
        value=os.path.join(os.path.expanduser("~"), "cpo-agent", "prd_output"),
        label_visibility="collapsed",
    )
    st.markdown("</div>", unsafe_allow_html=True)

    # 历史记录
    st.markdown(
        '<div class="sidebar-card">'
        '<div class="label">历史 PRD</div>',
        unsafe_allow_html=True,
    )
    if st.session_state.prd_history:
        for i, item in enumerate(reversed(st.session_state.prd_history)):
            label = item.get("name", f"PRD #{len(st.session_state.prd_history) - i}")
            time_str = item.get("time", "")
            st.markdown(
                f'<div style="padding:4px 0; border-bottom:1px solid rgba(30,41,59,0.5);">'
                f'<div style="color:#e2e8f0; font-size:0.8rem;">📄 {label}</div>'
                f'<div style="color:#64748b; font-size:0.65rem;">{time_str}</div>'
                f"</div>",
                unsafe_allow_html=True,
            )
    else:
        st.markdown(
            '<div style="color:#475569; font-size:0.75rem; text-align:center; padding:0.5rem;">暂无历史</div>',
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

    # 底部信息
    st.markdown(
        """
        <div style="text-align:center; color:#334155; font-size:0.65rem; padding:1rem 0; border-top:1px solid #1e293b; margin-top:1rem;">
            CPO Agent v0.1<br>
            Hermes Multi-Agent 系列
        </div>
        """,
        unsafe_allow_html=True,
    )


# ─── 主区域 ──────────────────────────────────────────────────────────────

# 应用 CSS
st.markdown(PAGE_STYLE, unsafe_allow_html=True)

# 头部
st.markdown(
    """
    <div class="app-header">
        <div class="pulse-dot"></div>
        <h1>CPO Agent <span class="subtitle">· 首席产品官</span></h1>
    </div>
    """,
    unsafe_allow_html=True,
)

# 输入区域
st.markdown('<div class="input-card">', unsafe_allow_html=True)
st.markdown(
    '<label>📝 输入项目需求描述</label>',
    unsafe_allow_html=True,
)
brief = st.text_area(
    "需求描述",
    placeholder="例：我想做一个面向小团队的项目管理工具，支持任务看板、甘特图、团队协作。\n\n可以是一句话，也可以是详细描述。越详细，PRD 越精准。",
    height=150,
    label_visibility="collapsed",
)

col1, col2, col3 = st.columns([1, 1, 5])
with col1:
    temperature = st.number_input("温度", min_value=0.0, max_value=1.5, value=0.7, step=0.1)
with col2:
    # 占位
    pass
with col3:
    st.markdown('<div style="text-align:right;">', unsafe_allow_html=True)
    generate_btn = st.button(
        "🚀 启动 CPO 设计",
        type="primary",
        use_container_width=False,
        disabled=not brief.strip(),
    )
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# ─── 生成 PRD ──────────────────────────────────────────────────────────

if generate_btn and brief.strip():
    st.session_state.agent_status = "工作中…"

    with st.spinner("🧠 CPO 正在分析需求、构思产品方案、撰写 PRD..."):
        try:
            agent = CPOAgent()
            result = agent.design(brief, temperature=temperature)

            if result["tokens"] > 0:
                # 成功
                st.session_state.agent_status = "已完成"
                st.session_state.last_prd = result["prd"]
                st.session_state.last_stats = result

                # 提取项目名
                import re

                name_match = re.search(r"# PRD:\s*(.+)", result["prd"])
                project_name = name_match.group(1).strip() if name_match else "未命名项目"

                # 保存到文件
                os.makedirs(output_dir, exist_ok=True)
                filepath = agent.save_prd(result["prd"], project_name, output_dir)

                # 记录历史
                st.session_state.prd_history.append({
                    "name": project_name,
                    "time": datetime.now().strftime("%H:%M"),
                    "filepath": filepath,
                })

                # 成功提示
                st.success(f"✅ PRD 生成完成！已保存至：{filepath}")
            else:
                st.session_state.agent_status = "错误"
                st.session_state.last_prd = result["prd"]
                st.error("PRD 生成失败，请检查配置和网络。")

        except Exception as e:
            st.session_state.agent_status = "错误"
            st.session_state.last_prd = f"**系统错误**\n\n{str(e)}"
            st.error(f"生成过程中出现异常：{str(e)}")

    st.rerun()

# ─── 展示 PRD ──────────────────────────────────────────────────────────

if st.session_state.last_prd:
    stats = st.session_state.last_stats

    # 统计行
    st.markdown(
        f"""
        <div class="stat-grid">
            <div class="stat-item">
                <div class="num emerald">{stats.get('input_tokens', 0):,}</div>
                <div class="label">输入 Tokens</div>
            </div>
            <div class="stat-item">
                <div class="num cyan">{stats.get('output_tokens', 0):,}</div>
                <div class="label">输出 Tokens</div>
            </div>
            <div class="stat-item">
                <div class="num amber">{stats.get('cost_estimate', '¥0')}</div>
                <div class="label">估算成本</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # PRD 内容
    st.markdown('<div class="prd-card">', unsafe_allow_html=True)
    st.markdown(
        '<div class="card-header">'
        '<div class="card-title">📋 PRD 文档</div>'
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="prd-content">{st.session_state.last_prd}</div>',
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

    # 底部操作
    col_a, col_b = st.columns([1, 10])
    with col_a:
        if st.button("🗑️ 清空"):
            st.session_state.last_prd = None
            st.session_state.last_stats = None
            st.session_state.agent_status = "空闲"
            st.rerun()

else:
    # 空白状态
    st.markdown(
        """
        <div style="text-align:center; padding:4rem 2rem;">
            <div style="font-size:4rem; margin-bottom:1rem;">🏢</div>
            <div style="color:#475569; font-size:1rem; margin-bottom:0.5rem;">等待输入需求…</div>
            <div style="color:#334155; font-size:0.85rem;">
                在上方输入项目需求描述，点击「启动 CPO 设计」<br>
                CPO 会输出一份完整的 PRD 文档
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
