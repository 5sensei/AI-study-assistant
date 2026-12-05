import streamlit as st
from ai_advisor import generate_study_plan
from ai_advisor import save_report_to_db
from db_manager import DBManager
from config import DB_CONFIG
from data_pipeline import analyze_attendance

# 1. 页面基础配置
st.set_page_config(
    page_title="AI 学情风险预警系统",
    page_icon="🎓",
    layout="wide"  # 宽屏模式，看表格更舒服
)

# 2. 网页大标题与副标题
st.title("🎓 大学学情风险预警与 AI 辅导系统")
st.markdown("基于 MySQL + Pandas + 智谱大模型构建的实时学情监控看板")
st.divider()  # 画一条分割线

# 3. 复用 Day 19 的车间，拉取最新预警数据
alert_df = analyze_attendance()

# 4. 顶部核心指标卡（把页面横向分成 3 列）
col1, col2, col3 = st.columns(3)

# 计算 3 个核心数字
total_alerts = len(alert_df)

high_risk_count = len(alert_df[alert_df["risk_level"] == "高风险"])

avg_score = round(alert_df["score"].mean(), 1) if total_alerts > 0 else 0

# 把数字填进 3 个指标卡
col1.metric(label="⚠️ 当前预警总人数", value=f"{total_alerts} 人")
col2.metric(label="🚨 高风险重点关注", value=f"{high_risk_count} 人")
col3.metric(label="📊 预警学生平均分", value=f"{avg_score} 分")

st.divider()

# 5. 展示交互式预警名单表格
st.subheader("📋 实时学情预警名单")
st.dataframe(alert_df, width="stretch")

# 6 .选择按钮
st.divider()
select_name = st.selectbox("请选择一个学生",alert_df["name"])
if st.button("生成AI诊断报告"):
    student_row = alert_df[alert_df["name"] == select_name].iloc[0]
    st.info(f"已选中[{select_name}],正在召唤AI导师......")
    with st.spinner("AI导师正在分析中......"):
        plan = generate_study_plan(student_row["name"],student_row["major"],student_row["late_count"],student_row["score"],student_row["risk_level"])

    st.markdown(plan)
    if not plan.startswith("AI诊断生成失败"):
        save_report_to_db(student_row["name"],student_row["major"],student_row["risk_level"],plan)
        st.success("生成成功！")

# 7 .历史AI诊断档案
st.divider()
st.subheader("📚 历史 AI 诊断档案")
db = DBManager(DB_CONFIG)
reports = db.execute_query("SELECT * FROM ai_reports ORDER BY id DESC")
if not reports:
    st.info("暂无历史诊断记录")
else:
    for report in reports:
        with st.expander(f"{report['student_name']} | {report['risk_level']}"):
            st.markdown(report["advice"])